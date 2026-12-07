"""Stage A/B/C sweep driver (AGENTS.md sections 6, 7, 11).

All sweeps run on the LEARNING slice only. Every run writes one self-contained
run-id folder with a manifest written BEFORE the run (section 6).

Named date bounds live here (section 3) — do not scatter date literals.
"""

from __future__ import annotations

import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

import btcore
import paths
import splits
import strategies
from contract_engine import DEFAULT_COSTS

# --- Split bounds (section 3, authoritative in splits.py) -------------------
# The legacy names below now point at the chronological development/holdout
# pair. New code should import from splits.py directly.
DEVELOPMENT_START = splits.DEVELOPMENT_START
DEVELOPMENT_END = splits.DEVELOPMENT_END
HOLDOUT_START = splits.HOLDOUT_START
HOLDOUT_END = splits.HOLDOUT_END
FORWARD_START = splits.FORWARD_START

LEARNING_START = DEVELOPMENT_START   # legacy alias
LEARNING_END = DEVELOPMENT_END       # legacy alias, exclusive
TEST_START = HOLDOUT_START           # legacy alias
TEST_END = HOLDOUT_END               # legacy alias, exclusive

LEARNING_ANN_DAYS = 303       # section 11.2 annualisation window (legacy)
MIN_TRADES = 20
MIN_DIR_SHARE = 0.20
DD_GUARD = 0.08
BALANCE = 5000.0
RISK_CASH = 50.0              # per-trade risk in USD for the research grid

# Stage A grids (section 7)
SL_FIXED_GRID = [25.0, 50.0, 75.0, 100.0, 150.0]
SL_ATR_GRID = [1.0, 1.5, 2.0, 3.0]
SL_TRAIL_GRID = [1.0, 1.5, 2.5]
SL_BE_GRID = [1.0, 1.5, 2.0]
SL_BE_TRAIL_GRID = [1.0, 1.5, 2.0]
BE_TRAIL_MULT = 1.5
# Stage B/C shared RR grid (section 7)
RR_GRID = [1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 8.0]

SWEEP_TOKENS = {
    "sl_fixed", "sl_atr", "sl_trail", "sl_be", "sl_be_trail",
    "tp", "rr", "select_mc", "test_final", "contract",
}


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def _sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _code_hashes() -> dict:
    out = {}
    for name in ("run_grid.py", "splits.py", "btcore.py", "strategies.py",
                 "generated_strategies.py", "strategy_dsl.py",
                 "contract_engine.py"):
        p = paths.SRC / name
        if p.exists():
            out[name] = _sha_bytes(p.read_bytes())
    return out


def _rulebook_hashes() -> dict:
    out = {}
    for p in sorted(paths.FIRMS.glob("*.yaml")):
        out[p.name] = _sha_bytes(p.read_bytes())
    return out


def slice_learning(df: pd.DataFrame) -> pd.DataFrame:
    """Legacy name: the DEVELOPMENT slice (selection windows)."""
    return splits.slice_development(df)


def slice_test(df: pd.DataFrame) -> pd.DataFrame:
    """Legacy name: the HOLDOUT slice (one shot after freeze)."""
    return splits.slice_holdout(df)


# ---------------------------------------------------------------------------
# Signal cache — key covers strategy hash, data hash, bar count (section 8)
# ---------------------------------------------------------------------------

SIGNAL_CACHE = paths.CACHE / "signals"


def _strategies_sha() -> str:
    """Hash every module whose code can change signals (section 8)."""
    h = hashlib.sha256()
    for name in ("strategies.py", "generated_strategies.py", "strategy_dsl.py"):
        p = paths.SRC / name
        if p.exists():
            h.update(p.read_bytes())
    return h.hexdigest()


def build_signals(df: pd.DataFrame, strategy_name: str, data_sha: str) -> tuple[np.ndarray, np.ndarray]:
    """Return cached (sig, atr) for (strategy, data, bar count). Atomic writes."""
    SIGNAL_CACHE.mkdir(parents=True, exist_ok=True)
    key = _sha_bytes(
        (
            _strategies_sha()
            + data_sha
            + str(len(df))
            + strategy_name
            + str(btcore.atr_wilder.__name__)
        ).encode()
    )[:32]
    cache_path = SIGNAL_CACHE / f"{key}.npz"
    if cache_path.exists():
        z = np.load(cache_path)
        return z["sig"], z["atr"]
    fn = strategies.REGISTRY[strategy_name]
    sig, atr = fn(df)
    sig = np.ascontiguousarray(sig, dtype=np.int8)
    atr = np.ascontiguousarray(atr, dtype=np.float64)
    tmp = cache_path.parent / f"{cache_path.stem}.{time.time_ns()}.tmp"
    with open(tmp, "wb") as fh:
        np.savez(fh, sig=sig, atr=atr)
    tmp.replace(cache_path)  # atomic
    return sig, atr


