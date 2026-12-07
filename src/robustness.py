"""Robustness checks for a candidate configuration (AGENTS.md 11.8).

All checks are performed on the LEARNING slice. They are diagnostics, not a
second selection slice: the ranking metric was fixed before the campaign ran.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

import btcore
from contract_engine import DEFAULT_COSTS


def simulate(df: pd.DataFrame, sig: np.ndarray, atr: np.ndarray, cfg: dict,
             costs: dict | None = None):
    costs = costs or DEFAULT_COSTS
    op, hi, lo, cl = btcore.as_arrays(df)
    is_eod = btcore.is_eod_mask(df)
    swap_mult = btcore.swap_multiplier(df, is_eod)
    return btcore.simulate_full(
        op, hi, lo, cl, sig, atr, is_eod, swap_mult,
        int(cfg["sl_mode"]), float(cfg["sl_value"]), float(cfg["trail_mult"]),
        float(cfg["partial_r"]), float(cfg["tp_r"]),
        float(cfg.get("risk_cash", 50.0)),
        costs["spread"], -costs["swap"], costs["slippage"],
        costs["commission"] / 100.0,
    )


def split_halves(df: pd.DataFrame, sig: np.ndarray, atr: np.ndarray, cfg: dict,
                 costs: dict | None = None) -> dict:
    n = len(df)
    mid = n // 2
    if mid < 50:
        return {"h1_pnl": 0.0, "h2_pnl": 0.0, "both_positive": False}
    a = simulate(df.iloc[:mid].reset_index(drop=True), sig[:mid], atr[:mid], cfg, costs)[0]
    b = simulate(df.iloc[mid:].reset_index(drop=True), sig[mid:], atr[mid:], cfg, costs)[0]
    return {"h1_pnl": float(a[0]), "h2_pnl": float(b[0]),
            "both_positive": bool(a[0] > 0 and b[0] > 0)}


def cost_stress(df: pd.DataFrame, sig: np.ndarray, atr: np.ndarray, cfg: dict,
                mults=(1.5, 2.0)) -> dict:
    out = {}
    for m in mults:
        costs = dict(DEFAULT_COSTS)
        costs["spread"] = DEFAULT_COSTS["spread"] * m
        costs["slippage"] = DEFAULT_COSTS["slippage"] * m
        t10 = simulate(df, sig, atr, cfg, costs)[0]
        out[f"cost_x{m:g}_pnl"] = float(t10[0])
    return out


def bootstrap_trade_ci(tr_pnl: np.ndarray, n: int = 1000, seed: int = 123,
                       alpha: float = 0.05) -> dict:
    p = np.asarray(tr_pnl, dtype=np.float64)
    if len(p) == 0:
        return {"mean": 0.0, "lo": 0.0, "hi": 0.0, "n": 0}
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(p), size=(n, len(p)))
    means = p[idx].mean(axis=1)
    return {
        "mean": float(p.mean()),
        "lo": float(np.quantile(means, alpha / 2)),
        "hi": float(np.quantile(means, 1 - alpha / 2)),
        "n": int(len(p)),
    }


def robustness_report(df: pd.DataFrame, sig: np.ndarray, atr: np.ndarray,
                      cfg: dict) -> dict:
    res = simulate(df, sig, atr, cfg)
    halves = split_halves(df, sig, atr, cfg)
    stress = cost_stress(df, sig, atr, cfg)
    ci = bootstrap_trade_ci(res[5])
    return {
        "pnl": float(res[0][0]),
        "n_trades": int(res[0][1]),
        **halves,
        **stress,
        "trade_pnl_ci_lo": ci["lo"],
        "trade_pnl_ci_hi": ci["hi"],
        "trade_pnl_mean": ci["mean"],
    }
