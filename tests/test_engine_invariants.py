"""Engine invariants: costs, TP=R*SL, BE, fixed-$ stop, direction export."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

import btcore


def _flat(n=40, px=100.0):
    dates = pd.date_range("2026-03-02", periods=n, freq="h", tz="UTC")
    o = np.full(n, px)
    return pd.DataFrame({"Date": dates, "Open": o, "High": o + 0.5, "Low": o - 0.5,
                         "Close": o, "Volume": np.ones(n)})


def _run(df, sig, atr, sl_mode, sl_value, trail=0.0, partial=0.0, tp_r=0.0,
         spread=0.35, slip=0.10):
    op, hi, lo, cl = btcore.as_arrays(df)
    is_eod = btcore.is_eod_mask(df)
    swap = btcore.swap_multiplier(df, is_eod)
    return btcore.simulate_full(
        op, hi, lo, cl, np.ascontiguousarray(sig, np.int8),
        np.ascontiguousarray(atr, np.float64), is_eod, swap,
        sl_mode, sl_value, trail, partial, tp_r, 50.0, spread, -0.05, slip, 0.0,
    )


def test_costs_reduce_pnl():
    df = _flat(40)
    rng = np.random.default_rng(3)
    df["Close"] = 100 + np.cumsum(rng.normal(0, 0.8, 40))
    df["Open"] = df["Close"].shift(1).fillna(100)
    df["High"] = df[["Open", "Close"]].max(axis=1) + 0.5
    df["Low"] = df[["Open", "Close"]].min(axis=1) - 0.5
    sig = np.ones(40, np.int8)
    atr = np.full(40, 1.0)
    free = _run(df, sig, atr, btcore.SL_FIXED, 40.0, tp_r=3.0, spread=0.0, slip=0.0)[0][0]
    paid = _run(df, sig, atr, btcore.SL_FIXED, 40.0, tp_r=3.0, spread=0.35, slip=0.10)[0][0]
    assert paid < free


def test_fixed_stop_loss_magnitude():
    """A clean stop-out loses approximately the configured risk."""
    df = _flat(20)
    sig = np.zeros(20, np.int8)
    sig[3] = 1
    atr = np.full(20, 1.0)
    df.loc[3, ["Open", "High", "Low", "Close"]] = [100, 100.5, 89, 90]
    df.loc[4, ["Open", "High", "Low", "Close"]] = [90, 90.5, 80, 81]
    t10 = _run(df, sig, atr, btcore.SL_FIXED, 10.0)[0]
    # loss ~ -risk = -50 USD (plus gap on the stop bar is possible here)
    assert -70 < t10[0] < -45


def test_tp_is_rrmult_times_risk():
    """Target = entry + RR * d (d includes costs); a clean TP hit ~ +RR R."""
    df = _flat(20)
    sig = np.zeros(20, np.int8)
    sig[3] = 1
    atr = np.full(20, 1.0)
    df.loc[3, ["Open", "High", "Low", "Close"]] = [100, 100.5, 99.5, 100]
    df.loc[4, ["Open", "High", "Low", "Close"]] = [100, 140, 99, 130]
    t10 = _run(df, sig, atr, btcore.SL_FIXED, 10.0, tp_r=2.0)[0]
    assert t10[9] == pytest.approx(2.0, abs=0.05)  # total_r at 2R


def test_be_moves_stop_to_entry():
    """partial_be: after trigger, a reversal exits near breakeven, not -1R."""
    df = _flat(20)
    sig = np.zeros(20, np.int8)
    sig[3] = 1
    atr = np.full(20, 1.0)
    df.loc[3, ["Open", "High", "Low", "Close"]] = [100, 100.5, 99.5, 100]
    df.loc[4, ["Open", "High", "Low", "Close"]] = [100, 115, 99.5, 114]  # >1R close
    df.loc[5, ["Open", "High", "Low", "Close"]] = [114, 114, 95, 96]      # dump to BE
    t10 = _run(df, sig, atr, btcore.SL_PARTIAL_BE, 10.0, partial=1.0)[0]
    assert t10[0] >= -5.0, "BE stop did not protect the trade"


def test_direction_export_index5():
    df = _flat(30)
    rng = np.random.default_rng(5)
    df["Close"] = 100 + np.cumsum(rng.normal(0, 0.6, 30))
    df["Open"] = df["Close"].shift(1).fillna(100)
    df["High"] = df[["Open", "Close"]].max(axis=1) + 0.3
    df["Low"] = df[["Open", "Close"]].min(axis=1) - 0.3
    atr = np.full(30, 1.0)
    long_sig = np.ones(30, np.int8)
    short_sig = -np.ones(30, np.int8)
    t_long = _run(df, long_sig, atr, btcore.SL_FIXED, 40.0, tp_r=3.0)[0]
    t_short = _run(df, short_sig, atr, btcore.SL_FIXED, 40.0, tp_r=3.0)[0]
    assert t_long[5] == 1
    assert t_short[5] == -1