# ---------------------------------------------------------------------------
# Metrics (section 11)
# ---------------------------------------------------------------------------

def metrics_from_t10(t10, balance: float = BALANCE) -> dict:
    pnl, n_trades, max_dd, n_long, n_short, t_dir, t_entry, t_exit, n_wins, total_r = t10
    ret_pct = pnl / balance
    dd_pct = (max_dd / balance) if balance else 0.0
    ann_pct = ret_pct * (365.0 / LEARNING_ANN_DAYS)
    calmar = (ann_pct / dd_pct) if dd_pct > 1e-12 else (float("inf") if ann_pct > 0 else 0.0)
    long_share = (n_long / n_trades) if n_trades > 0 else 0.0
    short_share = (n_short / n_trades) if n_trades > 0 else 0.0
    return {
        "pnl": pnl,
        "return_pct": ret_pct,
        "ann_return_pct": ann_pct,
        "max_dd_usd": max_dd,
        "max_dd_pct": dd_pct,
        "calmar": calmar,
        "n_trades": int(n_trades),
        "n_long": int(n_long),
        "n_short": int(n_short),
        "t_dir": int(t_dir),
        "n_wins": int(n_wins),
        "win_rate": (n_wins / n_trades) if n_trades > 0 else 0.0,
        "total_r": total_r,
        "long_share": long_share,
        "short_share": short_share,
    }


def direction_gate(m: dict, min_trades: int = MIN_TRADES, min_share: float = MIN_DIR_SHARE) -> bool:
    return (
        m["n_trades"] >= min_trades
        and m["long_share"] >= min_share
        and m["short_share"] >= min_share
    )


# ---------------------------------------------------------------------------
# Run-id folders + manifest (section 6)
# ---------------------------------------------------------------------------

def prepare_run(sweep: str, df: pd.DataFrame, data_sha: str, candidate_grid: dict,
                extra: dict | None = None) -> Path:
    if sweep not in SWEEP_TOKENS:
        raise ValueError(f"unknown sweep token: {sweep}")
    run_dir = paths.new_run_dir(sweep)
    manifest = {
        "run_id": run_dir.name,
        "created_at": _now(),
        "sweep": sweep,
        "code_hashes": _code_hashes(),
        "data_sha256": data_sha,
        "n_bars": int(len(df)),
        "split_bounds": {
            "development_start": DEVELOPMENT_START,
            "development_end_exclusive": DEVELOPMENT_END,
            "holdout_start": HOLDOUT_START,
            "holdout_end_exclusive": HOLDOUT_END,
            "forward_start": FORWARD_START,
            "folds": [f.__dict__ for f in splits.FOLDS],
            "warmup_bars": splits.WARMUP_BARS,
        },
        "costs": dict(DEFAULT_COSTS),
        "firm_rulebook_hashes": _rulebook_hashes(),
        "concurrency": {"max_pos": 1, "addon": "none"},
        "leverage": {"eval": 100, "funded": 50},
        "seed": 123,
        "mc": {"method": "circular_block_bootstrap", "block_mean_days": 10,
               "N": 1000, "window_cap_days": 180},
        "balance": BALANCE,
        "risk_cash": RISK_CASH,
        "candidate_grid": candidate_grid,
        "ranking_metric": "learning_calmar",
        "ranking_weights": {"n_payouts": 0.50, "net_profit": 0.30,
                            "avg_days_to_pass": 0.20},
        "firm_aggregation": "mean_of_three_firm_scores",
        "decision_log": [],
    }
    if extra:
        manifest.update(extra)
    with open(run_dir / "config.json", "w") as f:
        json.dump(manifest, f, indent=2, default=str)
    return run_dir


def _append_log(run_dir: Path, message: str) -> None:
    with open(run_dir / "run.log", "a") as f:
        f.write(f"[{_now()}] {message}\n")


# ---------------------------------------------------------------------------
# Stage A: stop-loss modes
# ---------------------------------------------------------------------------

def _sl_variants(mode: str):
    if mode == "sl_fixed":
        for v in SL_FIXED_GRID:
            yield {"mode": btcore.SL_FIXED, "value": v, "trail_mult": 0.0,
                   "partial_r": 0.0, "label": f"fixed_{v:g}"}
    elif mode == "sl_atr":
        for v in SL_ATR_GRID:
            yield {"mode": btcore.SL_ATR, "value": v, "trail_mult": 0.0,
                   "partial_r": 0.0, "label": f"atr_{v:g}"}
    elif mode == "sl_trail":
        for v in SL_TRAIL_GRID:
            yield {"mode": btcore.SL_TRAIL, "value": 2.0, "trail_mult": v,
                   "partial_r": 0.0, "label": f"trail_{v:g}"}
    elif mode == "sl_be":
        for v in SL_BE_GRID:
            yield {"mode": btcore.SL_PARTIAL_BE, "value": 2.0, "trail_mult": 0.0,
                   "partial_r": v, "label": f"partialbe_{v:g}"}
    elif mode == "sl_be_trail":
        for v in SL_BE_TRAIL_GRID:
            yield {"mode": btcore.SL_BE_TRAIL, "value": 2.0,
                   "trail_mult": BE_TRAIL_MULT, "partial_r": v,
                   "label": f"betrail_{v:g}"}
    else:
        raise ValueError(mode)


