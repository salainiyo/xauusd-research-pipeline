"""Causal strategy DSL (AGENTS.md sections 4 and 8).

A strategy is expressed as a JSON rule-tree over a fixed primitive menu. Every
primitive is computed from rolling/expanding look-back only, and the final
signal is pre-shifted one bar (``build`` calls ``btcore.shift_signal``), so a
decision at bar ``t`` uses only data from ``t-1`` and earlier.

This module intentionally imports only ``btcore`` — never ``strategies`` — to
avoid the cycle ``strategies -> generated_strategies -> strategy_dsl``.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

import btcore

ATR_PERIOD = 14
MAX_DEPTH = 12

SRC_MAP = {
    "open": "Open",
    "high": "High",
    "low": "Low",
    "close": "Close",
    "volume": "Volume",
}


class DSLValidationError(ValueError):
    pass


# ---------------------------------------------------------------------------
# Local causal indicator helpers (duplicated here only to avoid the import
# cycle; identical formulas to strategies.py).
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


def _fvg_raw(df: pd.DataFrame, lookback: int = 5) -> pd.Series:
    """Causal fair-value-gap direction (fractal template)."""
    lo = df["Low"].to_numpy(dtype=np.float64)
    hi = df["High"].to_numpy(dtype=np.float64)
    n = len(lo)
    out = np.zeros(n, dtype=np.float64)
    last, last_age = 0.0, 10**9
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


def _psar(df: pd.DataFrame, af_step: float = 0.02, af_max: float = 0.2) -> pd.Series:
    """Wilder's Parabolic SAR (causal state recursion, standard algorithm)."""
    hi = df["High"].to_numpy(dtype=np.float64)
    lo = df["Low"].to_numpy(dtype=np.float64)
    cl = df["Close"].to_numpy(dtype=np.float64)
    n = len(cl)
    out = np.full(n, np.nan)
    if n < 2:
        return pd.Series(out, index=df.index)
    up = cl[1] >= cl[0]
    ep = hi[0] if up else lo[0]
    sar = lo[0] if up else hi[0]
    af = af_step
    out[0] = sar
    for t in range(1, n):
        s = sar + af * (ep - sar)
        if up:
            s = min(s, lo[t - 1])
            if t >= 2:
                s = min(s, lo[t - 2])
            if lo[t] < s:                      # reversal down
                up, s, ep, af = False, ep, lo[t], af_step
            elif hi[t] > ep:
                ep, af = hi[t], min(af + af_step, af_max)
        else:
            s = max(s, hi[t - 1])
            if t >= 2:
                s = max(s, hi[t - 2])
            if hi[t] > s:                      # reversal up
                up, s, ep, af = True, ep, hi[t], af_step
            elif lo[t] < ep:
                ep, af = lo[t], min(af + af_step, af_max)
        sar = s
        out[t] = sar
    return pd.Series(out, index=df.index)


def _stoch_k(df: pd.DataFrame, n: int, k_smooth: int, src: str = "close") -> pd.Series:
    """Slow Stochastic %K (raw fast-%K smoothed by ``k_smooth``)."""
    hh = df["High"].rolling(n, min_periods=n).max()
    ll = df["Low"].rolling(n, min_periods=n).min()
    raw = 100.0 * (_src(df, src) - ll) / (hh - ll).replace(0.0, np.nan)
    if k_smooth <= 1:
        return raw
    return raw.rolling(k_smooth, min_periods=k_smooth).mean()


def _willr(df: pd.DataFrame, n: int, src: str = "close") -> pd.Series:
    """Williams %R in [-100, 0]."""
    hh = df["High"].rolling(n, min_periods=n).max()
    ll = df["Low"].rolling(n, min_periods=n).min()
    return -100.0 * (hh - _src(df, src)) / (hh - ll).replace(0.0, np.nan)


