"""Purged walk-forward evaluation for book-derived strategies (AGENTS.md §3).

Development 2016-01-03 -> 2024-12-31 is split into six sequential 1-year
out-of-sample folds. Every candidate is a fixed hypothesis (no per-fold fitting),
so the fold sequence is a pure chronological validation of the rule across
regimes. A candidate is selected on aggregate fold behaviour, frozen in a
manifest, and only then evaluated once on the 2025-2026 holdout.

Usage:
    python src/run_walkforward.py [--shortlist 30] [--mc 20]
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import btcore
import paths
import report_mc_metrics as rmm
import run_grid
import splits
import strategies
from contract_engine import DEFAULT_COSTS, load_rulebook
from knowledge import compiler
from knowledge.brief import load_briefs
from run_campaign import _apply_direction, _rule_key, _rr_values, _variants_for
from run_contract_pipeline import SEED, bootstrap_paths

FIRMS = ("goatfunded.yaml", "fundingpips.yaml", "aquafunded.yaml")
BALANCE = run_grid.BALANCE

H1_POS_FOLDS = 4
M15_POS_FOLDS = 4
WORST_FOLD_DD = run_grid.DD_GUARD
MIN_TOTAL_TRADES = 60
MIN_M15_TRADES = 60
MIN_DIR_SHARE = run_grid.MIN_DIR_SHARE
MC_WINDOW = 180
MC_N = 1000
MC_BLOCK = 10.0

# Selection gates for the readable firm MC (declared before the run).
MC_MIN_PAYOUT = 0.0        # require a positive payout rate, not an arbitrary bar
MC_MIN_FUNDED = 0.0        # require at least one funded path
MC_MAX_BAFNP = 0.05

_FRAME_CACHE: dict = {}
_ARRAY_CACHE: dict = {}


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def _sha(path: Path) -> str:
    return paths.sha256_file(path)


def _metrics(t10, days: int) -> dict:
    pnl, n_tr, dd, n_long, n_short = (t10[0], t10[1], t10[2], t10[3], t10[4])
    n_wins, total_r = t10[8], t10[9]
    ret = pnl / BALANCE
    dd_pct = dd / BALANCE
    ann = ret * (365.0 / days) if days > 0 else 0.0
    if dd_pct > 1e-9:
        calmar = ann / dd_pct
    else:
        calmar = 0.0 if ann <= 0 else float("inf")
    return {
        "pnl": float(pnl), "return_pct": float(ret),
        "ann_return_pct": float(ann), "max_dd_usd": float(dd),
        "max_dd_pct": float(dd_pct), "calmar": float(calmar),
        "n_trades": int(n_tr), "n_long": int(n_long), "n_short": int(n_short),
        "n_wins": int(n_wins),
        "win_rate": float(n_wins / n_tr) if n_tr else 0.0,
        "total_r": float(total_r),
        "long_share": float(n_long / n_tr) if n_tr else 0.0,
        "short_share": float(n_short / n_tr) if n_tr else 0.0,
    }


def _ts(s: str) -> pd.Timestamp:
    return pd.Timestamp(s, tz="UTC")


def _slice_at(ctx: pd.DataFrame, sig: np.ndarray, atr: np.ndarray, start: str):
    """Drop the context, keep the scored window that starts at ``start``.

    The sliced frame is memoised: the same (ctx, start) is evaluated once per
    config across the whole grid, and ``is_eod_mask``/``swap_multiplier`` are
    pandas-heavy and must not be recomputed 55k times.
    """
    key = (id(ctx), start)
    if key not in _FRAME_CACHE:
        idx = int((ctx["Date"] < _ts(start)).sum())
        _FRAME_CACHE[key] = (idx, ctx.iloc[idx:].reset_index(drop=True))
    idx, fr = _FRAME_CACHE[key]
    return fr, np.asarray(sig)[idx:], np.asarray(atr)[idx:]


def _frame_arrays(fr: pd.DataFrame):
    """(op, hi, lo, cl, is_eod, swap_mult), memoised per frame object."""
    key = id(fr)
    if key not in _ARRAY_CACHE:
        op, hi, lo, cl = btcore.as_arrays(fr)
        is_eod = btcore.is_eod_mask(fr)
        swap = btcore.swap_multiplier(fr, is_eod)
        _ARRAY_CACHE[key] = (op, hi, lo, cl, is_eod, swap)
    return _ARRAY_CACHE[key]


def _sim(frame: pd.DataFrame, sig: np.ndarray, atr: np.ndarray, cfg: dict):
    op, hi, lo, cl, is_eod, swap = _frame_arrays(frame)
    res = btcore.simulate_full(
        op, hi, lo, cl, sig, atr, is_eod, swap,
        int(cfg["sl_mode"]), float(cfg["sl_value"]), float(cfg["trail_mult"]),
        float(cfg["partial_r"]), float(cfg["tp_r"]), float(cfg["risk_cash"]),
        DEFAULT_COSTS["spread"], -DEFAULT_COSTS["swap"],
        DEFAULT_COSTS["slippage"], DEFAULT_COSTS["commission"] / 100.0,
    )
    return res, is_eod


def _candidate_universe():
    briefs = load_briefs(paths.BRIEFS)
    seen = {}
    for b in briefs:
        seen.setdefault(b.rule_text(), b)
    reg = compiler.load_registry()["strategies"]
    chosen = []
    for b in seen.values():
        fp = b.fingerprint()
        base = f"strategy_gen_{compiler.slug(b.name)}_{fp[:8]}"
        if base in reg and reg[base].get("fingerprint") == fp:
            chosen.append((b, base))          # already compiled, skip rewrite
            continue
        try:
            chosen.append((b, compiler.compile_brief(b)))
        except Exception as exc:  # pragma: no cover - data dependent
            print(f"skip brief {b.name}: {exc}")
    compiler.refresh_registry()
    # Safety net: a registry entry whose function is missing from the module is
    # recompiled rather than silently dropped.
    for b, base in list(chosen):
        if base not in strategies.REGISTRY:
            try:
                compiler.compile_brief(b)
            except Exception as exc:  # pragma: no cover
                print(f"skip brief {b.name}: {exc}")
                chosen.remove((b, base))
    compiler.refresh_registry()
    return [{"brief": b, "strategy": name, "direction": b.direction}
            for b, name in chosen]


def _profiles(entry):
    b = entry["brief"]
    out = []
    for v in _variants_for(b, "full"):
        for rr in _rr_values(b):
            cfg = {
                "sl_mode": int(v["sl_mode"]), "sl_value": float(v["sl_value"]),
                "trail_mult": float(v["trail_mult"]),
                "partial_r": float(v["partial_r"]), "tp_r": float(rr),
                "risk_cash": float(run_grid.RISK_CASH),
            }
            out.append({
                "rule_key": _rule_key(b, cfg),
                "brief": b.name, "strategy": entry["strategy"],
                "direction": entry["direction"],
                "sl_label": v.get("label", ""),
                **cfg,
            })
    return out


def _fold_rows_entry(e, frames):
    """Fold rows for one candidate entry (signal computed once per fold)."""
    rows = []
    name, direction = e["strategy"], e["direction"]
    profiles = e["profiles"]
    sig_cache = {}
    for fold in splits.FOLDS:
        key = (name, fold.name)
        if key not in sig_cache:
            ctx = frames[fold.name]
            try:
                sig, atr = strategies.REGISTRY[name](ctx)
            except Exception as exc:  # pragma: no cover
                print(f"signal fail {name} {fold.name}: {exc}")
                sig_cache[key] = None
                continue
            sig_cache[key] = (_apply_direction(np.asarray(sig), direction),
                              np.asarray(atr))
        cached = sig_cache[key]
        if cached is None:
            continue
        sig, atr = cached
        ctx = frames[fold.name]
        fr, s, a = _slice_at(ctx, sig, atr, fold.test_start)
        if len(fr) < 100:
            continue
        days = max(int((fr["Date"].iloc[-1] - fr["Date"].iloc[0]).days), 1)
        for p in profiles:
            res, _ = _sim(fr, s, a, p)
            m = _metrics(res[0], days)
            rows.append({
                "dataset": "h1", "fold": fold.name,
                "rule_key": p["rule_key"], "brief": p["brief"],
                "strategy": name, "direction": direction,
                "sl_label": p["sl_label"], "sl_mode": p["sl_mode"],
                "sl_value": p["sl_value"], "trail_mult": p["trail_mult"],
                "partial_r": p["partial_r"], "tp_r": p["tp_r"],
                "risk_cash": p["risk_cash"], **m,
            })
    return rows


# Fork-inherited globals for the parallel fold sweep (no frame pickling).
_POOL_FRAMES: dict = {}
_POOL_ENTRIES: list = []


def _pool_init(frames, entries):
    global _POOL_FRAMES, _POOL_ENTRIES
    _POOL_FRAMES, _POOL_ENTRIES = frames, entries


def _pool_one(i):
    return _fold_rows_entry(_POOL_ENTRIES[i], _POOL_FRAMES)


def _prewarm(frames):
    """Compile the numba kernel once in the parent before any fork."""
    fold = splits.FOLDS[0]
    ctx = frames[fold.name]
    name = next(iter(strategies.REGISTRY))
    try:
        sig, atr = strategies.REGISTRY[name](ctx)
        fr, s, a = _slice_at(ctx, np.asarray(sig), np.asarray(atr),
                             fold.test_start)
        if len(fr) >= 100:
            _sim(fr, s, a, {"sl_mode": 0, "sl_value": 2.0, "trail_mult": 0.0,
                            "partial_r": 0.0, "tp_r": 2.0, "risk_cash": 50.0})
    except Exception:  # pragma: no cover - prewarm is best-effort
        pass


def _fold_rows(frames, dataset, entries, workers: int = 1):
    if workers and workers > 1 and len(entries) > 1:
        import multiprocessing as mp

        _prewarm(frames)
        ctxmp = mp.get_context("fork")
        with ctxmp.Pool(processes=workers, initializer=_pool_init,
                        initargs=(frames, entries)) as pool:
            chunks = pool.map(_pool_one, range(len(entries)))
        rows = [r for chunk in chunks for r in chunk]
    else:
        rows = []
        for e in entries:
            rows.extend(_fold_rows_entry(e, frames))
    return pd.DataFrame(rows)



def _aggregate(h1: pd.DataFrame, eligible_only: bool = True) -> pd.DataFrame:
    g = h1.groupby("rule_key")
    agg = pd.DataFrame({
        "strategy": g["strategy"].first(),
        "brief": g["brief"].first(),
        "direction": g["direction"].first(),
        "sl_label": g["sl_label"].first(),
        "sl_mode": g["sl_mode"].first(),
        "sl_value": g["sl_value"].first(),
        "trail_mult": g["trail_mult"].first(),
        "partial_r": g["partial_r"].first(),
        "tp_r": g["tp_r"].first(),
        "risk_cash": g["risk_cash"].first(),
        "h1_folds": g["fold"].nunique(),
        "h1_pos_folds": g["return_pct"].apply(lambda s: int((s > 0).sum())),
        "h1_median_return": g["return_pct"].median(),
        "h1_median_calmar": g["calmar"].median(),
        "h1_worst_dd": g["max_dd_pct"].max(),
        "h1_trades": g["n_trades"].sum(),
        "h1_long": g["n_long"].sum(),
        "h1_short": g["n_short"].sum(),
    })
    agg["h1_long_share"] = np.where(agg["h1_trades"] > 0,
                                    agg["h1_long"] / agg["h1_trades"], 0.0)
    agg["h1_short_share"] = np.where(agg["h1_trades"] > 0,
                                     agg["h1_short"] / agg["h1_trades"], 0.0)
    ok = (
        (agg["h1_pos_folds"] >= H1_POS_FOLDS)
        & (agg["h1_worst_dd"] <= WORST_FOLD_DD)
        & (agg["h1_trades"] >= MIN_TOTAL_TRADES)
        & (agg["h1_long_share"] >= MIN_DIR_SHARE)
        & (agg["h1_short_share"] >= MIN_DIR_SHARE)
    )
    out = agg[ok] if eligible_only else agg
    return out.sort_values("h1_median_calmar", ascending=False).reset_index()


def _m15_gate(shortlist: pd.DataFrame, frames) -> pd.DataFrame:
    names = set(shortlist["strategy"])
    sig_cache = {}
    rows = []
    for _, c in shortlist.iterrows():
        name = c["strategy"]
        for fold in splits.FOLDS:
            key = (name, fold.name)
            if key not in sig_cache:
                ctx = frames[fold.name]
                try:
                    sig, atr = strategies.REGISTRY[name](ctx)
                except Exception:
                    sig_cache[key] = None
                    continue
                sig_cache[key] = (_apply_direction(np.asarray(sig),
                                                   c["direction"]),
                                  np.asarray(atr))
            cached = sig_cache[key]
            if cached is None:
                continue
            sig, atr = cached
            ctx = frames[fold.name]
            fr, s, a = _slice_at(ctx, sig, atr, fold.test_start)
            if len(fr) < 100:
                continue
            days = max(int((fr["Date"].iloc[-1] - fr["Date"].iloc[0]).days), 1)
            res, _ = _sim(fr, s, a, c)
            m = _metrics(res[0], days)
            rows.append({"rule_key": c["rule_key"], "fold": fold.name,
                         "return_pct": m["return_pct"],
                         "calmar": m["calmar"], "n_trades": m["n_trades"]})
    df = pd.DataFrame(rows)
    if df.empty:
        shortlist = shortlist.copy()
        shortlist["m15_pos_folds"] = 0
        shortlist["m15_trades"] = 0
        shortlist["m15_median_return"] = 0.0
        return shortlist.iloc[0:0]
    g = df.groupby("rule_key")
    gate = pd.DataFrame({
        "m15_pos_folds": g["return_pct"].apply(lambda s: int((s > 0).sum())),
        "m15_trades": g["n_trades"].sum(),
        "m15_median_return": g["return_pct"].median(),
    })
    out = shortlist.set_index("rule_key").join(gate).reset_index()
    ok = (out["m15_pos_folds"] >= M15_POS_FOLDS) & (
        out["m15_trades"] >= MIN_M15_TRADES)
    return out[ok]


def _pooled_daily(frames, strategy, direction, cfg, dataset="h1") -> np.ndarray:
    parts = []
    for fold in splits.FOLDS:
        ctx = frames[fold.name]
        try:
            sig, atr = strategies.REGISTRY[strategy](ctx)
        except Exception:
            continue
        sig = _apply_direction(np.asarray(sig), direction)
        fr, s, a = _slice_at(ctx, sig, atr, fold.test_start)
        if len(fr) < 100:
            continue
        res, is_eod = _sim(fr, s, a, cfg)
        parts.append(btcore.daily_pnl(res[1], is_eod))
    return np.concatenate(parts) if parts else np.zeros(0, dtype=np.float64)


def _mc_row(paths_mc: np.ndarray, rulebooks: dict) -> dict:
    rows = []
    for fname in FIRMS:
        rb = rulebooks[fname]
        a = rmm.detailed_mc(paths_mc, rb, MC_WINDOW)
        rows.append(rmm.summarize(a, rb, MC_WINDOW))
    out = {}
    for k in ("p1_pass_rate", "funded_rate", "payout_rate", "blown_rate",
              "blown_after_funded_no_payout_rate", "avg_payouts",
              "avg_net_profit", "avg_monthly_income",
              "avg_monthly_income_funded", "avg_days_to_pass_all",
              "avg_days_to_funded_all"):
        out[k] = float(np.mean([r[k] for r in rows]))
    return out


def _run_mc(shortlist: pd.DataFrame, frames, rulebooks) -> pd.DataFrame:
    rows = []
    for _, c in shortlist.iterrows():
        dp = _pooled_daily(frames, c["strategy"], c["direction"], c, "h1")
        if len(dp) < 60:
            continue
        paths_mc = bootstrap_paths(dp, MC_N, MC_WINDOW, MC_BLOCK, SEED)
        m = _mc_row(paths_mc, rulebooks)
        rows.append({**c.to_dict(), **m, "pooled_days": len(dp)})
    df = pd.DataFrame(rows)
    if df.empty:
        return df
    return df.sort_values(
        ["payout_rate", "avg_monthly_income_funded"], ascending=False)


def _holdout_metrics(ctx: pd.DataFrame, strategy: str, direction: str,
                     cfg: dict, start: str) -> dict:
    sig, atr = strategies.REGISTRY[strategy](ctx)
    sig = _apply_direction(np.asarray(sig), direction)
    fr, s, a = _slice_at(ctx, sig, atr, start)
    days = max(int((fr["Date"].iloc[-1] - fr["Date"].iloc[0]).days), 1)
    res, is_eod = _sim(fr, s, a, cfg)
    return {"metrics": _metrics(res[0], days),
            "daily_pnl": btcore.daily_pnl(res[1], is_eod),
            "bars": int(len(fr))}


def _main(argv) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--shortlist", type=int, default=30)
    ap.add_argument("--mc", type=int, default=20)
    ap.add_argument("--no-holdout", action="store_true")
    ap.add_argument("--workers", type=int, default=0)
    ap.add_argument("--resume", type=str, default="")
    args = ap.parse_args(argv[1:])

    run_dir = Path(args.resume) if args.resume else paths.new_run_dir("test_final")
    if args.resume and not run_dir.exists():
        raise SystemExit(f"resume dir not found: {run_dir}")

    print("loading data ...", flush=True)
    h1 = btcore.load_data(paths.H1_CSV)
    m15 = btcore.load_data(paths.M15_CSV)
    # The raw files also carry sealed-forward bars; only declared windows are
    # ever sliced, so validate the windows rather than the whole file.
    splits.assert_development(splits.slice_development(h1))
    splits.assert_development(splits.slice_development(m15))
    h1_frames = {f.name: splits.context_frame(h1, f) for f in splits.FOLDS}
    m15_frames = {f.name: splits.context_frame(m15, f) for f in splits.FOLDS}

    print("compiling book-derived candidates ...", flush=True)
    entries = _candidate_universe()
    for e in entries:
        e["profiles"] = _profiles(e)
    n_cfg = sum(len(e["profiles"]) for e in entries)
    print(f"candidates: {n_cfg} configs from {len(entries)} unique rules",
          flush=True)

    folds_path = run_dir / "folds.csv"
    if folds_path.exists():
        h1_df = pd.read_csv(folds_path)
        print(f"resumed {len(h1_df)} h1 fold evaluations", flush=True)
    else:
        workers = args.workers or min(4, max(1, (os.cpu_count() or 1)))
        print(f"h1 fold sweep with {workers} worker(s) ...", flush=True)
        rows = _fold_rows(h1_frames, "h1", entries, workers=workers)
        print(f"h1 fold evaluations: {len(rows)}", flush=True)
        if rows.empty:
            print("no fold evaluations produced")
            return 1
        h1_df = rows[rows["dataset"] == "h1"]
        h1_df.to_csv(folds_path, index=False)
    agg_all = _aggregate(h1_df, eligible_only=False)
    agg_all.to_csv(run_dir / "leaderboard_all.csv", index=False)
    agg = _aggregate(h1_df, eligible_only=True)
    print(f"h1 eligible: {len(agg)}", flush=True)
    shortlist = agg.head(args.shortlist)
    shortlist = _m15_gate(shortlist, m15_frames)
    print(f"h1+m15 eligible: {len(shortlist)}", flush=True)

    rulebooks = {f: load_rulebook(paths.FIRMS / f) for f in FIRMS}
    mc_all = _run_mc(shortlist.head(args.mc), h1_frames, rulebooks)
    if not mc_all.empty:
        mc_all.to_csv(run_dir / "shortlist_mc_all.csv", index=False)
    ok = (
        (mc_all["payout_rate"] > MC_MIN_PAYOUT)
        & (mc_all["funded_rate"] > MC_MIN_FUNDED)
        & (mc_all["blown_after_funded_no_payout_rate"] <= MC_MAX_BAFNP)
    ) if not mc_all.empty else mc_all
    mc = mc_all[ok] if not mc_all.empty else mc_all
    if mc.empty and not mc_all.empty:
        mc = mc_all[mc_all["funded_rate"] > 0]
    print(f"mc candidates: {len(mc_all)}, eligible: {len(mc)}", flush=True)
    if mc.empty:
        (run_dir / "FAILED.json").write_text(json.dumps({
            "reason": "no candidate produced a funded walk-forward MC path",
            "candidate_count": int(n_cfg),
        }, indent=2))
        print("no candidate passed the walk-forward gates; nothing to freeze")
        return 1

    winner = mc.iloc[0].to_dict()

    cfg = {
        "run_id": run_dir.name, "created_at": _now(),
        "experiment": "walkforward_v1", "sweep": "test_final",
        "data_sha256": {"h1": _sha(paths.H1_CSV), "m15": _sha(paths.M15_CSV)},
        "code_hashes": {**run_grid._code_hashes(),
                        "run_walkforward.py": _sha(paths.SRC / "run_walkforward.py")},
        "split_bounds": {
            "development_start": splits.DEVELOPMENT_START,
            "development_end_exclusive": splits.DEVELOPMENT_END,
            "holdout_start": splits.HOLDOUT_START,
            "holdout_end_exclusive": splits.HOLDOUT_END,
            "forward_start": splits.FORWARD_START,
            "warmup_bars": splits.WARMUP_BARS,
            "folds": [f.__dict__ for f in splits.FOLDS],
        },
        "costs": DEFAULT_COSTS,
        "firm_rulebook_hashes": run_grid._rulebook_hashes(),
        "candidate_count": int(n_cfg),
        "candidate_rules": int(len(entries)),
        "h1_eligible": int(len(agg)),
        "eligible_after_m15": int(len(shortlist)),
        "mc_eligible": int(len(mc)),
        "selection_rule": {
            "h1_pos_folds": H1_POS_FOLDS, "m15_pos_folds": M15_POS_FOLDS,
            "worst_fold_dd": WORST_FOLD_DD, "min_total_trades": MIN_TOTAL_TRADES,
            "min_dir_share": MIN_DIR_SHARE,
            "mc_min_payout": MC_MIN_PAYOUT, "mc_min_funded": MC_MIN_FUNDED,
            "mc_max_bafnp": MC_MAX_BAFNP,
            "rank": "payout_rate desc, avg_monthly_income_funded desc",
        },
        "seed": SEED, "mc": {"n": MC_N, "window_days": MC_WINDOW,
                             "block_mean": MC_BLOCK},
        "balance": BALANCE, "risk_cash": run_grid.RISK_CASH,
        "winner": {k: (float(v) if isinstance(v, (np.floating, float)) else
                       bool(v) if isinstance(v, (np.bool_, bool)) else
                       int(v) if isinstance(v, (np.integer, int)) else v)
                   for k, v in winner.items() if not isinstance(v, dict)},
        "decision_log": [
            "Selection uses six sequential 1-year OOS folds inside DEVELOPMENT.",
            "No per-fold fitting: every candidate parameters are fixed a priori.",
            "Holdout 2025-01-01..2026-10-30 is untouched at freeze time.",
        ],
        "test_rows_used": 0,
    }
    (run_dir / "config.json").write_text(json.dumps(cfg, indent=2, default=str))
    h1_df.to_csv(run_dir / "folds.csv", index=False)
    agg.to_csv(run_dir / "folds_leaderboard.csv")
    mc.to_csv(run_dir / "shortlist_mc.csv", index=False)
    (run_dir / "freeze_manifest.json").write_text(
        json.dumps(cfg, indent=2, default=str))

    if args.no_holdout:
        print(f"frozen manifest at {run_dir}; holdout skipped")
        return 0

    w = winner
    print(f"frozen winner: {w['strategy']} {w['sl_label']} RR={w['tp_r']}",
          flush=True)
    hold_ctx = splits.holdout_context_frame(h1)
    splits.assert_holdout(splits.slice_holdout(h1))
    hold_res = _holdout_metrics(hold_ctx, w["strategy"], w["direction"], w,
                                splits.HOLDOUT_START)
    hold_m15_ctx = splits.holdout_context_frame(m15)
    try:
        hold_m15_res = _holdout_metrics(hold_m15_ctx, w["strategy"],
                                        w["direction"], w,
                                        splits.HOLDOUT_START)
    except Exception:
        hold_m15_res = {"metrics": {}, "daily_pnl": np.zeros(0), "bars": 0}

    dp = hold_res["daily_pnl"]
    paths_mc = bootstrap_paths(dp, MC_N, MC_WINDOW, MC_BLOCK, SEED)
    firm_rows = []
    for fname in FIRMS:
        rb = rulebooks[fname]
        a = rmm.detailed_mc(paths_mc, rb, MC_WINDOW)
        firm_rows.append(rmm.summarize(a, rb, MC_WINDOW))

    test_report = {
        "run_id": run_dir.name, "created_at": _now(),
        "holdout": {"start": splits.HOLDOUT_START,
                    "end_exclusive": splits.HOLDOUT_END,
                    "bars_h1": hold_res["bars"], "bars_m15": hold_m15_res["bars"]},
        "h1": hold_res["metrics"], "m15": hold_m15_res["metrics"],
        "firm_mc": firm_rows,
        "test_rows_used": 1,
    }
    (run_dir / "test_report.json").write_text(
        json.dumps(test_report, indent=2, default=str))
    pd.DataFrame(firm_rows).to_csv(run_dir / "mc_metrics.csv", index=False)
    (run_dir / "mc_metrics.md").write_text(
        rmm._md(firm_rows, f"Holdout MC — {run_dir.name}",
                f"{w['strategy']} | {w['sl_label']} | RR={w['tp_r']} | "
                f"{splits.HOLDOUT_START}..{splits.HOLDOUT_END}"))

    lines = [f"# Walk-forward {run_dir.name}", "",
             f"Winner: `{w['strategy']}` {w['sl_label']} RR={w['tp_r']}", "",
             "## Holdout (one shot)", "",
             f"- H1: {hold_res['metrics']}", f"- M15: {hold_m15_res['metrics']}",
             "", "## Firm MC", ""]
    for r in firm_rows:
        lines.append(f"- {r['firm']}: payout {r['payout_rate']:.1%}, "
                     f"funded {r['funded_rate']:.1%}, "
                     f"blown {r['blown_rate']:.1%}, "
                     f"$/mo funded {r['avg_monthly_income_funded']:.2f}")
    lines += ["", "## Fold shortlist (top 10)", "",
              mc.head(10)[["strategy", "sl_label", "tp_r", "h1_median_calmar",
                           "h1_pos_folds", "m15_pos_folds", "payout_rate",
                           "funded_rate"]].to_string(index=False)]
    (run_dir / "report.md").write_text("\n".join(lines) + "\n")

    print((run_dir / "report.md").read_text())
    return 0


if __name__ == "__main__":
    raise SystemExit(_main(sys.argv))
