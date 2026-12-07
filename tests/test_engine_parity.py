"""Engine parity: the research kernel (btcore) and the firm-rulebook account
kernel (contract_engine) must agree on trades when margin/phase logic is inert.

This is the local analogue of AGENTS.md section 16 L1.
"""

from __future__ import annotations

import numpy as np

import btcore
import strategies
from contract_engine import DEFAULT_COSTS, run_account, simulate_account


def _signals(df):
    return strategies.strategy_02_donchian_breakout(df)


def _research(df, sig, atr, sl_cfg):
    op, hi, lo, cl = btcore.as_arrays(df)
    is_eod = btcore.is_eod_mask(df)
    swap = btcore.swap_multiplier(df, is_eod)
    return btcore.simulate_full(
        op, hi, lo, cl, sig, atr, is_eod, swap,
        sl_cfg["mode"], sl_cfg["value"], sl_cfg["trail_mult"],
        sl_cfg["partial_r"], sl_cfg["tp_r"], 50.0,
        DEFAULT_COSTS["spread"], -DEFAULT_COSTS["swap"],
        DEFAULT_COSTS["slippage"], 0.0,
    )


def test_trade_count_and_direction_match(ohlc_df, rulebooks):
    sig, atr = _signals(ohlc_df)
    sl_cfg = {"mode": 1, "value": 2.0, "trail_mult": 0.0, "partial_r": 0.0, "tp_r": 2.0}
    t10 = _research(ohlc_df, sig, atr, sl_cfg)[0]

    rb = dict(rulebooks["goatfunded.yaml"])
    rb["leverage_eval"] = 1_000_000   # margin never binds
    rb["leverage_funded"] = 1_000_000
    rb["min_trading_days"] = 0
    rb["p1_target_pct"] = 100.0       # never passes -> single P1 phase
    rb["daily_dd_pct"] = 100.0        # DD rules inert: isolate trade generation
    rb["max_dd_pct"] = 100.0
    out = run_account(ohlc_df, sig, atr, rb, DEFAULT_COSTS, sl_cfg, risk_cash=50.0)

    assert out["n_trades"] == t10[1]
    assert out["n_long"] == t10[3]
    assert out["n_short"] == t10[4]
    assert out["n_skipped_margin"] == 0