def _adx(df: pd.DataFrame, n: int) -> pd.Series:
    """Wilder ADX(n)."""
    up = df["High"].diff()
    dn = -df["Low"].diff()
    plus_dm = pd.Series(np.where((up > dn) & (up > 0), up, 0.0), index=df.index)
    minus_dm = pd.Series(np.where((dn > up) & (dn > 0), dn, 0.0), index=df.index)
    tr = pd.concat([
        df["High"] - df["Low"],
        (df["High"] - df["Close"].shift(1)).abs(),
        (df["Low"] - df["Close"].shift(1)).abs(),
    ], axis=1).max(axis=1)
    a = 1.0 / n
    atr = tr.ewm(alpha=a, min_periods=n, adjust=False).mean()
    pdi = 100.0 * plus_dm.ewm(alpha=a, min_periods=n, adjust=False).mean() / atr
    mdi = 100.0 * minus_dm.ewm(alpha=a, min_periods=n, adjust=False).mean() / atr
    dx = 100.0 * (pdi - mdi).abs() / (pdi + mdi).replace(0.0, np.nan)
    return dx.ewm(alpha=a, min_periods=n, adjust=False).mean()


def _vwap_session(df: pd.DataFrame, reset_hour: int = 0) -> pd.Series:
    """Session-anchored VWAP (expanding within each session — causal).

    The anchor is the declared session reset hour (UTC); a true swing-point
    anchored VWAP is not expressible in the DSL, so books describing AVWAP are
    implemented as their daily-session variant (declared in brief notes).
    """
    idx = pd.DatetimeIndex(df["Date"])
    session = (idx - pd.Timedelta(hours=reset_hour)).normalize()
    tp = (df["High"] + df["Low"] + df["Close"]) / 3.0
    vol = df["Volume"].astype(float)
    cum_pv = (tp * vol).groupby(session).cumsum()
    cum_v = vol.groupby(session).cumsum()
    return cum_pv / cum_v.replace(0.0, np.nan)


def _supertrend(df: pd.DataFrame, n: int = 10, mult: float = 3.0) -> pd.Series:
    """ATR Supertrend line (causal iteration; close above = uptrend)."""
    atr = btcore.atr_wilder(df["High"], df["Low"], df["Close"], n).to_numpy(np.float64)
    hl2 = ((df["High"] + df["Low"]) / 2.0).to_numpy(np.float64)
    cl = df["Close"].to_numpy(np.float64)
    ub = hl2 + mult * atr
    lb = hl2 - mult * atr
    out = np.full(len(cl), np.nan)
    prev_st = prev_fub = prev_flb = np.nan
    for i in range(len(cl)):
        if np.isnan(ub[i]) or np.isnan(lb[i]):
            continue
        if np.isnan(prev_fub):
            prev_fub, prev_flb, prev_st = ub[i], lb[i], lb[i]
            out[i] = prev_st
            continue
        fub = ub[i] if (ub[i] < prev_fub or cl[i - 1] > prev_fub) else prev_fub
        flb = lb[i] if (lb[i] > prev_flb or cl[i - 1] < prev_flb) else prev_flb
        if prev_st == prev_fub:
            st = fub if cl[i] <= fub else flb
        else:
            st = flb if cl[i] >= flb else fub
        out[i] = st
        prev_st, prev_fub, prev_flb = st, fub, flb
    return pd.Series(out, index=df.index)


def _src(df: pd.DataFrame, name: str) -> pd.Series:
    if name == "hl2":
        return (df["High"] + df["Low"]) / 2.0
    if name == "hlc3":
        return (df["High"] + df["Low"] + df["Close"]) / 3.0
    key = SRC_MAP.get(name.lower())
    if key is None:
        raise DSLValidationError(f"unknown source: {name!r}")
    return df[key].astype(float)


