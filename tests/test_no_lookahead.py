"""No-lookahead execution tests (AGENTS.md sections 4, 10)."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

import btcore


def _arrays(df):
    return btcore.as_arrays(df)


def _run(df, sig, atr, sl_mode=btcore.SL_FIXED, sl_value=10.0, trail=0.0,
         partial=0.0, tp_r=0.0, risk=50.0, spread=0.35, slip=0.10):
    op, hi, lo, cl = _arrays(df)
    is_eod = btcore.is_eod_mask(df)
    swap = btcore.swap_multiplier(df, is_eod)
    return btcore.simulate_full(
        op, hi, lo, cl, np.ascontiguousarray(sig, np.int8),
        np.ascontiguousarray(atr, np.float64), is_eod, swap,
        sl_mode, sl_value, trail, partial, tp_r, risk,
        spread, -0.05, slip, 0.0,
    )


def _flat_df(n=30, px=100.0, date="2026-03-02"):
    dates = pd.date_range(date, periods=n, freq="h", tz="UTC")
    o = np.full(n, px)
    return pd.DataFrame({"Date": dates, "Open": o, "High": o + 1, "Low": o - 1,
                         "Close": o, "Volume": np.ones(n)})


def test_fill_is_at_open_not_prior_close():
    """Entry must fill at open[entry], not close[entry-1]."""
    df = _flat_df(20, px=100.0)
    # big gap up at bar 5, then flat; no stop/target so position flushes at end
    df.loc[5, "Open"] = 130.0
    df.loc[5:, ["High", "Low", "Close", "Open"]] = [131, 129, 130, 130]
    sig = np.zeros(20, np.int8)
    sig[5] = 1
    atr = np.full(20, 1.0)
    res = _run(df, sig, atr, sl_mode=btcore.SL_FIXED, sl_value=1000.0, tp_r=0.0)
    t10, tr_in = res[0], res[2]
    # expected entry at open[5]=130 (+half spread + slip), exit at final close
    spread, slip = 0.35, 0.10
    entry_eff = 130.0 + spread / 2 + slip
    exit_eff = 130.0 - spread / 2 - slip
    d = 1000.0 + spread + 2 * slip
    oz = 50.0 / d
    assert tr_in[0] == 5
    assert t10[0] == pytest.approx((exit_eff - entry_eff) * oz, rel=1e-9, abs=1e-9)


def test_stop_wins_when_stop_and_target_both_inside_bar():
    df = _flat_df(20, px=100.0)
    sig = np.zeros(20, np.int8)
    sig[3] = 1
    atr = np.full(20, 1.0)
    # entry bar 3 at open 100, stop 90 (fixed 10), target 110 (tp_r=2)
    # bar 3 has low 85 (stop) and high 125 (target) -> stop must win
    df.loc[3, ["Open", "High", "Low", "Close"]] = [100, 125, 85, 100]
    t10 = _run(df, sig, atr, sl_mode=btcore.SL_FIXED, sl_value=10.0, tp_r=2.0)[0]
    assert t10[0] < 0, "stop-first violated: target would show a profit"


def test_gap_through_stop_fills_at_open():
    df = _flat_df(20, px=100.0)
    sig = np.zeros(20, np.int8)
    sig[3] = 1
    atr = np.full(20, 1.0)
    df.loc[3, ["Open", "High", "Low", "Close"]] = [100, 101, 99, 100]
    # next bar gaps far below the stop (stop=90)
    df.loc[4, ["Open", "High", "Low", "Close"]] = [80, 81, 79, 80]
    t10 = _run(df, sig, atr, sl_mode=btcore.SL_FIXED, sl_value=10.0)[0]
    d = 10.0 + 0.35 + 0.2
    oz = 50.0 / d
    # gap exit at 80, worse than the stop at 90 by ~10/oz
    assert t10[0] < -1.5 * 50.0, "gap-through-stop must fill at open (adverse)"


def test_truncation_invariance_engine():
    """Appending future bars must not change past equity."""
    df = _flat_df(40, px=100.0)
    rng = np.random.default_rng(1)
    df["Close"] = 100 + rng.normal(0, 1, 40).cumsum()
    df["Open"] = df["Close"].shift(1).fillna(100)
    df["High"] = df[["Open", "Close"]].max(axis=1) + 0.5
    df["Low"] = df[["Open", "Close"]].min(axis=1) - 0.5
    sig = np.zeros(40, np.int8)
    sig[10] = 1
    atr = np.full(40, 1.0)
    eq_full = _run(df, sig, atr)[1]
    eq_trunc = _run(df.iloc[:25].reset_index(drop=True), sig[:25], atr[:25])[1]
    np.testing.assert_allclose(eq_full[:25], eq_trunc, rtol=0, atol=0)


def test_is_eod_mask_is_schedule_only():
    df = _flat_df(48, px=100.0)
    mask = btcore.is_eod_mask(df)
    # hourly bars from midnight: last bar of each day is UTC 23:00
    assert mask[23] == 1 and mask[22] == 0
    assert mask[-1] == 1
