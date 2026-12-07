"""Prop-firm ranking engine (AGENTS.md sections 3, 5, 11, 14, 17).

Evaluates one or more fixed strategy configurations on the six DEVELOPMENT
walk-forward folds, pools the out-of-sample daily PnL, and runs the firm
Monte Carlo chain for every normalised firm x program rulebook.  Selection is
DEVELOPMENT-only; the HOLDOUT is never touched here.

This module is the real implementation behind ``scripts/rank_prop_firms.py``.
It replaced an earlier placeholder driver that returned hard-coded metrics.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

import btcore
import paths
import splits
import strategies
from contract_engine import DEFAULT_COSTS
from prop_accounts import (
    LADDER_ON,
    apply_ladder_sizing,
    normalise_aquafunded,
    normalise_city_traders_imperium,
    normalise_e8_markets,
    normalise_ftmo,
    normalise_funded_next,
    normalise_funded_trading_plus,
)
from run_campaign import _apply_direction
from report_mc_metrics import detailed_mc, summarize
from run_contract_pipeline import bootstrap_paths, SEED

NORMALISERS = {
    "aquafunded": normalise_aquafunded,
    "city_traders_imperium": normalise_city_traders_imperium,
    "e8_markets": normalise_e8_markets,
    "ftmo": normalise_ftmo,
    "fundednext": normalise_funded_next,
    "funded_trading_plus": normalise_funded_trading_plus,
}

MC_WINDOW = 180
MC_BLOCK = 10.0
LADDER_MULT = 1.5
LADDER_CAP_PCT = 0.02
LADDER_MAX_LEVELS = 3


# ---------------------------------------------------------------------------
# Candidate configuration
# ---------------------------------------------------------------------------

def load_candidate_configs(winner_path: str | Path, mode: str = "auto",
                           top: int = 12) -> list[dict]:
    """Return a list of fixed candidate configs.

    ``winner`` -> the single frozen winner from the run manifest.
    ``auto``   -> the strongest exit config per unique strategy in the frozen
                  run's DEVELOPMENT leaderboard (selection on DEVELOPMENT only).
    """
    with open(winner_path) as f:
        manifest = json.load(f)
    winner = manifest.get("winner", manifest)

    if mode == "winner":
        return [dict(winner)]

    run_dir = Path(winner_path).resolve().parent
    leaderboard = run_dir / "folds_leaderboard.csv"
    if not leaderboard.exists():
        return [dict(winner)]

    lb = pd.read_csv(leaderboard)
    # Best (highest h1_median_calmar) exit profile per unique strategy.
    idx = lb.groupby("strategy")["h1_median_calmar"].idxmax()
    best = lb.loc[idx].sort_values("h1_median_calmar", ascending=False)
    best = best.head(int(top))
    out = []
    for _, r in best.iterrows():
        out.append({
            "strategy": r["strategy"],
            "direction": r.get("direction", "both"),
            "sl_label": r.get("sl_label", ""),
            "sl_mode": int(r["sl_mode"]),
            "sl_value": float(r["sl_value"]),
            "trail_mult": float(r["trail_mult"]),
            "partial_r": float(r["partial_r"]),
            "tp_r": float(r["tp_r"]),
            "risk_cash": float(r.get("risk_cash", 50.0)),
            "h1_median_calmar": float(r.get("h1_median_calmar", 0.0)),
            "h1_median_return": float(r.get("h1_median_return", 0.0)),
        })
    return out


# ---------------------------------------------------------------------------
# Pooled daily PnL on the DEVELOPMENT folds
# ---------------------------------------------------------------------------

def _fold_frames(h1: pd.DataFrame) -> dict:
    return {f.name: splits.context_frame(h1, f) for f in splits.FOLDS}


def _slice_at(ctx: pd.DataFrame, sig: np.ndarray, atr: np.ndarray, start: str):
    idx = int((ctx["Date"] < pd.Timestamp(start, tz="UTC")).sum())
    fr = ctx.iloc[idx:].reset_index(drop=True)
    return fr, np.asarray(sig)[idx:], np.asarray(atr)[idx:]


def _sim(fr, sig, atr, cfg):
    op, hi, lo, cl = btcore.as_arrays(fr)
    is_eod = btcore.is_eod_mask(fr)
    swap = btcore.swap_multiplier(fr, is_eod)
    res = btcore.simulate_full(
        op, hi, lo, cl, sig, atr, is_eod, swap,
        int(cfg["sl_mode"]), float(cfg["sl_value"]), float(cfg["trail_mult"]),
        float(cfg["partial_r"]), float(cfg["tp_r"]), float(cfg["risk_cash"]),
        DEFAULT_COSTS["spread"], -DEFAULT_COSTS["swap"],
        DEFAULT_COSTS["slippage"], DEFAULT_COSTS["commission"] / 100.0,
    )
    return res, is_eod


def pooled_daily_pnl(h1: pd.DataFrame, cfg: dict, frames: dict | None = None,
                     risk_cash: float | None = None) -> np.ndarray:
    """Fixed-risk daily PnL pooled across the six OOS folds.

    Signals are built on the 3-year context and scored only on the OOS window
    (AGENTS section 3).  ``risk_cash`` rescales the fixed risk linearly from the
    config's own risk (default: the account risk supplied by the caller).
    """
    frames = frames or _fold_frames(h1)
    target_risk = float(cfg["risk_cash"] if risk_cash is None else risk_cash)
    scale = target_risk / float(cfg["risk_cash"])
    direction = cfg.get("direction", "both")
    parts = []
    for fold in splits.FOLDS:
        ctx = frames[fold.name]
        sig, atr = strategies.REGISTRY[cfg["strategy"]](ctx)
        sig = _apply_direction(np.asarray(sig), direction)
        fr, s, a = _slice_at(ctx, sig, atr, fold.test_start)
        if len(fr) < 100:
            continue
        res, is_eod = _sim(fr, s, a, cfg)
        parts.append(btcore.daily_pnl(res[1], is_eod) * scale)
    return np.concatenate(parts) if parts else np.zeros(0, dtype=np.float64)


def pooled_daily_pnl_ladder(h1: pd.DataFrame, cfg: dict,
                            base_risk: float, frames: dict | None = None,
                            cap_pct: float = LADDER_CAP_PCT,
                            mult: float = LADDER_MULT,
                            max_levels: int = LADDER_MAX_LEVELS) -> np.ndarray:
    """Daily PnL with the AGENTS section 17 loss-recovery ladder applied per trade.

    Trades are simulated at the config's fixed risk and each trade's PnL is
    rescaled by (ladder risk / config risk).  The ladder resets on a win and is
    capped at ``cap_pct`` of the account.  Trades are attributed to their exit
    day to build the daily series the MC consumes.
    """
    frames = frames or _fold_frames(h1)
    direction = cfg.get("direction", "both")
    run_risk = float(cfg["risk_cash"])
    parts = []
    for fold in splits.FOLDS:
        ctx = frames[fold.name]
        sig, atr = strategies.REGISTRY[cfg["strategy"]](ctx)
        sig = _apply_direction(np.asarray(sig), direction)
        fr, s, a = _slice_at(ctx, sig, atr, fold.test_start)
        if len(fr) < 100:
            continue
        res, is_eod = _sim(fr, s, a, cfg)
        tr_out = np.asarray(res[2])
        tr_pnl = np.asarray(res[5])
        dates = pd.DatetimeIndex(fr["Date"])
        days = dates.floor("D")
        day_list = days.unique().sort_values()
        day_index = {d: i for i, d in enumerate(day_list)}
        daily = np.zeros(len(day_list), dtype=np.float64)
        risk = float(base_risk)
        consec = 0
        for out_i, pnl in zip(tr_out, tr_pnl):
            k = day_index[days[int(out_i)]]
            daily[k] += pnl * (risk / run_risk)
            risk, consec = apply_ladder_sizing(
                risk, float(base_risk), LADDER_ON, mult, cap_pct, max_levels,
                float(pnl), consec)
        parts.append(daily)
    return np.concatenate(parts) if parts else np.zeros(0, dtype=np.float64)


# ---------------------------------------------------------------------------
# Firm rulebooks
# ---------------------------------------------------------------------------

def _phase_specs(norm: dict) -> list[dict]:
    """Rich per-phase rule spec used by ``rich_mc``.

    Reads the raw phase dicts (not the lossy integer codes) so trailing drawdown,
    per-phase minimum days and consistency are honoured.
    """
    init = float(norm["account_size"])
    basis = int(norm.get("daily_basis", 1))
    specs = []
    for ph in norm["phases"]:
        bal0 = float(ph.get("starting_balance", init))
        max_dd = ph.get("max_dd")
        specs.append({
            "name": str(ph.get("name", "")),
            "balance0": bal0,
            "target_pct": float(ph.get("target") or 0.0) / bal0,
            "daily_dd_pct": float(ph.get("daily_dd") or 0.0) / bal0,
            "daily_basis": basis,
            "max_dd_pct": float(max_dd or 0.0) / bal0,
            "max_dd_type": str(ph.get("max_dd_type") or "static"),
            "trail_amount": float(ph.get("trail_amount") or max_dd or 0.0),
            "min_trading_days": int(ph.get("min_trading_days") or 0),
            "min_profitable_days": int(ph.get("min_profitable_days") or 0),
            "consistency": float(ph.get("consistency") or 0.0),
        })
    if not any("FUND" in s["name"].upper() and s["target_pct"] <= 0 for s in specs):
        # One-step programs list only the evaluation phase; funding inherits its
        # drawdown rules but has no target.
        funded = dict(specs[-1])
        funded["name"] = "FUNDED"
        funded["target_pct"] = 0.0
        specs.append(funded)
    return specs


def _funded_index(specs: list[dict]) -> int:
    for i, s in enumerate(specs):
        if "FUND" in s["name"].upper() and s["target_pct"] <= 0:
            return i
    return len(specs) - 1


def build_rulebook(norm: dict, firm_cfg: dict | None = None) -> dict:
    phases = norm["phases"]
    p1_target = float(phases[0]["target"])
    p2_target = float(phases[1]["target"]) if len(phases) > 1 else 0.0
    init = float(norm["account_size"])
    specs = _phase_specs(norm)
    return {
        "phase_specs": specs,
        "funded_idx": _funded_index(specs),
        "profitable_day_threshold": float((firm_cfg or {}).get("profitable_day_threshold", 0.0)),
        "firm": norm["firm"],
        "program": norm["program"],
        "initial_balance": init,
        "p1_target_pct": p1_target / init,
        "p2_target_pct": p2_target / init,
        "daily_dd_pct": float(norm["daily_dd_pct"]),
        "max_dd_pct": float(norm["max_dd_pct"]),
        "min_trading_days": int(norm.get("min_trading_days", 0)),
        "profit_split": float(norm["profit_split"]),
        "payout_days": int(norm["payout_days"]),
        "fee_usd": float(norm["fee_usd"]),
        "contract_oz_per_lot": 100.0,
        "lot_step": 0.01,
        "min_lot": 0.01,
        "leverage_eval": int(norm["leverage_eval"]),
        "leverage_funded": int(norm["leverage_funded"]),
        "max_dd_type": int(norm["max_dd_type"]),
        "daily_dd_mode": int(norm["daily_dd_mode"]),
        "daily_basis": int(norm["daily_basis"]),
        "min_profitable_days": int(norm.get("min_profitable_days", 0)),
        "consistency_pct": float(norm.get("consistency_pct") or 0.0),
        "martingale_allowed": bool(norm.get("martingale_allowed", False)),
    }


def iter_firm_programs(firms_dir: Path | None = None):
    """Yield (firm_name, program_name, normalised_dict, rulebook)."""
    firms_dir = Path(firms_dir) if firms_dir else paths.CONFIG / "prop_firms"
    for fjf in sorted(firms_dir.glob("*.json")):
        if fjf.name == "index.json":
            continue
        with open(fjf) as f:
            firm_cfg = json.load(f)
        firm_name = firm_cfg["firm"]
        normaliser = NORMALISERS.get(firm_name)
        if normaliser is None:
            continue
        programs_key = firm_cfg.get("_programs_key", "programs")
        programs = firm_cfg.get(programs_key, {})
        if programs_key == "ten_k_programs":
            names = list(firm_cfg.get("ten_k_programs", []))
        elif isinstance(programs, dict):
            names = [k for k, v in programs.items() if isinstance(v, dict)]
        else:
            names = []
        all_programs = firm_cfg.get("programs", {})
        for pname in names:
            pdata = all_programs.get(pname)
            if not isinstance(pdata, dict):
                continue
            try:
                norm = normaliser(pdata, account_size=float(firm_cfg.get("account_size", 10000.0)))
            except Exception:
                continue
            if norm is None:
                continue
            yield firm_name, pname, norm, build_rulebook(norm, firm_cfg)


# ---------------------------------------------------------------------------
# MC evaluation
# ---------------------------------------------------------------------------

def _floor(spec: dict, hwm: float) -> float:
    """Drawdown floor for a phase, honouring the declared max-DD type."""
    mdt = spec["max_dd_type"]
    bal0 = spec["balance0"]
    static_floor = bal0 * (1.0 - spec["max_dd_pct"])
    trail = spec["trail_amount"] or bal0 * spec["max_dd_pct"]
    if mdt in ("static", "static_on_starting_balance",
               "static_then_initial_after_first_payout",
               "static_then_init_after_payout"):
        return static_floor
    if "capped_at_initial" in mdt:
        return min(hwm - trail, bal0)
    if "balance_pct" in mdt:
        return hwm * (1.0 - spec["max_dd_pct"])
    if mdt.startswith("trail"):
        return hwm - trail
    return static_floor


def rich_mc(pnl: np.ndarray, rb: dict, window_days: int = MC_WINDOW) -> dict:
    """Daily P1 -> funded chain honouring the rich per-phase rulebook.

    Unlike ``report_mc_metrics.detailed_mc`` this respects trailing max-DD,
    ``initial_balance`` vs reset-reference daily basis, per-phase profitable-day
    and consistency gates.  Daily PnL is booked at the close, so the daily
    reference is the prior close (day-start) balance for reset-basis firms.
    """
    n, D = pnl.shape
    specs = rb["phase_specs"]
    fidx = int(rb["funded_idx"])
    init = float(rb["initial_balance"])
    fee = float(rb["fee_usd"])
    split = float(rb["profit_split"])
    payout_days = max(1, int(rb["payout_days"]))
    thr = float(rb.get("profitable_day_threshold", 0.0))

    payouts = np.zeros(n, np.int64)
    net = np.zeros(n, np.float64)
    days_pass = np.full(n, window_days, np.int64)
    days_funded = np.full(n, window_days, np.int64)
    breaches = np.zeros(n, np.int64)
    funded = np.zeros(n, np.int8)
    payout_any = np.zeros(n, np.int8)
    bafnp = np.zeros(n, np.int8)

    for i in range(n):
        net_i = -fee
        npay = 0
        dpass, dfund = window_days, window_days
        nbr = 0
        phase = 0
        bal = specs[0]["balance0"]
        ref = bal
        hwm = bal
        anchor = bal
        fstart = -1
        in_funded = (phase == fidx)
        if in_funded:
            fstart = 0
            funded[i] = 1
        paid_since = False
        window_max = 0.0
        traded = 0
        profitable = 0

        for d in range(D):
            x = float(pnl[i, d])
            spec = specs[phase]
            eq = bal + x
            if x != 0.0:
                traded += 1
            if x >= thr:
                profitable += 1
            if x > window_max:
                window_max = x

            breached = False
            if spec["daily_dd_pct"] > 0.0:
                denom = spec["balance0"] if spec["daily_basis"] == 0 else ref
                if ref - eq >= spec["daily_dd_pct"] * denom:
                    breached = True
            if not breached and eq <= _floor(spec, hwm):
                breached = True

            if breached:
                nbr += 1
                if in_funded and not paid_since:
                    bafnp[i] = 1
                net_i -= fee
                phase = 0
                bal = specs[0]["balance0"]
                ref = bal
                hwm = bal
                anchor = bal
                fstart = -1
                in_funded = False
                paid_since = False
                window_max = 0.0
                traded = 0
                profitable = 0
                continue

            bal = eq
            if bal > hwm:
                hwm = bal

            if phase < fidx:
                if (bal >= spec["balance0"] * (1.0 + spec["target_pct"])
                        and traded >= spec["min_trading_days"]
                        and profitable >= spec["min_profitable_days"]):
                    total = bal - spec["balance0"]
                    if not (spec["consistency"] > 0.0 and total > 0.0
                            and window_max > spec["consistency"] * total):
                        if phase + 1 == fidx:
                            dfund = d
                            funded[i] = 1
                        phase += 1
                        nspec = specs[phase]
                        if phase == fidx:
                            in_funded = True
                            fstart = d + 1
                        bal = nspec["balance0"]
                        ref = bal
                        hwm = bal
                        anchor = bal
                        window_max = 0.0
                        traded = 0
                        profitable = 0
            else:
                if d >= fstart and (d - fstart) % payout_days == payout_days - 1:
                    profit = bal - anchor
                    if profit > 0.0:
                        total = profit
                        if not (spec["consistency"] > 0.0 and total > 0.0
                                and window_max > spec["consistency"] * total):
                            pay = profit * split
                            if npay == 0:
                                pay += fee
                            net_i += pay
                            npay += 1
                            payout_any[i] = 1
                            paid_since = True
                            bal -= pay
                            anchor = bal
                        window_max = 0.0

            ref = bal

        payouts[i], net[i] = npay, net_i
        days_pass[i], days_funded[i], breaches[i] = dpass, dfund, nbr

    return {"n_payouts": payouts, "net_profit": net, "days_to_pass": days_pass,
            "days_to_funded": days_funded, "n_breaches": breaches,
            "funded": funded, "payout_any": payout_any, "bafnp": bafnp}


def _mc(paths_matrix: np.ndarray, rb: dict) -> dict:
    return summarize(rich_mc(paths_matrix, rb, MC_WINDOW), rb, MC_WINDOW)


def prepare_base_series(h1: pd.DataFrame, candidates: list[dict],
                        init_balance: float = 10000.0,
                        include_ladder: bool = True) -> list[tuple]:
    """Simulate each candidate once at 1% risk; later MCs scale the series.

    Linear scaling of daily PnL is exact for the fixed-$ kernel and for the
    ladder (both the loss and the 2%-of-balance cap scale with balance).
    """
    frames = _fold_frames(h1)
    base_risk = float(init_balance) * 0.01
    out = []
    for cfg in candidates:
        fixed = pooled_daily_pnl(h1, cfg, frames, risk_cash=base_risk)
        ladder = (pooled_daily_pnl_ladder(h1, cfg, base_risk, frames)
                  if include_ladder else None)
        out.append((cfg, fixed, ladder))
    return out


def _identity(cfg: dict) -> dict:
    return {k: cfg[k] for k in (
        "strategy", "direction", "sl_label", "sl_mode", "sl_value",
        "trail_mult", "partial_r", "tp_r", "risk_cash") if k in cfg}


def evaluate_series(prepared: list[tuple], rulebooks: list[tuple],
                    n_paths: int = 500,
                    risk_pcts: list[float] | None = None) -> pd.DataFrame:
    risk_pcts = [0.01] if not risk_pcts else list(risk_pcts)
    rows = []
    for cfg, fixed_series, ladder_series in prepared:
        identity = _identity(cfg)
        for rp in risk_pcts:
            scale = float(rp) / 0.01
            fixed_paths = bootstrap_paths(
                fixed_series * scale, n_paths, MC_WINDOW, MC_BLOCK, SEED)
            ladder_paths = (bootstrap_paths(
                ladder_series * scale, n_paths, MC_WINDOW, MC_BLOCK, SEED)
                if ladder_series is not None and len(ladder_series) else None)
            for firm, program, norm, rb in rulebooks:
                fixed = _mc(fixed_paths, rb)
                ml_allowed = bool(norm.get("martingale_allowed", False))
                ladder = (_mc(ladder_paths, rb)
                          if (ml_allowed and ladder_paths is not None) else None)
                if ladder is not None and ladder["avg_monthly_income_funded"] > fixed["avg_monthly_income_funded"]:
                    effective, mode = ladder, "ladder"
                else:
                    effective, mode = fixed, "fixed"
                rows.append({
                    **identity,
                    "risk_pct": float(rp),
                    "firm": firm,
                    "program": program,
                    "martingale_allowed": ml_allowed,
                    "effective_mode": mode,
                    "effective_payout_rate": effective["payout_rate"],
                    "effective_funded_rate": effective["funded_rate"],
                    "effective_monthly": effective["avg_monthly_income_funded"],
                    "fixed_payout_rate": fixed["payout_rate"],
                    "fixed_funded_rate": fixed["funded_rate"],
                    "fixed_monthly": fixed["avg_monthly_income_funded"],
                    "fixed_blown_rate": fixed["blown_rate"],
                    "fixed_days_to_pass": fixed["avg_days_to_pass_all"],
                    "fixed_days_to_funded": fixed["avg_days_to_funded_all"],
                    "ladder_payout_rate": ladder["payout_rate"] if ladder else np.nan,
                    "ladder_funded_rate": ladder["funded_rate"] if ladder else np.nan,
                    "ladder_monthly": ladder["avg_monthly_income_funded"] if ladder else np.nan,
                    "p1_target_pct": rb["p1_target_pct"],
                    "p2_target_pct": rb["p2_target_pct"],
                    "max_dd_pct": rb["max_dd_pct"],
                    "daily_dd_pct": rb["daily_dd_pct"],
                    "fee_usd": rb["fee_usd"],
                    "profit_split": rb["profit_split"],
                    "payout_days": rb["payout_days"],
                })
    return pd.DataFrame(rows)


def evaluate_candidates(h1: pd.DataFrame, candidates: list[dict],
                        n_paths: int = 500, risk_pct: float = 0.01,
                        init_balance: float = 10000.0,
                        include_ladder: bool = True,
                        risk_pcts: list[float] | None = None) -> pd.DataFrame:
    prepared = prepare_base_series(h1, candidates, init_balance, include_ladder)
    return evaluate_series(prepared, list(iter_firm_programs()), n_paths,
                           risk_pcts or [risk_pct])


def combine_series(series_list: list[np.ndarray], total_risk_pct: float,
                   init_balance: float = 10000.0) -> np.ndarray:
    """Equal-weight sum of 1%-risk daily series, scaled to ``total_risk_pct``."""
    k = len(series_list)
    if k == 0:
        return np.zeros(0, dtype=np.float64)
    scale = (float(total_risk_pct) / k) / 0.01
    n = min(len(s) for s in series_list)
    out = np.zeros(n, dtype=np.float64)
    for s in series_list:
        out += s[:n] * scale
    return out


def evaluate_portfolios(prepared: list[tuple], rulebooks: list[tuple],
                        n_paths: int = 500, risk_pct: float = 0.02,
                        sizes: tuple[int, ...] = (2, 4, 8)) -> pd.DataFrame:
    """Diversified sleeves: equal-weight top-K candidates in one account."""
    rows = []
    for k in sizes:
        if len(prepared) < k:
            continue
        combined = combine_series([p[1] for p in prepared[:k]], risk_pct)
        name = f"portfolio_top{k}"
        paths = bootstrap_paths(combined, n_paths, MC_WINDOW, MC_BLOCK, SEED)
        for firm, program, norm, rb in rulebooks:
            m = _mc(paths, rb)
            rows.append({
                "strategy": name, "direction": "mix", "sleeves": k,
                "risk_pct": float(risk_pct),
                "firm": firm, "program": program,
                "effective_mode": "fixed",
                "effective_payout_rate": m["payout_rate"],
                "effective_funded_rate": m["funded_rate"],
                "effective_monthly": m["avg_monthly_income_funded"],
                "fixed_payout_rate": m["payout_rate"],
                "fixed_funded_rate": m["funded_rate"],
                "fixed_monthly": m["avg_monthly_income_funded"],
                "fixed_blown_rate": m["blown_rate"],
                "fixed_days_to_pass": m["avg_days_to_pass_all"],
                "fixed_days_to_funded": m["avg_days_to_funded_all"],
                "p1_target_pct": rb["p1_target_pct"],
                "p2_target_pct": rb["p2_target_pct"],
                "max_dd_pct": rb["max_dd_pct"],
                "daily_dd_pct": rb["daily_dd_pct"],
                "fee_usd": rb["fee_usd"],
                "profit_split": rb["profit_split"],
                "payout_days": rb["payout_days"],
            })
    return pd.DataFrame(rows)


def best_per_program(all_evals: pd.DataFrame) -> pd.DataFrame:
    """Pick the best candidate for each firm x program.

    Primary: effective monthly funded income (higher is better).  Tie-break:
    effective payout rate, then effective funded rate, then strategy name.
    """
    if all_evals.empty:
        return all_evals
    df = all_evals.copy()
    df["_key"] = list(zip(df["effective_monthly"], df["effective_payout_rate"],
                          df["effective_funded_rate"]))
    idx = []
    for _, grp in df.groupby(["firm", "program"]):
        g = grp.sort_values(
            ["effective_monthly", "effective_payout_rate",
             "effective_funded_rate", "strategy"],
            ascending=[False, False, False, True])
        idx.append(g.index[0])
    cols = [c for c in df.columns if c != "_key"]
    return df.loc[idx, cols].sort_values("effective_monthly", ascending=False)


def select_portfolio(best: pd.DataFrame, n_accounts: int = 6,
                     exclude_instant: bool = True) -> pd.DataFrame:
    """Greedy diversified portfolio: at most one account per firm first.

    ``exclude_instant`` drops programs with a zero phase-1 target (instant /
    direct funding).  Those are a different product from a 2-step evaluation and
    otherwise dominate any monthly-income ranking.
    """
    if best.empty:
        return best
    pool = best
    if exclude_instant and "p1_target_pct" in pool.columns:
        pool = pool[pool["p1_target_pct"] > 0]
        if pool.empty:
            pool = best
    chosen = []
    used = set()
    for _, row in pool.sort_values("effective_monthly", ascending=False).iterrows():
        if row["firm"] in used:
            continue
        chosen.append(row)
        used.add(row["firm"])
        if len(chosen) >= n_accounts:
            break
    if len(chosen) < n_accounts:
        for _, row in pool.sort_values("effective_monthly", ascending=False).iterrows():
            if any(row["firm"] == c["firm"] and row["program"] == c["program"] for c in chosen):
                continue
            chosen.append(row)
            if len(chosen) >= n_accounts:
                break
    return pd.DataFrame(chosen).reset_index(drop=True)


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------

def write_results(run_dir: Path, manifest: dict, all_evals: pd.DataFrame,
                  best: pd.DataFrame, portfolio: pd.DataFrame,
                  portfolio_evals: pd.DataFrame | None = None,
                  portfolio_best: pd.DataFrame | None = None) -> None:
    run_dir.mkdir(parents=True, exist_ok=False)
    with open(run_dir / "config.json", "w") as f:
        json.dump(manifest, f, indent=2, default=str)
    all_evals.to_csv(run_dir / "ranking_all.csv", index=False)
    best.to_csv(run_dir / "best_per_program.csv", index=False)
    portfolio.to_csv(run_dir / "portfolio.csv", index=False)
    if portfolio_evals is not None:
        portfolio_evals.to_csv(run_dir / "portfolio_all.csv", index=False)
    if portfolio_best is not None:
        portfolio_best.to_csv(run_dir / "portfolio_best.csv", index=False)

    lines = ["# Prop-Firm Ranking (DEVELOPMENT only)", ""]
    lines.append(f"Run: `{manifest['run_id']}`")
    lines.append(f"Candidates: {manifest['n_candidates']} | MC paths: {manifest['mc']['n_paths']} | seed {manifest['seed']}")
    lines.append("")
    lines.append("## Best configuration per firm / program")
    lines.append("")
    lines.append("| Firm | Program | Strategy | Mode | $/month | Payout | Funded | Blown |")
    lines.append("|---|---|---|---|---|---|---|---|")
    for _, r in best.iterrows():
        lines.append(
            f"| {r['firm']} | {r['program']} | {r['strategy']} | {r['effective_mode']} | "
            f"${r['effective_monthly']:.2f} | {r['effective_payout_rate']:.3f} | "
            f"{r['effective_funded_rate']:.3f} | {r['fixed_blown_rate']:.3f} |")
    lines.append("")
    lines.append("## Portfolio (one account per firm)")
    lines.append("")
    for i, r in portfolio.reset_index(drop=True).iterrows():
        lines.append(f"{i + 1}. {r['firm']} / {r['program']} — ${r['effective_monthly']:.2f}/month "
                     f"({r['effective_mode']}, risk {r.get('risk_pct', 0)*100:.1f}%)")
    if portfolio_best is not None and not portfolio_best.empty:
        lines.append("")
        lines.append("## Diversified sleeves (equal-weight top-K, one account)")
        lines.append("")
        lines.append("| Firm | Program | Sleeves | Risk | $/month | Funded | Payout |")
        lines.append("|---|---|---|---|---|---|---|")
        shown = portfolio_best
        if "p1_target_pct" in shown.columns:
            shown = shown[shown["p1_target_pct"] > 0]
        for _, r in shown.iterrows():
            lines.append(f"| {r['firm']} | {r['program']} | {int(r['sleeves'])} | "
                         f"{r['risk_pct']*100:.1f}% | ${r['effective_monthly']:.2f} | "
                         f"{r['effective_funded_rate']:.3f} | {r['effective_payout_rate']:.3f} |")
    lines.append("")
    lines.append("Selection is DEVELOPMENT-only (AGENTS section 3); no HOLDOUT touch.")
    with open(run_dir / "report.md", "w") as f:
        f.write("\n".join(lines) + "\n")


def run_ranking(winner_path: str | Path, h1_csv: str | Path,
                output_dir: str | Path = "results/runs", mode: str = "auto",
                top: int = 12, n_paths: int = 500, risk_pct: float = 0.01,
                include_ladder: bool = True,
                risk_pcts: list[float] | None = None,
                portfolio_sizes: tuple[int, ...] = (2, 4, 8),
                max_risk: float | None = None) -> dict:
    h1 = btcore.load_data(h1_csv)
    candidates = load_candidate_configs(winner_path, mode=mode, top=top)
    print(f"candidates: {len(candidates)} | DEVELOPMENT bars: {len(splits.slice_development(h1)):,}")
    risk_levels = list(risk_pcts) if risk_pcts else [risk_pct]
    if max_risk is not None:
        risk_levels = [r for r in risk_levels if r <= max_risk] or [min(risk_levels)]
    prepared = prepare_base_series(h1, candidates, include_ladder=include_ladder)
    rulebooks = list(iter_firm_programs())
    all_evals = evaluate_series(prepared, rulebooks, n_paths=n_paths,
                                risk_pcts=risk_levels)
    portfolio_evals = evaluate_portfolios(
        prepared, rulebooks, n_paths=n_paths,
        risk_pct=(max(risk_levels) if len(risk_levels) > 1 else risk_pct),
        sizes=portfolio_sizes)
    portfolio_best = best_per_program(portfolio_evals) if not portfolio_evals.empty else portfolio_evals
    from pathlib import Path as _P
    from datetime import datetime, timezone
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_dir = _P(output_dir) / f"{ts}_prop_firms_rank"
    best = best_per_program(all_evals)
    portfolio = select_portfolio(best, 6)
    code_files = [
        Path(__file__).resolve(),
        (paths.ROOT / "src" / "prop_accounts.py"),
        (paths.ROOT / "src" / "strategies.py"),
        (paths.ROOT / "src" / "btcore.py"),
        (paths.ROOT / "src" / "splits.py"),
        (paths.ROOT / "scripts" / "rank_prop_firms.py"),
    ]
    rulebook_files = sorted((paths.CONFIG / "prop_firms").glob("*.json"))
    manifest = {
        "run_id": run_dir.name,
        "sweep": "prop_firms_rank",
        "created_at": ts,
        "winner_manifest": str(winner_path),
        "code_sha256": {f.name: paths.sha256_file(f) for f in code_files if f.exists()},
        "rulebook_sha256": {f.name: paths.sha256_file(f) for f in rulebook_files},
        "rulebook_fields_verified": False,
        "decision_log": "DEVELOPMENT-only ranking; HOLDOUT untouched; no production claim",
        "mode": mode,
        "n_candidates": len(candidates),
        "candidates": candidates,
        "data_sha256": paths.sha256_file(_P(h1_csv)),
        "split_bounds": {
            "development_start": splits.DEVELOPMENT_START,
            "development_end_exclusive": splits.DEVELOPMENT_END,
            "holdout_start": splits.HOLDOUT_START,
            "holdout_end_exclusive": splits.HOLDOUT_END,
        },
        "costs": DEFAULT_COSTS,
        "risk_pct": risk_pct,
        "risk_levels": risk_levels,
        "max_risk": max_risk,
        "portfolio_sizes": list(portfolio_sizes),
        "ladder": {
            "enabled": include_ladder,
            "mult": LADDER_MULT,
            "cap_pct": LADDER_CAP_PCT,
            "max_levels": LADDER_MAX_LEVELS,
        },
        "mc": {"method": "circular block bootstrap", "n_paths": n_paths,
               "window_days": MC_WINDOW, "block_mean": MC_BLOCK},
        "seed": SEED,
        "test_rows_used": 0,
    }
    write_results(run_dir, manifest, all_evals, best, portfolio,
                  portfolio_evals=portfolio_evals, portfolio_best=portfolio_best)
    print(f"wrote {run_dir}")
    return {"run_dir": str(run_dir), "best": best, "portfolio": portfolio,
            "all": all_evals, "portfolio_all": portfolio_evals,
            "portfolio_best": portfolio_best}