def _indicator(df: pd.DataFrame, node: dict) -> pd.Series:
    name = node["name"].lower()
    n = int(node.get("n", 20))
    src = node.get("src", "close")
    if n < 1:
        raise DSLValidationError(f"indicator {name}: n must be >= 1")
    if name == "sma":
        return _sma(_src(df, src), n)
    if name == "ema":
        return _ema(_src(df, src), n)
    if name == "rsi":
        return _rsi(df["Close"], n)
    if name == "atr":
        return btcore.atr_wilder(df["High"], df["Low"], df["Close"], n)
    if name == "donchian_high":
        return df["High"].rolling(n, min_periods=n).max().shift(1)
    if name == "donchian_low":
        return df["Low"].rolling(n, min_periods=n).min().shift(1)
    if name == "bb_upper":
        k = float(node.get("k", 2.0))
        return _sma(df["Close"], n) + k * df["Close"].rolling(n, min_periods=n).std()
    if name == "bb_lower":
        k = float(node.get("k", 2.0))
        return _sma(df["Close"], n) - k * df["Close"].rolling(n, min_periods=n).std()
    if name == "bb_mid":
        return _sma(df["Close"], n)
    if name == "macd":
        return _ema(df["Close"], int(node.get("fast", 12))) - _ema(
            df["Close"], int(node.get("slow", 26))
        )
    if name == "macd_signal":
        macd = _ema(df["Close"], int(node.get("fast", 12))) - _ema(
            df["Close"], int(node.get("slow", 26))
        )
        return _ema(macd, int(node.get("signal", 9)))
    if name == "roc":
        return df["Close"].pct_change(n)
    if name == "vol_ratio":
        atr = btcore.atr_wilder(df["High"], df["Low"], df["Close"], n)
        return atr / _sma(atr, n)
    if name == "psar":
        return _psar(df, float(node.get("af_step", 0.02)),
                     float(node.get("af_max", 0.2)))
    if name == "stoch_k":
        return _stoch_k(df, n, int(node.get("k", 3)), src)
    if name == "stoch_d":
        k = _stoch_k(df, n, int(node.get("k", 3)), src)
        d = int(node.get("d", 3))
        return k.rolling(d, min_periods=d).mean()
    if name == "willr":
        return _willr(df, n, src)
    if name == "adx":
        return _adx(df, n)
    if name == "vwap":
        return _vwap_session(df, int(node.get("reset_hour", 0)))
    if name == "supertrend":
        return _supertrend(df, n, float(node.get("mult", 3.0)))
    raise DSLValidationError(f"unknown indicator: {name!r}")


def _candle(df: pd.DataFrame, pattern: str, direction: int) -> pd.Series:
    o, h, l, c = df["Open"], df["High"], df["Low"], df["Close"]
    body = (c - o).abs()
    rng = (h - l).replace(0.0, np.nan)
    lower = np.minimum(o, c) - l
    upper = h - np.maximum(o, c)
    prev_o, prev_c = o.shift(1), c.shift(1)
    pattern = pattern.lower()
    if pattern == "engulfing":
        if direction >= 0:
            cond = (c > o) & (prev_c < prev_o) & (o <= prev_c) & (c >= prev_o)
        else:
            cond = (c < o) & (prev_c > prev_o) & (o >= prev_c) & (c <= prev_o)
    elif pattern == "pin":
        if direction >= 0:
            cond = (lower >= 2.0 * body) & (upper <= body) & (body > 0)
        else:
            cond = (upper >= 2.0 * body) & (lower <= body) & (body > 0)
    elif pattern == "inside":
        cond = (h <= h.shift(1)) & (l >= l.shift(1))
    elif pattern == "outside":
        cond = (h > h.shift(1)) & (l < l.shift(1))
    elif pattern == "doji":
        cond = body <= 0.1 * rng
    else:
        raise DSLValidationError(f"unknown candle pattern: {pattern!r}")
    return cond.fillna(False).astype(float)


def _prev_day_level(df: pd.DataFrame, which: str) -> pd.Series:
    day = pd.DatetimeIndex(df["Date"]).normalize()
    agg = "max" if which == "High" else "min"
    daily = df.groupby(day)[which].agg(agg)
    prev = daily.shift(1)
    mapped = day.map(prev)
    return pd.Series(np.asarray(mapped, dtype=np.float64), index=df.index)


def _val(df: pd.DataFrame, x) -> pd.Series | float:
    if isinstance(x, (int, float, np.integer, np.floating)):
        return float(x)
    if isinstance(x, dict):
        # Only a bare {"const": ...} is a scalar. A bare {"src": ...} and any
        # {"op": ...} node (including an indicator that carries its own "src")
        # must go through evaluate(), otherwise indicator arithmetic silently
        # collapses to the raw source series.
        if "op" not in x and "const" in x:
            return float(x["const"])
        return evaluate(df, x)
    raise DSLValidationError(f"bad operand: {x!r}")


