"""Causal strategy library (AGENTS.md sections 4, 8).

Conventions:
- Every strategy returns (sig, atr) as numpy arrays where sig[t] and atr[t]
  are PRE-SHIFTED: they are decisions computed from data <= t-1. The kernel
  fills at open[t]. This is rule 1 of section 4.
- Indicators use rolling / expanding look-back only. Whole-history
  aggregates are forbidden.
- Pattern confirmation may look forward (fractal / FVG / month-end templates)
  but the result is delayed BEFORE it reaches the signal.
- Filters live here so the SHA-256 cache key invalidates, and filter variants
  are explicit functions with distinct names (section 8).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from btcore import atr_wilder, shift_signal, shift_value

ATR_PERIOD = 14


# ---------------------------------------------------------------------------
# Shared indicator helpers (all causal)
# ---------------------------------------------------------------------------

def _sma(s: pd.Series, n: int) -> pd.Series:
    return s.rolling(n, min_periods=n).mean()


def _ema(s: pd.Series, n: int) -> pd.Series:
    return s.ewm(span=n, min_periods=n, adjust=False).mean()


def _rsi(close: pd.Series, n: int) -> pd.Series:
    diff = close.diff()
    up = diff.clip(lower=0.0)
    dn = (-diff).clip(lower=0.0)
    rs = up.ewm(alpha=1.0 / n, min_periods=n, adjust=False).mean() / (
        dn.ewm(alpha=1.0 / n, min_periods=n, adjust=False).mean()
    )
    return 100.0 - 100.0 / (1.0 + rs)


def _supertrend_pd(df: pd.DataFrame, period: int = 10, mult: float = 3.0) -> pd.Series:
    """Causal supertrend direction: +1 up, -1 down. Loop uses only past bars."""
    hl2 = (df["High"] + df["Low"]) / 2.0
    atr = atr_wilder(df["High"], df["Low"], df["Close"], period)
    ub = hl2 + mult * atr
    lb = hl2 - mult * atr
    cl = df["Close"].to_numpy(dtype=np.float64)
    ub_n = ub.to_numpy(dtype=np.float64)
    lb_n = lb.to_numpy(dtype=np.float64)
    n = len(cl)
    dir_out = np.zeros(n, dtype=np.float64)
    fub = np.nan
    flb = np.nan
    direction = 1.0
    prev_close = np.nan
    for t in range(n):
        if np.isnan(ub_n[t]) or np.isnan(lb_n[t]):
            dir_out[t] = 0.0
            prev_close = cl[t]
            continue
        band_ok = not np.isnan(prev_close)
        fub = (
            ub_n[t]
            if (np.isnan(fub) or ub_n[t] < fub or (band_ok and prev_close > fub))
            else fub
        )
        flb = (
            lb_n[t]
            if (np.isnan(flb) or lb_n[t] > flb or (band_ok and prev_close < flb))
            else flb
        )
        prev_close = cl[t]
        if direction == 1.0 and cl[t] < flb:
            direction = -1.0
        elif direction == -1.0 and cl[t] > fub:
            direction = 1.0
        dir_out[t] = direction
    return pd.Series(dir_out, index=df.index)


def _shared_atr(df: pd.DataFrame) -> np.ndarray:
    return shift_value(atr_wilder(df["High"], df["Low"], df["Close"], ATR_PERIOD))


def _finish(raw: pd.Series) -> np.ndarray:
    return shift_signal(raw)


# ---------------------------------------------------------------------------
# Filter machinery (section 8) — causal, shifted before reaching signals
# ---------------------------------------------------------------------------

def filter_trend_raw(df: pd.DataFrame) -> pd.Series:
    """+1 when close above EMA200, -1 below. Computed on data <= t."""
    ema = _ema(df["Close"], 200)
    return pd.Series(np.where(df["Close"] > ema, 1.0, -1.0), index=df.index)


def filter_fvg_raw(df: pd.DataFrame, lookback: int = 5) -> pd.Series:
    """Fair-value-gap direction, fractal-template causal.

    A bullish FVG at bar j is low[j] > high[j-2] (gap confirmed at j using
    bars <= j). The direction is the sign of the most recent unexpired FVG
    within `lookback` bars; confirmed at j, consumed at j+1 or later via the
    pre-shift in _finish(). No whole-series aggregates.
    """
    lo = df["Low"].to_numpy(dtype=np.float64)
    hi = df["High"].to_numpy(dtype=np.float64)
    n = len(lo)
    out = np.zeros(n, dtype=np.float64)
    last = 0.0
    last_age = 10**9
    for t in range(n):
        if t >= 2:
            if lo[t] > hi[t - 2]:
                last, last_age = 1.0, 0
            elif hi[t] < lo[t - 2]:
                last, last_age = -1.0, 0
            else:
                last_age += 1
        out[t] = last if last_age < lookback else 0.0
    return pd.Series(out, index=df.index)


def _apply_trend(df: pd.DataFrame, raw: pd.Series) -> pd.Series:
    tdir = filter_trend_raw(df).shift(1).fillna(0.0)
    return raw.where((raw > 0) & (tdir > 0) | (raw < 0) & (tdir < 0), 0.0)


def _apply_fvg(df: pd.DataFrame, raw: pd.Series) -> pd.Series:
    fdir = filter_fvg_raw(df).shift(1).fillna(0.0)
    return raw.where((raw > 0) & (fdir > 0) | (raw < 0) & (fdir < 0), 0.0)


# ---------------------------------------------------------------------------
# Base strategies (raw signals: computed on data <= t, pre-shifted in _finish)
# ---------------------------------------------------------------------------

def strategy_01_sma_cross(df: pd.DataFrame):
    fast, slow = _sma(df["Close"], 10), _sma(df["Close"], 30)
    raw = pd.Series(np.where(fast > slow, 1.0, np.where(fast < slow, -1.0, 0.0)), index=df.index)
    return _finish(raw), _shared_atr(df)


def strategy_02_donchian_breakout(df: pd.DataFrame, n: int = 20):
    hi_res = df["High"].rolling(n, min_periods=n).max().shift(1)
    lo_res = df["Low"].rolling(n, min_periods=n).min().shift(1)
    raw = pd.Series(0.0, index=df.index)
    raw[df["Close"] > hi_res] = 1.0
    raw[df["Close"] < lo_res] = -1.0
    return _finish(raw), _shared_atr(df)


def strategy_03_rsi2_meanrev(df: pd.DataFrame):
    r2 = _rsi(df["Close"], 2)
    raw = pd.Series(0.0, index=df.index)
    raw[r2 < 10] = 1.0
    raw[r2 > 90] = -1.0
    return _finish(raw), _shared_atr(df)


def strategy_04_fractal_breakout(df: pd.DataFrame, w: int = 5):
    """Fractal template (contract-approved pattern): the w-bar extreme is
    confirmed with a 2-bar lag — rolling window ending t-2 — so the signal
    at t uses data <= t-1 only."""
    hi_res = df["High"].rolling(w, min_periods=w).max().shift(2)
    lo_res = df["Low"].rolling(w, min_periods=w).min().shift(2)
    raw = pd.Series(0.0, index=df.index)
    raw[df["Close"] > hi_res] = 1.0
    raw[df["Close"] < lo_res] = -1.0
    return _finish(raw), _shared_atr(df)


def strategy_05_month_end(df: pd.DataFrame, last_days: int = 3):
    """Month-end template (contract-approved pattern): entry decided on the
    pre-shifted calendar position of the previous bar; no future dates."""
    dom = df["Date"].dt.day
    dim = df["Date"].dt.days_in_month
    raw = pd.Series(0.0, index=df.index)
    raw[(dim - dom) < last_days] = 1.0
    return _finish(raw), _shared_atr(df)


def strategy_06_ema_pullback(df: pd.DataFrame, n: int = 20):
    ema = _ema(df["Close"], n)
    ema_prev = ema.shift(1)
    rising = ema > ema_prev
    falling = ema < ema_prev
    touch = df["Low"] <= ema
    touch_up = df["High"] >= ema
    raw = pd.Series(0.0, index=df.index)
    raw[(df["Close"] > ema) & rising & touch] = 1.0
    raw[(df["Close"] < ema) & falling & touch_up] = -1.0
    return _finish(raw), _shared_atr(df)


def strategy_07_macd_cross(df: pd.DataFrame):
    macd = _ema(df["Close"], 12) - _ema(df["Close"], 26)
    signal = macd.ewm(span=9, min_periods=9, adjust=False).mean()
    raw = pd.Series(0.0, index=df.index)
    raw[macd > signal] = 1.0
    raw[macd < signal] = -1.0
    return _finish(raw), _shared_atr(df)


def strategy_08_bollinger_reversion(df: pd.DataFrame, n: int = 20, k: float = 2.0):
    mid = _sma(df["Close"], n)
    sd = df["Close"].rolling(n, min_periods=n).std()
    upper, lower = mid + k * sd, mid - k * sd
    raw = pd.Series(0.0, index=df.index)
    raw[df["Close"] < lower] = 1.0
    raw[df["Close"] > upper] = -1.0
    return _finish(raw), _shared_atr(df)


def strategy_09_supertrend_flip(df: pd.DataFrame):
    raw = _supertrend_pd(df)
    return _finish(raw), _shared_atr(df)


def strategy_10_roc_momentum(df: pd.DataFrame, n: int = 20):
    roc = df["Close"].pct_change(n)
    raw = pd.Series(np.where(roc > 0, 1.0, np.where(roc < 0, -1.0, 0.0)), index=df.index)
    return _finish(raw), _shared_atr(df)


# ---------------------------------------------------------------------------
# Filter variants — explicit functions with distinct names (section 8)
# ---------------------------------------------------------------------------

def strategy_02b_donchian_trend(df: pd.DataFrame):
    hi_res = df["High"].rolling(20, min_periods=20).max().shift(1)
    lo_res = df["Low"].rolling(20, min_periods=20).min().shift(1)
    raw = pd.Series(0.0, index=df.index)
    raw[df["Close"] > hi_res] = 1.0
    raw[df["Close"] < lo_res] = -1.0
    return _finish(_apply_trend(df, raw)), _shared_atr(df)


def strategy_02c_donchian_fvg(df: pd.DataFrame):
    hi_res = df["High"].rolling(20, min_periods=20).max().shift(1)
    lo_res = df["Low"].rolling(20, min_periods=20).min().shift(1)
    raw = pd.Series(0.0, index=df.index)
    raw[df["Close"] > hi_res] = 1.0
    raw[df["Close"] < lo_res] = -1.0
    return _finish(_apply_fvg(df, raw)), _shared_atr(df)


def strategy_02d_donchian_trend_fvg(df: pd.DataFrame):
    hi_res = df["High"].rolling(20, min_periods=20).max().shift(1)
    lo_res = df["Low"].rolling(20, min_periods=20).min().shift(1)
    raw = pd.Series(0.0, index=df.index)
    raw[df["Close"] > hi_res] = 1.0
    raw[df["Close"] < lo_res] = -1.0
    return _finish(_apply_trend(df, _apply_fvg(df, raw))), _shared_atr(df)


def strategy_03b_rsi2_trend(df: pd.DataFrame):
    r2 = _rsi(df["Close"], 2)
    raw = pd.Series(0.0, index=df.index)
    raw[r2 < 10] = 1.0
    raw[r2 > 90] = -1.0
    return _finish(_apply_trend(df, raw)), _shared_atr(df)


def strategy_03c_rsi2_fvg(df: pd.DataFrame):
    r2 = _rsi(df["Close"], 2)
    raw = pd.Series(0.0, index=df.index)
    raw[r2 < 10] = 1.0
    raw[r2 > 90] = -1.0
    return _finish(_apply_fvg(df, raw)), _shared_atr(df)


def strategy_03d_rsi2_trend_fvg(df: pd.DataFrame):
    r2 = _rsi(df["Close"], 2)
    raw = pd.Series(0.0, index=df.index)
    raw[r2 < 10] = 1.0
    raw[r2 > 90] = -1.0
    return _finish(_apply_trend(df, _apply_fvg(df, raw))), _shared_atr(df)


def strategy_09b_supertrend_trend(df: pd.DataFrame):
    return _finish(_apply_trend(df, _supertrend_pd(df))), _shared_atr(df)


def strategy_09c_supertrend_fvg(df: pd.DataFrame):
    return _finish(_apply_fvg(df, _supertrend_pd(df))), _shared_atr(df)


def strategy_09d_supertrend_trend_fvg(df: pd.DataFrame):
    return _finish(_apply_trend(df, _apply_fvg(df, _supertrend_pd(df)))), _shared_atr(df)


# ---------------------------------------------------------------------------
# Registry — the sweepable configuration space
# ---------------------------------------------------------------------------

REGISTRY = {
    name: fn
    for name, fn in sorted(globals().items())
    if name.startswith("strategy_") and callable(fn)
}

# Generated (DSL-compiled) strategies live in a separate, hash-covered module.
try:  # pragma: no cover - trivial import guard
    from generated_strategies import GENERATED_REGISTRY as _GENERATED

    REGISTRY.update(_GENERATED)
except ImportError:
    pass
