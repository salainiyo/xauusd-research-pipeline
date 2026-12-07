"""Core research engine (AGENTS.md sections 2, 4, 5).

No-lookahead contract implemented here:

1. Strategies return PRE-SHIFTED signals: sig[t] is a decision computed from
   data <= t-1. ATR is pre-shifted the same way. Fills happen at open[t].
2. Entries are processed before bar-t exits; an intrabar exit cannot free a
   slot for a same-bar re-entry.
3. When stop and target are both inside a bar, the stop wins (pessimistic).
4. If a bar opens beyond a resting stop, the fill is open[t] (adverse gap),
   then slippage applies. Weekend holding is allowed, gap-through-stop is real.
5. Trailing / BE / partial triggers are evaluated on bar close and affect
   later bars only; a triggered partial fills at the NEXT bar's open.
6. Costs: spread 0.35 USD/oz round trip (half each side), slippage 0.10 USD/oz
   per side applied adversarially, swap -0.05 USD/oz/night (3x Wednesday,
   charged on the first bar after an overnight hold), commission USD/oz
   (default 0.00, UNVERIFIED). All four are declared assumptions (section 5).
7. is_eod is a precomputed schedule mask from bar timestamps only.

Kernel output is the 10-tuple defined in section 11: index 5 is t_dir.
"""

from __future__ import annotations

import os

os.environ.setdefault("NUMBA_CACHE_DIR", "data/cache/numba")
os.environ.setdefault("NUMBA_NUM_THREADS", "1")
os.environ.setdefault("NUMBA_THREADING_LAYER", "safe")

import numpy as np
import pandas as pd
from numba import njit

# ---------------------------------------------------------------------------
# Data contract (section 2)
# ---------------------------------------------------------------------------

COLUMNS = ["Date", "Open", "High", "Low", "Close", "Volume"]