def _bool(df: pd.DataFrame, node: dict) -> pd.Series:
    return evaluate(df, node).fillna(0.0) > 0.5


# ---------------------------------------------------------------------------
# Evaluator
# ---------------------------------------------------------------------------

def evaluate(df: pd.DataFrame, node, depth: int = 0) -> pd.Series:
    """Evaluate a rule-tree to a float Series aligned to ``df.index``.

    The result uses data up to and including bar ``t``; ``build`` applies the
    one-bar pre-shift. All primitives are causal.
    """
    if depth > MAX_DEPTH:
        raise DSLValidationError("rule-tree too deep")
    if not isinstance(node, dict):
        raise DSLValidationError(f"node must be a dict, got {type(node).__name__}")

    op = node.get("op")
    if op is None:
        if "src" in node:
            return _src(df, node["src"])
        if "const" in node:
            return pd.Series(float(node["const"]), index=df.index)
        raise DSLValidationError(f"node missing 'op': {node!r}")

    if op in ("gt", "lt", "gte", "lte"):
        a, b = _val(df, node["a"]), _val(df, node["b"])
        cmp = {"gt": a > b, "lt": a < b, "gte": a >= b, "lte": a <= b}[op]
        return pd.Series(cmp, index=df.index).astype(float)

    if op in ("mul", "add", "sub", "div"):
        a, b = _val(df, node["a"]), _val(df, node["b"])
        if op == "mul":
            return a * b
        if op == "add":
            return a + b
        if op == "sub":
            return a - b
        if not isinstance(b, pd.Series):
            b = pd.Series(float(b), index=df.index)
        return a / b.replace(0.0, np.nan)

    if op in ("cross_above", "cross_below"):
        a, b = _val(df, node["a"]), _val(df, node["b"])
        if not isinstance(a, pd.Series):
            a = pd.Series(a, index=df.index)
        if not isinstance(b, pd.Series):
            b = pd.Series(b, index=df.index)
        if op == "cross_above":
            cond = (a > b) & (a.shift(1) <= b.shift(1))
        else:
            cond = (a < b) & (a.shift(1) >= b.shift(1))
        return cond.fillna(False).astype(float)

    if op in ("and", "or"):
        args = node.get("args", [])
        if not args:
            raise DSLValidationError(f"{op} requires non-empty args")
        acc = _bool(df, args[0])
        for a in args[1:]:
            acc = (acc & _bool(df, a)) if op == "and" else (acc | _bool(df, a))
        return acc.astype(float)

    if op == "not":
        return (~_bool(df, node["a"])).astype(float)

    if op == "lag":
        n = int(node.get("n", 1))
        if n < 0:
            raise DSLValidationError("lag n must be >= 0 (no forward indexing)")
        a = _val(df, node["a"])
        if not isinstance(a, pd.Series):
            a = pd.Series(a, index=df.index)
        return a.shift(n)

    if op == "ind":
        return _indicator(df, node)

    if op == "candle":
        return _candle(df, node.get("pattern", "engulfing"),
                       int(node.get("dir", 1)))

    if op == "fvg":
        d = int(node.get("dir", 0))
        f = _fvg_raw(df, int(node.get("lookback", 5)))
        return (f == d).astype(float) if d else (f != 0).astype(float)

    if op == "volume_confirm":
        n = int(node.get("n", 20))
        mult = float(node.get("mult", 1.5))
        return (df["Volume"] > mult * _sma(df["Volume"], n)).fillna(False).astype(float)

    if op == "trend":
        n = int(node.get("n", 200))
        d = int(node.get("dir", 1))
        ema = _ema(df["Close"], n)
        cond = (df["Close"] > ema) if d >= 0 else (df["Close"] < ema)
        return cond.fillna(False).astype(float)

    if op == "session":
        hours = pd.DatetimeIndex(df["Date"]).hour
        start, end = int(node.get("start", 0)), int(node.get("end", 24))
        if start <= end:
            cond = (hours >= start) & (hours < end)
        else:  # wraps midnight
            cond = (hours >= start) | (hours < end)
        return pd.Series(cond, index=df.index).astype(float)

    if op == "near_round":
        step = float(node.get("step", 10.0))
        tol = float(node.get("tol", 2.0))
        dist = (df["Close"] - (df["Close"] / step).round() * step).abs()
        return (dist <= tol).astype(float)

    if op == "prev_day_high":
        return _prev_day_level(df, "High")
    if op == "prev_day_low":
        return _prev_day_level(df, "Low")

    raise DSLValidationError(f"unknown op: {op!r}")