def run_stage_a(df: pd.DataFrame, data_sha: str, mode: str,
                strategy_names: list[str] | None = None,
                tp_r: float = 2.0) -> pd.DataFrame:
    names = strategy_names or list(strategies.REGISTRY)
    run_dir = prepare_run(mode, df, data_sha,
                          candidate_grid={"stage": "A", "mode": mode,
                                          "strategies": names, "tp_r": tp_r})
    op, hi, lo, cl = btcore.as_arrays(df)
    is_eod = btcore.is_eod_mask(df)
    swap_mult = btcore.swap_multiplier(df, is_eod)
    rows = []
    for name in names:
        sig, atr = build_signals(df, name, data_sha)
        for sl in _sl_variants(mode):
            t10 = btcore.simulate_single(
                op, hi, lo, cl, sig, atr, is_eod, swap_mult,
                sl["mode"], sl["value"], sl["trail_mult"], sl["partial_r"], tp_r,
                RISK_CASH,
                DEFAULT_COSTS["spread"], -DEFAULT_COSTS["swap"],
                DEFAULT_COSTS["slippage"],
                DEFAULT_COSTS["commission"] / 100.0,
            )
            m = metrics_from_t10(t10)
            rows.append({
                "stage": "A", "mode": mode, "strategy": name,
                "sl_label": sl["label"], "sl_mode": sl["mode"],
                "sl_value": sl["value"], "trail_mult": sl["trail_mult"],
                "partial_r": sl["partial_r"], "tp_r": tp_r,
                **m,
            })
    out = pd.DataFrame(rows)
    out.to_csv(run_dir / f"{mode}_results.csv", index=False)
    _append_log(run_dir, f"stage A mode={mode} rows={len(out)}")
    return out


# ---------------------------------------------------------------------------
# Stage B/C: shared RR grid
# ---------------------------------------------------------------------------

def run_rr_sweep(df: pd.DataFrame, data_sha: str, strategy: str,
                 sl_cfg: dict, strategy_names_keep: list[str] | None = None) -> pd.DataFrame:
    run_dir = prepare_run("rr", df, data_sha,
                          candidate_grid={"stage": "B/C", "strategy": strategy,
                                          "sl_cfg": sl_cfg, "rr_grid": RR_GRID})
    op, hi, lo, cl = btcore.as_arrays(df)
    is_eod = btcore.is_eod_mask(df)
    swap_mult = btcore.swap_multiplier(df, is_eod)
    sig, atr = build_signals(df, strategy, data_sha)
    rows = []
    for rr in RR_GRID:
        t10 = btcore.simulate_single(
            op, hi, lo, cl, sig, atr, is_eod, swap_mult,
            sl_cfg["mode"], sl_cfg["value"], sl_cfg["trail_mult"],
            sl_cfg["partial_r"], rr, RISK_CASH,
            DEFAULT_COSTS["spread"], -DEFAULT_COSTS["swap"],
            DEFAULT_COSTS["slippage"], DEFAULT_COSTS["commission"] / 100.0,
        )
        m = metrics_from_t10(t10)
        rows.append({"stage": "B/C", "strategy": strategy, "sl_label": sl_cfg["label"],
                     "sl_mode": sl_cfg["mode"], "sl_value": sl_cfg["value"],
                     "trail_mult": sl_cfg["trail_mult"],
                     "partial_r": sl_cfg["partial_r"], "tp_r": rr, **m})
    out = pd.DataFrame(rows)
    out.to_csv(run_dir / "rr_results.csv", index=False)
    _append_log(run_dir, f"stage B/C strategy={strategy} sl={sl_cfg['label']} rows={len(out)}")
    return out


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("usage: run_grid.py <sl_fixed|sl_atr|sl_trail|sl_be|sl_be_trail> [data.csv]")
        return 2
    mode = argv[1]
    data_path = Path(argv[2]) if len(argv) > 2 else paths.H1_CSV
    if not data_path.exists():
        print(f"data not found: {data_path} — run scripts/build_datasets.py")
        return 2
    df = btcore.load_data(data_path)
    data_sha = paths.sha256_file(data_path)
    learn = slice_learning(df)
    print(f"DEVELOPMENT slice: {len(learn)} bars "
          f"({DEVELOPMENT_START} -> {DEVELOPMENT_END} excl)")
    res = run_stage_a(learn, data_sha, mode)
    print(res.sort_values("calmar", ascending=False).head(10).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(_main(sys.argv))