def load_data(path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df.columns = [c.strip().capitalize() for c in df.columns]
    if "Timestamp" in df.columns and "Date" not in df.columns:
        df = df.rename(columns={"Timestamp": "Date"})
    missing = set(COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"data file missing columns: {sorted(missing)}")
    df["Date"] = pd.to_datetime(df["Date"], utc=True)
    df = df[COLUMNS].sort_values("Date").drop_duplicates("Date").reset_index(drop=True)
    df.index = pd.DatetimeIndex(df["Date"])
    return df


def _datetime_index(df_or_index) -> pd.DatetimeIndex:
    """Accept a DataFrame (uses its Date column) or a DatetimeIndex."""
    if isinstance(df_or_index, pd.DataFrame):
        return pd.DatetimeIndex(df_or_index["Date"])
    return pd.DatetimeIndex(df_or_index)


# ---------------------------------------------------------------------------
# Indicators — rolling / expanding look-back only, then shifted one bar
# ---------------------------------------------------------------------------

def atr_wilder(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
    """Wilder ATR(period). Causal rolling; NaN for the first `period` bars."""
    prev_close = close.shift(1)
    tr = pd.concat(
        [high - low, (high - prev_close).abs(), (low - prev_close).abs()], axis=1
    ).max(axis=1)
    return tr.ewm(alpha=1.0 / period, min_periods=period, adjust=False).mean()


def shift_signal(sig: pd.Series) -> np.ndarray:
    """Pre-shift helper: sig[t] must reflect data <= t-1. NaN -> 0 (flat)."""
    return sig.shift(1).fillna(0.0).to_numpy(dtype=np.int8)


def shift_value(val: pd.Series) -> np.ndarray:
    return val.shift(1).to_numpy(dtype=np.float64)


# ---------------------------------------------------------------------------
# Schedule masks (section 4 rule 7) — derived from timestamps only
# ---------------------------------------------------------------------------

def is_eod_mask(df_or_index, reset_offset_hours: int = 0) -> np.ndarray:
    """True where a bar is the last bar of its (offset) trading day.

    Accepts a DataFrame (Date column) or a DatetimeIndex. Schedule lookup from
    the known bar-timestamp schedule, never a future price or outcome.
    """
    index = _datetime_index(df_or_index)
    shifted = index - pd.Timedelta(hours=reset_offset_hours)
    days = shifted.normalize()
    out = np.empty(len(days), dtype=np.uint8)
    if len(days) == 0:
        return out
    out[:-1] = (days[1:].to_numpy() != days[:-1].to_numpy()).astype(np.uint8)
    out[-1] = 1  # last bar of the dataset closes its day
    return out


def swap_multiplier(df_or_index, is_eod: np.ndarray) -> np.ndarray:
    """Swap charged on the first bar of a new day for the night just ended.

    The night belongs to the previous bar's weekday: 3x when that day is
    Wednesday (declared default, UNVERIFIED until section 16 L3).
    """
    index = _datetime_index(df_or_index)
    n = len(index)
    mult = np.zeros(n, dtype=np.float64)
    weekday = index.weekday.to_numpy()
    for t in range(1, n):
        if is_eod[t - 1]:
            mult[t] = 3.0 if weekday[t - 1] == 2 else 1.0
    return mult


# ---------------------------------------------------------------------------
# Numba kernels
# ---------------------------------------------------------------------------

SL_FIXED = 0
SL_ATR = 1
SL_TRAIL = 2
SL_BE_TRAIL = 3
SL_PARTIAL_BE = 4

R_STOP = 1
R_TARGET = 2
R_PARTIAL = 3
R_FINAL = 4


@njit(cache=True)
def simulate_full(
    op, hi, lo, cl, sig, atr, is_eod, swap_mult,
    sl_mode, sl_value, trail_mult, partial_r, tp_r, risk_cash,
    spread, swap_per_oz, slippage, commission_per_oz,
):
    """Run one configuration over the whole slice.

    Within bar t, for a held position, the order is:
      gap-through-stop check at open[t]  ->  pending partial at open[t]
      ->  intrabar stop/target (stop wins)  ->  close-based trail/BE updates.
    A fresh entry (flat + signal) fills at open[t] BEFORE exit checks, so an
    intrabar exit can never free a slot for a same-bar re-entry.

    Returns (t10, eq, tr_in, tr_out, tr_dir, tr_pnl, tr_reason):
    t10 is the contract 10-tuple (index 5 = t_dir), eq the bar-level
    mark-to-market equity, the tr_* arrays the closed-trade log.
    """
    n = op.shape[0]
    cash = 0.0
    pos = 0
    entry_eff = 0.0
    entry_i = -1
    stop = 0.0
    target = 0.0
    oz = 0.0
    d = 0.0
    partial_pending = False
    be_active = False

    n_long = 0
    n_short = 0
    n_tr = 0
    n_wins = 0
    total_r = 0.0
    t_entry = -1
    t_exit = -1
    max_dd = 0.0
    peak = 0.0
    trade_r = 0.0

    eq_out = np.empty(n, dtype=np.float64)
    max_tr = 8192
    tr_in = np.empty(max_tr, dtype=np.int64)
    tr_out = np.empty(max_tr, dtype=np.int64)
    tr_dir = np.empty(max_tr, dtype=np.int8)
    tr_pnl = np.empty(max_tr, dtype=np.float64)
    tr_reason = np.empty(max_tr, dtype=np.int8)

    for t in range(n):
        # -- swap on first bar after an overnight hold -------------------
        if pos != 0 and t > 0 and is_eod[t - 1] == 1:
            cash -= swap_per_oz * swap_mult[t] * oz

        # -- entries first (rule 2): fill at open[t] ---------------------
        if pos == 0 and sig[t] != 0 and not np.isnan(atr[t]) and atr[t] > 0.0:
            if sig[t] > 0:
                fill = op[t] + spread / 2.0 + slippage
            else:
                fill = op[t] - spread / 2.0 - slippage
            if sl_mode == 0:
                dist = sl_value
            else:
                dist = sl_value * atr[t]
            if dist <= 0.0:
                dist = 1e-9
            stop = fill - sig[t] * dist
            d = dist + spread + 2.0 * slippage + commission_per_oz
            oz = risk_cash / d
            if tp_r > 0.0:
                target = fill + sig[t] * tp_r * d
            elif sig[t] > 0:
                target = 1.0e18
            else:
                target = -1.0e18
            pos = 1 if sig[t] > 0 else -1
            entry_eff = fill
            entry_i = t
            partial_pending = False
            be_active = False
            trade_r = 0.0
            if pos > 0:
                n_long += 1
            else:
                n_short += 1
            if t_entry < 0:
                t_entry = t

        # -- exit handling for a held position ----------------------------
        if pos != 0:
            exit_px = 0.0
            reason = 0
            hit = False
            # (a) gap through the resting stop at the open (rule 4)
            if (pos > 0 and op[t] <= stop) or (pos < 0 and op[t] >= stop):
                exit_px = op[t]
                reason = R_STOP
                hit = True
            else:
                # (b) pending partial (triggered on a previous close): fills
                # at this bar's open, books half, stop already at BE.
                if partial_pending:
                    partial_pending = False
                    if pos > 0:
                        pxf = op[t] - spread / 2.0 - slippage
                    else:
                        pxf = op[t] + spread / 2.0 + slippage
                    pnl_half = pos * (pxf - entry_eff) * (oz * 0.5)
                    cash += pnl_half
                    trade_r += pnl_half / risk_cash
                    oz *= 0.5
                    if n_tr < max_tr:
                        tr_in[n_tr] = entry_i
                        tr_out[n_tr] = t
                        tr_dir[n_tr] = pos
                        tr_pnl[n_tr] = pnl_half
                        tr_reason[n_tr] = R_PARTIAL
                        n_tr += 1
                # (c) intrabar stop / target — stop wins (rule 3)
                if pos > 0:
                    if lo[t] <= stop:
                        exit_px = stop
                        reason = R_STOP
                        hit = True
                    elif hi[t] >= target:
                        exit_px = target
                        reason = R_TARGET
                        hit = True
                else:
                    if hi[t] >= stop:
                        exit_px = stop
                        reason = R_STOP
                        hit = True
                    elif lo[t] <= target:
                        exit_px = target
                        reason = R_TARGET
                        hit = True
            if hit:
                if pos > 0:
                    exit_eff = exit_px - spread / 2.0 - slippage
                else:
                    exit_eff = exit_px + spread / 2.0 + slippage
                pnl = pos * (exit_eff - entry_eff) * oz
                cash += pnl
                trade_r += pnl / risk_cash
                if n_tr < max_tr:
                    tr_in[n_tr] = entry_i
                    tr_out[n_tr] = t
                    tr_dir[n_tr] = pos
                    tr_pnl[n_tr] = pnl
                    tr_reason[n_tr] = reason
                    n_tr += 1
                if trade_r > 0.0:
                    n_wins += 1
                total_r += trade_r
                pos = 0
                oz = 0.0
                partial_pending = False
                be_active = False
                if t_exit < t:
                    t_exit = t

        # -- close-based updates: affect later bars only (rule 5) ---------
        if pos != 0 and not np.isnan(atr[t]) and atr[t] > 0.0:
            close_profit = pos * (cl[t] - entry_eff)
            if sl_mode == SL_TRAIL:
                if pos > 0:
                    cand = cl[t] - trail_mult * atr[t]
                    if cand > stop:
                        stop = cand
                else:
                    cand = cl[t] + trail_mult * atr[t]
                    if cand < stop:
                        stop = cand
            elif sl_mode == SL_BE_TRAIL:
                if not be_active and close_profit >= partial_r * d:
                    be_active = True
                    stop = entry_eff
                if be_active:
                    if pos > 0:
                        cand = cl[t] - trail_mult * atr[t]
                        if cand > stop:
                            stop = cand
                    else:
                        cand = cl[t] + trail_mult * atr[t]
                        if cand < stop:
                            stop = cand
            elif sl_mode == SL_PARTIAL_BE:
                if not partial_pending and not be_active and close_profit >= partial_r * d:
                    partial_pending = True
                    be_active = True
                    stop = entry_eff

        # -- mark-to-market equity and drawdown ---------------------------
        eq = cash
        if pos != 0:
            eq += pos * (cl[t] - entry_eff) * oz
        eq_out[t] = eq
        if eq > peak:
            peak = eq
        dd = peak - eq
        if dd > max_dd:
            max_dd = dd

    # final flush: mark any open position at the last close so every config
    # is comparable (floating pnl becomes realized; equity is unchanged).
    if pos != 0:
        last = n - 1
        if pos > 0:
            pxf = cl[last] - spread / 2.0 - slippage
        else:
            pxf = cl[last] + spread / 2.0 + slippage
        pnl = pos * (pxf - entry_eff) * oz
        cash += pnl
        trade_r += pnl / risk_cash
        if n_tr < max_tr:
            tr_in[n_tr] = entry_i
            tr_out[n_tr] = last
            tr_dir[n_tr] = pos
            tr_pnl[n_tr] = pnl
            tr_reason[n_tr] = R_FINAL
            n_tr += 1
        if trade_r > 0.0:
            n_wins += 1
        total_r += trade_r
        pos = 0
        oz = 0.0

    # direction export: +1 long-only, -1 short-only, 0 mixed/none
    t_dir = 0
    if n_long > 0 and n_short == 0:
        t_dir = 1
    elif n_short > 0 and n_long == 0:
        t_dir = -1

    t10 = (cash, n_tr, max_dd, n_long, n_short, t_dir, t_entry, t_exit, n_wins, total_r)
    return t10, eq_out, tr_in[:n_tr], tr_out[:n_tr], tr_dir[:n_tr], tr_pnl[:n_tr], tr_reason[:n_tr]


def simulate_single(op, hi, lo, cl, sig, atr, is_eod, swap_mult,
                    sl_mode, sl_value, trail_mult, partial_r, tp_r, risk_cash,
                    spread, swap_per_oz, slippage, commission_per_oz):
    """Contract 10-tuple: (pnl, n_trades, max_dd, n_long, n_short, t_dir,
    t_entry, t_exit, n_wins, total_r)."""
    res = simulate_full(
        op, hi, lo, cl, sig, atr, is_eod, swap_mult,
        sl_mode, sl_value, trail_mult, partial_r, tp_r, risk_cash,
        spread, swap_per_oz, slippage, commission_per_oz,
    )
    return res[0]


def as_arrays(df: pd.DataFrame):
    op = np.ascontiguousarray(df["Open"].to_numpy(dtype=np.float64))
    hi = np.ascontiguousarray(df["High"].to_numpy(dtype=np.float64))
    lo = np.ascontiguousarray(df["Low"].to_numpy(dtype=np.float64))
    cl = np.ascontiguousarray(df["Close"].to_numpy(dtype=np.float64))
    return op, hi, lo, cl


def daily_pnl(eq: np.ndarray, is_eod: np.ndarray) -> np.ndarray:
    """Mark-to-market daily PnL at EOD bars (section 11 selection MC input)."""
    eod_idx = np.flatnonzero(is_eod == 1)
    eod_eq = eq[eod_idx]
    if len(eod_eq) == 0:
        return np.empty(0, dtype=np.float64)
    pnl = np.empty_like(eod_eq)
    pnl[0] = eod_eq[0]
    pnl[1:] = eod_eq[1:] - eod_eq[:-1]
    return pnl