# ---------------------------------------------------------------------------
# Validation + build
# ---------------------------------------------------------------------------

_OPS = {"gt", "lt", "gte", "lte", "cross_above", "cross_below", "mul", "add",
        "sub", "div", "and", "or", "not", "lag", "ind", "candle", "fvg",
        "volume_confirm", "trend", "session", "near_round", "prev_day_high",
        "prev_day_low"}


def validate_tree(node, depth: int = 0) -> None:
    """Static validation of a rule-tree (no data needed)."""
    if depth > MAX_DEPTH:
        raise DSLValidationError("rule-tree too deep")
    if not isinstance(node, dict):
        raise DSLValidationError(f"node must be a dict, got {type(node).__name__}")
    if "src" in node or "const" in node:
        return
    op = node.get("op")
    if op not in _OPS:
        raise DSLValidationError(f"unknown op: {op!r}")
    if op in ("gt", "lt", "gte", "lte", "cross_above", "cross_below",
              "mul", "add", "sub", "div"):
        for k in ("a", "b"):
            if k not in node:
                raise DSLValidationError(f"{op} missing {k!r}")
            validate_tree(node[k], depth + 1)
    elif op in ("and", "or"):
        args = node.get("args")
        if not isinstance(args, list) or not args:
            raise DSLValidationError(f"{op} requires non-empty args list")
        for a in args:
            validate_tree(a, depth + 1)
    elif op == "not":
        validate_tree(node["a"], depth + 1)
    elif op == "lag":
        if int(node.get("n", 1)) < 0:
            raise DSLValidationError("lag n must be >= 0")
        validate_tree(node["a"], depth + 1)
    elif op == "ind":
        _indicator_ok(node)
    elif op in ("candle",):
        if node.get("pattern", "engulfing").lower() not in {
            "engulfing", "pin", "inside", "outside", "doji"
        }:
            raise DSLValidationError(f"unknown candle pattern: {node.get('pattern')}")
    elif op == "fvg":
        pass
    elif op == "volume_confirm":
        if int(node.get("n", 20)) < 1:
            raise DSLValidationError("volume_confirm n must be >= 1")
    elif op == "trend":
        if int(node.get("n", 200)) < 1:
            raise DSLValidationError("trend n must be >= 1")
    elif op == "session":
        for k in ("start", "end"):
            if int(node.get(k, 0)) < 0 or int(node.get(k, 0)) > 24:
                raise DSLValidationError("session hours must be 0..24")
    elif op == "near_round":
        if float(node.get("step", 10.0)) <= 0:
            raise DSLValidationError("near_round step must be > 0")


