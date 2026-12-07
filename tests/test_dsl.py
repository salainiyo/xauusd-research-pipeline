"""Causal DSL tests (AGENTS.md section 4).

The central property: truncating the data must not change signals before the
cut — no primitive may read the future.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from conftest import make_ohlc
from strategy_dsl import DSLValidationError, build, evaluate, validate_tree


def _df(n=800):
    df = make_ohlc(n=n, start="2026-02-01", freq="h", seed=11)
    df.index = pd.DatetimeIndex(df["Date"])
    return df


COMPOSITE_LONG = {
    "op": "and",
    "args": [
        {"op": "gt", "a": {"src": "close"},
         "b": {"op": "ind", "name": "donchian_high", "n": 20}},
        {"op": "gt", "a": {"op": "ind", "name": "macd", "n": 12},
         "b": {"op": "ind", "name": "macd_signal", "n": 9}},
        {"op": "or", "args": [
            {"op": "volume_confirm", "n": 20, "mult": 1.1},
            {"op": "candle", "pattern": "engulfing", "dir": 1},
        ]},
        {"op": "gt", "a": {"src": "close"},
         "b": {"op": "ind", "name": "bb_mid", "n": 20}},
    ],
}
COMPOSITE_SHORT = {
    "op": "and",
    "args": [
        {"op": "lt", "a": {"src": "close"},
         "b": {"op": "ind", "name": "donchian_low", "n": 20}},
        {"op": "lt", "a": {"op": "ind", "name": "rsi", "n": 14}, "b": {"const": 60}},
        {"op": "trend", "dir": -1, "n": 100},
    ],
}


def test_composite_truncation_is_causal():
    df = _df()
    sig, atr = build(df, COMPOSITE_LONG, COMPOSITE_SHORT)
    cut = 377
    sig2, atr2 = build(df.iloc[:cut].copy(), COMPOSITE_LONG, COMPOSITE_SHORT)
    assert np.array_equal(sig[:cut], sig2)
    assert np.array_equal(np.nan_to_num(atr[:cut]), np.nan_to_num(atr2))


@pytest.mark.parametrize("op", ["donchian_high", "donchian_low", "bb_upper",
                                "bb_lower", "bb_mid", "macd", "macd_signal",
                                "roc", "vol_ratio", "rsi", "atr", "sma", "ema"])
def test_indicators_truncation(op):
    df = _df(400)
    node = {"op": "ind", "name": op, "n": 14}
    full = evaluate(df, node).to_numpy(dtype=float)
    part = evaluate(df.iloc[:250].copy(), node).to_numpy(dtype=float)
    assert np.allclose(full[:250], part, equal_nan=True)


@pytest.mark.parametrize("node", [
    {"op": "ind", "name": "psar"},
    {"op": "ind", "name": "psar", "af_step": 0.03, "af_max": 0.3},
    {"op": "ind", "name": "stoch_k", "n": 14, "k": 3},
    {"op": "ind", "name": "stoch_d", "n": 14, "k": 3, "d": 3},
    {"op": "ind", "name": "willr", "n": 14},
    {"op": "ind", "name": "adx", "n": 14},
    {"op": "ind", "name": "vwap", "reset_hour": 0},
    {"op": "ind", "name": "vwap", "reset_hour": 22},
    {"op": "ind", "name": "supertrend", "n": 10, "mult": 3.0},
])
def test_new_indicators_truncation(node):
    df = _df(400)
    full = evaluate(df, node).to_numpy(dtype=float)
    part = evaluate(df.iloc[:250].copy(), node).to_numpy(dtype=float)
    assert np.allclose(full[:250], part, equal_nan=True)


def test_psar_and_supertrend_sanity():
    df = _df(400)
    sar = evaluate(df, {"op": "ind", "name": "psar"}).to_numpy(float)
    st = evaluate(df, {"op": "ind", "name": "supertrend"}).to_numpy(float)
    cl = df["Close"].to_numpy(float)
    valid_sar = ~np.isnan(sar)
    valid_st = ~np.isnan(st)
    assert valid_sar.sum() > 300 and valid_st.sum() > 300
    # SAR stays inside the bar envelope most of the time (clamped by prior lows/highs)
    inside = (sar[valid_sar] >= df["Low"].to_numpy(float)[valid_sar] * 0.9) & \
             (sar[valid_sar] <= df["High"].to_numpy(float)[valid_sar] * 1.1)
    assert inside.mean() > 0.8
    # supertrend alternates sides: uptrend bars have close above the line
    up_share = (cl[valid_st] > st[valid_st]).mean()
    assert 0.1 < up_share < 0.9


def test_vwap_session_anchor():
    dates = pd.to_datetime(
        ["2026-02-02 21:00", "2026-02-02 22:00",   # 22:00 = new session start
         "2026-02-02 23:00", "2026-02-03 00:00"],  # same session as 22:00
        utc=True,
    )
    df = pd.DataFrame({
        "Date": dates,
        "Open": [10, 10, 10, 10], "High": [12, 12, 12, 12],
        "Low": [8, 8, 8, 8], "Close": [10, 12, 10, 12],
        "Volume": [1, 1, 1, 1],
    })
    df.index = pd.DatetimeIndex(df["Date"])
    out = evaluate(df, {"op": "ind", "name": "vwap", "reset_hour": 22})
    v = out.to_numpy(float)
    tp = lambda c: (12 + 8 + c) / 3
    assert v[0] == pytest.approx(tp(10))                       # old session tail
    assert v[1] == pytest.approx(tp(12))                       # session reset
    assert v[2] == pytest.approx((tp(12) + tp(10)) / 2)        # expanding in session
    assert v[3] == pytest.approx((tp(12) + tp(10) + tp(12)) / 3)


def test_validate_new_indicators_reject_bad_params():
    for bad in [
        {"op": "ind", "name": "psar", "af_step": 0.0},
        {"op": "ind", "name": "psar", "af_step": 0.3, "af_max": 0.2},
        {"op": "ind", "name": "adx", "n": 1},
        {"op": "ind", "name": "supertrend", "mult": 0.0},
        {"op": "ind", "name": "vwap", "reset_hour": 24},
        {"op": "ind", "name": "nope"},
    ]:
        with pytest.raises(DSLValidationError):
            validate_tree(bad)


@pytest.mark.parametrize("node", [
    {"op": "candle", "pattern": "inside"},
    {"op": "candle", "pattern": "pin", "dir": 1},
    {"op": "fvg", "dir": 1},
    {"op": "session", "start": 7, "end": 16},
    {"op": "near_round", "step": 10.0, "tol": 2.0},
    {"op": "prev_day_high"},
    {"op": "prev_day_low"},
    {"op": "trend", "dir": 1, "n": 50},
])
def test_events_truncation(node):
    df = _df(300)
    full = evaluate(df, node).to_numpy(dtype=float)
    part = evaluate(df.iloc[:200].copy(), node).to_numpy(dtype=float)
    assert np.array_equal(np.nan_to_num(full[:200]), np.nan_to_num(part))


def test_prev_day_high_uses_previous_day():
    dates = pd.to_datetime(
        ["2026-02-02 10:00", "2026-02-02 11:00",
         "2026-02-03 10:00", "2026-02-03 11:00"], utc=True
    )
    df = pd.DataFrame({
        "Date": dates, "Open": [1, 1, 1, 1], "High": [10, 11, 20, 21],
        "Low": [0, 0, 0, 0], "Close": [1, 1, 1, 1], "Volume": [1, 1, 1, 1],
    })
    df.index = pd.DatetimeIndex(df["Date"])
    out = evaluate(df, {"op": "prev_day_high"}).to_numpy()
    assert np.isnan(out[0]) and np.isnan(out[1])
    assert out[2] == 11 and out[3] == 11


def test_validate_rejects_unknown_op_and_bad_indicator():
    with pytest.raises(DSLValidationError):
        validate_tree({"op": "teleport"})
    with pytest.raises(DSLValidationError):
        validate_tree({"op": "ind", "name": "crystal_ball", "n": 5})
    with pytest.raises(DSLValidationError):
        validate_tree({"op": "gt", "a": {"src": "close"}})


def test_both_sides_neutralised():
    df = _df(300)
    tree = {"op": "gt", "a": {"src": "close"}, "b": {"const": 0}}
    sig, _ = build(df, tree, tree)
    assert np.all(sig == 0)


def test_lag_and_arithmetic_are_causal():
    df = _df(300)
    node = {"op": "gt",
            "a": {"src": "close"},
            "b": {"op": "mul", "a": {"op": "lag", "n": 1, "a": {"src": "high"}},
                  "b": {"const": 0.999}}}
    full = evaluate(df, node).to_numpy(dtype=float)
    part = evaluate(df.iloc[:200].copy(), node).to_numpy(dtype=float)
    assert np.array_equal(np.nan_to_num(full[:200]), np.nan_to_num(part))


def test_inside_bar_breakout_template_validates():
    long_tree = {"op": "and", "args": [
        {"op": "lag", "n": 1, "a": {"op": "candle", "pattern": "inside"}},
        {"op": "gt", "a": {"src": "close"},
         "b": {"op": "lag", "n": 1, "a": {"src": "high"}}},
    ]}
    validate_tree(long_tree)
    build(_df(200), long_tree, {"op": "lt", "a": {"src": "close"}, "b": {"const": 0}})


def test_indicator_with_src_not_collapsed_in_arithmetic():
    """A source-carrying indicator inside arithmetic must evaluate the
    indicator, not the raw source series (regression: _val used to return
    _src for any node containing 'src')."""
    df = _df(300)
    sma5 = {"op": "ind", "name": "sma", "n": 5, "src": "volume"}
    sma10 = {"op": "ind", "name": "sma", "n": 10, "src": "volume"}
    osc = {"op": "div", "a": {"op": "sub", "a": sma5, "b": sma10}, "b": sma10}
    out = evaluate(df, osc).to_numpy(dtype=float)
    raw = (df["Volume"] - df["Volume"]) / df["Volume"]
    # must not be identically zero (the collapsed raw-source result)
    assert np.count_nonzero(np.nan_to_num(out)) > 0
    assert not np.allclose(np.nan_to_num(out), np.nan_to_num(raw.to_numpy()))


def test_indicator_with_src_truncation_causal():
    df = _df(300)
    node = {"op": "lt",
            "a": {"op": "ind", "name": "sma", "n": 5, "src": "volume"},
            "b": {"op": "ind", "name": "sma", "n": 10, "src": "volume"}}
    full = evaluate(df, node).to_numpy(dtype=float)
    part = evaluate(df.iloc[:200].copy(), node).to_numpy(dtype=float)
    assert np.array_equal(np.nan_to_num(full[:200]), np.nan_to_num(part))