def _indicator_ok(node: dict) -> None:
    name = node.get("name", "").lower()
    allowed = {"sma", "ema", "rsi", "atr", "donchian_high", "donchian_low",
               "bb_upper", "bb_lower", "bb_mid", "macd", "macd_signal", "roc",
               "vol_ratio", "psar", "stoch_k", "stoch_d", "willr", "adx",
               "vwap", "supertrend"}
    if name not in allowed:
        raise DSLValidationError(f"unknown indicator: {name!r}")
    if name in {"donchian_high", "donchian_low", "roc"} and "n" in node:
        if int(node["n"]) < 1:
            raise DSLValidationError(f"{name} n must be >= 1")
    if name in {"psar", "stoch_k", "stoch_d", "willr", "adx", "supertrend",
                "vwap"}:
        if "n" in node and name not in {"psar", "vwap"} and int(node["n"]) < 1:
            raise DSLValidationError(f"{name} n must be >= 1")
        if name == "adx" and "n" in node and int(node["n"]) < 2:
            raise DSLValidationError("adx n must be >= 2")
        if name == "psar":
            if float(node.get("af_step", 0.02)) <= 0:
                raise DSLValidationError("psar af_step must be > 0")
            if float(node.get("af_max", 0.2)) < float(node.get("af_step", 0.02)):
                raise DSLValidationError("psar af_max must be >= af_step")
        if name in {"stoch_k", "stoch_d"}:
            if int(node.get("k", 3)) < 1 or int(node.get("d", 3)) < 1:
                raise DSLValidationError("stoch smoothing must be >= 1")
        if name == "supertrend" and float(node.get("mult", 3.0)) <= 0:
            raise DSLValidationError("supertrend mult must be > 0")
        if name == "vwap" and not 0 <= int(node.get("reset_hour", 0)) <= 23:
            raise DSLValidationError("vwap reset_hour must be 0..23")
    src = node.get("src", "close")
    if src.lower() not in SRC_MAP and src.lower() not in {"hl2", "hlc3"}:
        raise DSLValidationError(f"unknown source: {src!r}")


def build(df: pd.DataFrame, long_tree: dict, short_tree: dict):
    """Return pre-shifted (sig int8, atr float64) for a DSL rule pair.

    Long and short rules are evaluated independently; when both fire the bar is
    neutral. The final arrays are shifted one bar by the engine contract.
    """
    validate_tree(long_tree)
    validate_tree(short_tree)
    lo = evaluate(df, long_tree).fillna(0.0) > 0.5
    sh = evaluate(df, short_tree).fillna(0.0) > 0.5
    raw = pd.Series(0.0, index=df.index)
    raw[lo & ~sh] = 1.0
    raw[sh & ~lo] = -1.0
    sig = btcore.shift_signal(raw)
    atr = btcore.shift_value(
        btcore.atr_wilder(df["High"], df["Low"], df["Close"], ATR_PERIOD)
    )
    return sig, atr


def describe(node, depth: int = 0) -> str:
    """Human-readable rule description for dossiers."""
    if isinstance(node, (int, float)):
        return f"{node:g}"
    if not isinstance(node, dict):
        return str(node)
    if "op" not in node and "src" in node:
        return node["src"]
    if "const" in node:
        return f"{float(node['const']):g}"
    op = node.get("op")
    if op in ("gt", "lt", "gte", "lte"):
        sym = {"gt": ">", "lt": "<", "gte": ">=", "lte": "<="}[op]
        return f"({describe(node['a'])} {sym} {describe(node['b'])})"
    if op in ("mul", "add", "sub", "div"):
        sym = {"mul": "*", "add": "+", "sub": "-", "div": "/"}[op]
        return f"({describe(node['a'])} {sym} {describe(node['b'])})"
    if op == "cross_above":
        return f"({describe(node['a'])} crosses above {describe(node['b'])})"
    if op == "cross_below":
        return f"({describe(node['a'])} crosses below {describe(node['b'])})"
    if op in ("and", "or"):
        joiner = " AND " if op == "and" else " OR "
        return "(" + joiner.join(describe(a) for a in node["args"]) + ")"
    if op == "not":
        return f"NOT {describe(node['a'])}"
    if op == "lag":
        return f"lag({describe(node['a'])},{node.get('n',1)})"
    if op == "ind":
        bits = [node["name"]]
        if node.get("src", "close") != "close":
            bits.append(node["src"])
        if "n" in node:
            bits.append(str(node["n"]))
        return "ind(" + ",".join(bits) + ")"
    if op == "candle":
        return f"candle({node.get('pattern','engulfing')},dir={node.get('dir',1)})"
    if op == "fvg":
        return f"fvg(dir={node.get('dir',0)})"
    if op == "volume_confirm":
        return f"volume>{node.get('mult',1.5)}xSMA({node.get('n',20)})"
    if op == "trend":
        return f"trend(dir={node.get('dir',1)},n={node.get('n',200)})"
    if op == "session":
        return f"session({node.get('start',0)}-{node.get('end',24)})"
    if op == "near_round":
        return f"near_round({node.get('step',10)},tol={node.get('tol',2)})"
    return op or "?"
