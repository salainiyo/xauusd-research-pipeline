#!/usr/bin/env python3
"""
FOUR-ACCOUNT XAUUSD PORTFOLIO (v8) -- ONE self-contained file (numpy, pandas, numba). One strategy group per firm, one challenge per account, no rule shared.
Two accounts run groups fitted across ALL regimes (2016-26); two run groups fitted ONLY on the 2020-23 trending regime (tested 2024-26).

  ACCOUNT                      FITTED ON     STRATEGY GROUP                                                                     SCALE challenge / funded
  AquaFunded 2-Step Std $71    all regimes   H1 5_6172_candlestick + Tools_momentum + 5_6172_fvg + 5_6334_fvg                     1.0 / 0.5 until the 1st payout, then 0.8
  CTI 2-Step $99               all regimes   Book B Donchian-384 + Book C Williams + H1 Tools_breakout + H1 TPAT_breakout         1.0 / 0.5 until the 1st payout, then 1.0
  FTMO 2-Step Swing ~$100      2020-23 only  Book A NY-open + Book E Dual Thrust + Book F pullback-48 + H1 pin bar                1.0 / 0.5 until the 1st payout, then 1.0
  FundedNext Lite 2-Step $60   2020-23 only  Book D squeeze + H1 5_6172_trend_pullback + Burford FVG + trend-day pullback          1.0 / 0.5 until the 1st payout, then 1.0
  (scale = multiplier on each sleeve's base risk %, 0.5% per sleeve, of the fixed $10,000 account.)

WHAT v8 CHANGED (all five points of the second review)
  1. Closed profit only: a phase is passed and a payout is paid only on CLOSED profit (equity minus any open profit; open losses still count). Carried positions
     are removed at a phase pass / re-buy exactly (per-position carry and floating-P&L matrices).
  2. Daily-loss clock per firm: FTMO = Prague midnight (00:00 CE(S)T); CTI and FundedNext = MT5 server midnight (17:00 New York, ASSUMED: the rulebooks say only
     "day start" / "00:00 server"); Aqua = 00:00 UTC. Daily-loss reference per rulebook: FTMO / CTI / FundedNext = closed balance at the day start, Aqua = higher of balance and equity.
  3. NY open is DST-aware: Book A's range 09:00-10:00 New York, trade window 10:00-14:00 New York, all year (was fixed UTC hours). The DSL "session" op uses the same clock.
  4. Margin is enforced across the whole account: every sleeve's trades are replayed as ONE account in time order; an entry that would push total margin above 90% of the
     account (at the account's gold leverage), or one position above Aqua's 80% cap, is rejected and the sleeves are re-simulated. CTI additionally rejects any entry
     opposite to a position already open in the account (CTI: same-account hedging "not expressly allowed", modelled as prohibited).
  5. Rules re-read from the rulebooks dated 2026-12-05 (below); every unverified item is listed in the footer.
NEW LEVER (fewer funded accounts blown with no payout): trade the funded account at HALF the risk scale until the first payout is banked, then at the full funded scale.
  In the 150-path Monte Carlo this cut 'blown with no payout' from 26-33% to 12-24% of ended funded accounts at about the same net income (see the life stats).

RULES MODELLED
  Aqua 2-Step Std  : 8%/5% targets, daily loss 5% of the higher of balance/equity at 00:00 UTC, $800 STATIC max loss, 3 profitable days ($50+) per phase and before every
                     payout, no consistency rule, no per-trade cap, 90% split less 3% processing fee, $100 minimum, fee refunded with the 4th payout, 14-day cycle,
                     30-day inactivity, gold leverage 1:20 challenge / 1:10 funded, max 80% margin in one position.
  CTI 2-Step       : 10%/5% targets, $500 daily loss from the day-start balance (floating counts), $1,000 STATIC max loss, 3 profitable days ($50+) per phase, no consistency,
                     80% split, payout needs 7 winning days ($12.50+), net profit >= $200 (2% / $100 whichever is higher) and a $100 minimum, paid monthly (30-day cycle), 30-day
                     inactivity, gold leverage 1:10 (ESTIMATE from trackers), commission $5/lot (modelled as $0.05/oz round turn), no same-account hedging, fee $99.
  FTMO 2-Step Swing: 10%/5% targets, $500 daily loss from the balance at 00:00 CE(S)T (equity tested), $1,000 STATIC max loss, 4 trading days (a position opened) per phase,
                     80% split, fee refunded with the first reward, first reward from day 14, $20 minimum, news and weekend holding allowed. Fee EUR 89 -> $100 (ESTIMATE),
                     gold leverage 1:20 (ESTIMATE; the rulebook gives Swing 1:30 for FX).
  FundedNext Lite  : 8%/4% targets, $400 daily loss from the balance at 00:00 server, $800 STATIC max loss, 2 trading days per phase, 80% split, fee refunded with the 3rd
                     reward, 10-business-day cycle (14 calendar days), 60-day inactivity, gold leverage 1:25 challenge / 1:15 funded (official). REQUIRES the paid EA add-on
                     (price shown only at checkout, NOT included). 3% max risk per trade and the 40%-news haircut are not modelled (largest single trade is printed).
  All four are static-floor products, so withdrawing all closed profit each cycle returns the account to its starting state (a modelling choice, optimistic if you keep a buffer).
  Engine           : swap on every night (DST-aware 17:00 New York rollover); a new phase / re-bought account starts with NO open trades.
LIFE STATISTICS (printed per account, history and Monte Carlo): % of lives that reach funded, average days to get funded, and how many funded accounts are blown
  (breach, or closed for inactivity) WITHOUT ever paying a payout, with the average days they survived funded.
NO LOOKAHEAD: every signal at bar t uses data up to and including bar t; fills are at open[t+1]; stop wins a same-bar tie; costs 0.35 spread,
  0.10 slippage per side, 0.05 swap per oz-night (x3 Wednesday). `--audit` re-proves signals on truncated data (must print 0 mismatches).
IN-SAMPLE WARNING: groups were chosen on this 2016-2026 gold history (two of them on 2020-23 only, which earns ~nothing if gold returns to 2016-19
  conditions). Every group is long-biased (short trades lost money), so flat/choppy gold years hurt all four accounts.

Usage: python three_account_book_v8.py --m15 XAU_M15.csv --h1 XAU_H1.csv [--no-mc] [--audit] [--paths 150] [--from-year 2016]
"""
import argparse, re, time
import numpy as np
import pandas as pd
from numba import njit

INIT = 10000.0
CARRY = 400
BASE_COST = dict(spread=0.35, slip=0.10, swap=0.05)
NY = dict(stop=5.0, rr=5.0, risk=0.9, max_pos=1, trail=0, trig=0.0, mult=0.0)
DON = dict(N=384, stop=1.5, rr=8.0, risk=0.5, max_pos=1, trail=0, trig=0.0, mult=0.0)
WIL = dict(k=1.0, stop=3.0, rr=8.0, risk=0.5, max_pos=1, trail=1, trig=1.5, mult=3.0)
SQZ = dict(minlen=3, stop=2.0, rr=3.0, risk=0.5, max_pos=1, trail=1, trig=1.5, mult=3.0)
PB48 = dict(stop=2.0, rr=6.0, risk=0.5, max_pos=1, trail=0, trig=0.0, mult=0.0)
DTH = dict(N=4, k=0.5, stop=3.0, rr=6.0, risk=0.5, max_pos=1, trail=0, trig=0.0, mult=0.0)

# ----------------------------------------------------------------------------- data + signals
def load(path):
    d = pd.read_csv(path)
    d["Date"] = pd.to_datetime(d["Date"], utc=True)
    return d.sort_values("Date").drop_duplicates("Date").reset_index(drop=True)


def ewm_atr(d, n):
    pc = d.Close.shift(1)
    tr = pd.concat([d.High - d.Low, (d.High - pc).abs(), (d.Low - pc).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1 / n, adjust=False).mean()


def _pack(n, lg, sh, atr, warm):
    sig = np.zeros(n, np.int8); sig[np.asarray(lg)] = 1; sig[np.asarray(sh)] = -1; sig[:warm] = 0
    return sig, atr.values.astype(np.float64)


def ny_signal(d):
    n = len(d); c, h, l = d.Close, d.High, d.Low
    atr = ewm_atr(d, 64)
    vol_ok = (atr / atr.rolling(2000).median() >= 1.0).values
    ema = c.ewm(span=2000, adjust=False).mean()
    et = d.Date.dt.tz_convert("America/New_York")
    tod = (((et.dt.hour + 4) % 24) * 60 + et.dt.minute).values          # New York clock expressed on the summer-time (EDT) UTC scale: 13:00-14:00 = 09:00-10:00 New York, all year
    day = d.Date.dt.floor("D").values
    in_rng = (tod >= 13 * 60) & (tod < 14 * 60)
    rng = (pd.DataFrame(dict(day=day, h=h.values, l=l.values))[in_rng].groupby("day").agg(rh=("h", "max"), rl=("l", "min")))
    rg = pd.DataFrame(dict(day=day)).join(rng, on="day")
    win = (tod >= 14 * 60) & (tod < 18 * 60)
    lg = win & (c.values > rg.rh.values) & vol_ok & (c > ema).values
    sh = win & (c.values < rg.rl.values) & vol_ok & (c < ema).values
    cand = pd.Series(lg | sh)
    first = ((cand.groupby(day).cumsum() == 1) & cand).values
    return _pack(n, lg & first, sh & first, atr, 2100)


def don_signal(d, N):
    n = len(d); c, h, l = d.Close, d.High, d.Low
    hi = h.rolling(N).max().shift(1); lo = l.rolling(N).min().shift(1)
    up = pd.Series((c > hi).values); dn = pd.Series((c < lo).values)
    return _pack(n, (up & ~up.shift(1, fill_value=False)).values, (dn & ~dn.shift(1, fill_value=False)).values, ewm_atr(d, 14), 400)


def wil_signal(d, k):
    n = len(d)
    day = d.Date.dt.floor("D")
    g = pd.DataFrame(dict(day=day, o=d.Open, h=d.High, l=d.Low)).groupby("day").agg(o=("o", "first"), h=("h", "max"), l=("l", "min"))
    rgp = (g.h - g.l).shift(1)                                    # previous COMPLETED day's range
    j = pd.DataFrame(dict(day=day)).join(pd.DataFrame(dict(do=g.o, rg=rgp)), on="day")
    up, lo = j.do.values + k * j.rg.values, j.do.values - k * j.rg.values
    c = d.Close.values; hr = d.Date.dt.hour.values; w = (hr >= 7) & (hr < 17)
    lg, sh = w & (c > up), w & (c < lo)
    s = pd.Series(lg | sh); f1 = ((s.groupby(day.values).cumsum() == 1) & s).values
    return _pack(n, lg & f1, sh & f1, ewm_atr(d, 64), 2100)

def sqz_signal(d, minlen):
    """H1 Bollinger-inside-Keltner squeeze (TTM style): on release, trade the side of close vs SMA20. ATR(14)."""
    n = len(d); c = d.Close; sma = c.rolling(20).mean(); sd = c.rolling(20).std(); atr = ewm_atr(d, 14)
    on = ((sma + 2 * sd) < (sma + 1.5 * atr)) & ((sma - 2 * sd) > (sma - 1.5 * atr))
    grp = (on != on.shift()).cumsum(); run = on.astype(int).groupby(grp).cumsum()
    rel = (~on) & on.shift(1, fill_value=False) & (run.shift(1) >= minlen)
    return _pack(n, (rel & (c > sma)).values.copy(), (rel & (c < sma)).values.copy(), atr, 600)


def dth_signal(d, N, k):
    """Dual Thrust: range = max(HH-LC, HC-LL) over the last N COMPLETED days; trigger = day open +/- k*range, 07:00-16:59 UTC."""
    n = len(d); day = d.Date.dt.floor("D")
    g = pd.DataFrame(dict(day=day, o=d.Open, h=d.High, l=d.Low, c=d.Close)).groupby("day").agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"))
    hh, ll = g.h.rolling(N).max().shift(1), g.l.rolling(N).min().shift(1)
    hc, lc = g.c.rolling(N).max().shift(1), g.c.rolling(N).min().shift(1)
    rg = np.maximum(hh - lc, hc - ll)
    j = pd.DataFrame(dict(day=day)).join(pd.DataFrame(dict(do=g.o, rg=rg)), on="day")
    up, lo = j.do.values + k * j.rg.values, j.do.values - k * j.rg.values
    c = d.Close.values; hr = d.Date.dt.hour.values; w = (hr >= 7) & (hr < 17)
    lg, sh = w & (c > up), w & (c < lo)
    s = pd.Series(lg | sh); f1 = ((s.groupby(day.values).cumsum() == 1) & s).values
    return _pack(n, lg & f1, sh & f1, ewm_atr(d, 64), 2100)

def pb48_signal(d):
    """strategies.py strategy_48_pullback (H1): breakout of the 20-bar high/low two bars ago, pullback to that level, confirming candle.
    The original pre-shifts its signal by one bar; the engine then adds one more bar of delay (2-bar effective delay). ATR(14)."""
    n = len(d); c, h, l, o = d.Close, d.High, d.Low, d.Open
    r20 = h.rolling(20).max().shift(1); l20 = l.rolling(20).min().shift(1)
    bo = c.shift(2) > r20.shift(2); pb = (l <= r20.shift(1)) & (c > r20.shift(1)); cn = c > o
    bd = c.shift(2) < l20.shift(2); pbs = (h >= l20.shift(1)) & (c < l20.shift(1))
    lg = (bo & pb & cn).values; sh = (bd & pbs & ~cn).values
    lg2 = np.r_[False, lg[:-1]]; sh2 = np.r_[False, sh[:-1]]                       # the module's .shift(1)
    return _pack(n, lg2, sh2, ewm_atr(d, 14), 2100)


# ----------------------------------------------------------------------------- rule DSL (signal at bar CLOSE; donchian excludes the current bar)
def _ema(s, n): return s.ewm(span=n, adjust=False).mean()


def _rsi(s, n):
    d = s.diff(); g = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean(); l = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + g / l.replace(0, np.nan))


class Ev:
    def __init__(s, df):
        s.df = df; s.src = {k.lower(): df[k] for k in ("Open", "High", "Low", "Close", "Volume")}
        s.atr = ewm_atr(df, 14); s.hr = df.Date.dt.tz_convert("UTC").dt.hour; s.hrn = (df.Date.dt.tz_convert("America/New_York").dt.hour + 4) % 24

    def ind(s, name, n, k=2.0):
        c = s.src["close"]
        if name == "donchian_high": return s.src["high"].rolling(n).max().shift(1)
        if name == "donchian_low": return s.src["low"].rolling(n).min().shift(1)
        if name == "ema": return _ema(c, n)
        if name == "rsi": return _rsi(c, n)
        if name == "roc": return c.pct_change(n) * 100
        if name == "atr": return s.atr
        if name == "vol_ratio": v = s.src["volume"]; return v / v.rolling(n).mean()
        raise ValueError(name)

    def ev(s, x):
        if "const" in x: return float(x["const"])
        if "src" in x: return s.src[x["src"]]
        o = x["op"]; c = s.src["close"]; op_ = s.src["open"]; h = s.src["high"]; l = s.src["low"]
        if o in ("and", "or"):
            r = None
            for a in x["args"]:
                v = s.ev(a).fillna(False).astype(bool); r = v if r is None else ((r & v) if o == "and" else (r | v))
            return r
        if o == "gt": return s.ev(x["a"]) > s.ev(x["b"])
        if o == "lt": return s.ev(x["a"]) < s.ev(x["b"])
        if o == "lte": return s.ev(x["a"]) <= s.ev(x["b"])
        if o == "gte": return s.ev(x["a"]) >= s.ev(x["b"])
        if o == "mul": return s.ev(x["a"]) * s.ev(x["b"])
        if o == "sub": return s.ev(x["a"]) - s.ev(x["b"])
        if o == "lag":
            v = s.ev(x["a"]); return v.shift(x["n"]) if hasattr(v, "shift") else v
        if o == "ind": return s.ind(x["name"], x["n"], x.get("k", 2.0))
        if o == "volume_confirm": return s.src["volume"] > x["mult"] * s.src["volume"].rolling(x["n"]).mean()
        if o == "trend": e = _ema(c, x["n"]); return (c > e) if x["dir"] == 1 else (c < e)
        if o == "session": return (s.hrn >= x["start"]) & (s.hrn < x["end"])   # New York clock on the EDT UTC scale (DST-aware)
        if o == "candle":
            p = x["pattern"]
            if p == "inside": return (h < h.shift(1)) & (l > l.shift(1))
            if p == "engulfing":
                if x["dir"] == 1: return (c > op_) & (c.shift(1) < op_.shift(1)) & (c >= op_.shift(1)) & (op_ <= c.shift(1))
                return (c < op_) & (c.shift(1) > op_.shift(1)) & (c <= op_.shift(1)) & (op_ >= c.shift(1))
            if p == "pin":   # ASSUMED definition: the wick on the reversal side >= 2x body and >= 60% of the bar's range
                rg = (h - l).replace(0, np.nan); body = (c - op_).abs()
                lw = pd.concat([c, op_], axis=1).min(axis=1) - l; uw = h - pd.concat([c, op_], axis=1).max(axis=1)
                return ((lw >= 2 * body) & (lw >= 0.6 * rg)) if x["dir"] == 1 else ((uw >= 2 * body) & (uw >= 0.6 * rg))
        if o == "fvg": return (l > h.shift(2)) if x["dir"] == 1 else (h < l.shift(2))   # 3-bar imbalance completed at this bar's close
        raise ValueError(o)


def dsl_signal(df, spec):
    e = Ev(df); L = e.ev(spec["entry_long"]).fillna(False).astype(bool).values; S = e.ev(spec["entry_short"]).fillna(False).astype(bool).values
    sg = np.zeros(len(df), np.int8); sg[S] = -1; sg[L] = 1; sg[:2100] = 0
    return sg, ewm_atr(df, 14).values.astype(np.float64)


# stop = ATR multiple, rr = reward:risk. Aqua group = the three H1 rules from the shortlist + Book D; FundedNext group = the top-10 survivors.
SHORTLIST_SPECS = {
    'Tools_breakout': {"entry_long": {"op": "and", "args": [{"op": "gt", "a": {"src": "close"}, "b": {"op": "ind", "name": "donchian_high", "n": 12}}, {"op": "volume_confirm", "n": 20, "mult": 1.25}]}, "entry_short": {"op": "lt", "a": {"src": "close"}, "b": {"op": "ind", "name": "donchian_low", "n": 12}}, "stop": 2.0, "rr": 6.0},
    'TPAT_momentum': {"entry_long": {"op": "and", "args": [{"op": "gt", "a": {"op": "ind", "name": "roc", "n": 10}, "b": {"const": 0}}, {"op": "gt", "a": {"src": "close"}, "b": {"op": "ind", "name": "ema", "n": 10}}]}, "entry_short": {"op": "and", "args": [{"op": "lt", "a": {"op": "ind", "name": "roc", "n": 10}, "b": {"const": 0}}, {"op": "lt", "a": {"src": "close"}, "b": {"op": "ind", "name": "ema", "n": 10}}]}, "stop": 2.5, "rr": 5.0},
    '5_6172_candlestick': {"entry_long": {"op": "and", "args": [{"op": "candle", "pattern": "engulfing", "dir": 1}, {"op": "trend", "dir": 1, "n": 200}]}, "entry_short": {"op": "and", "args": [{"op": "candle", "pattern": "engulfing", "dir": -1}, {"op": "trend", "dir": -1, "n": 200}]}, "stop": 3.0, "rr": 4.0}
,
    'Tools_mean_reversion': {"entry_long": {"op": "and", "args": [{"op": "lt", "a": {"op": "ind", "name": "rsi", "n": 3}, "b": {"const": 10.0}}, {"op": "gt", "a": {"src": "close"}, "b": {"op": "ind", "name": "ema", "n": 200}}]}, "entry_short": {"op": "and", "args": [{"op": "gt", "a": {"op": "ind", "name": "rsi", "n": 3}, "b": {"const": 90.0}}, {"op": "lt", "a": {"src": "close"}, "b": {"op": "ind", "name": "ema", "n": 200}}]}, "stop": 2.0, "rr": 6.0},
    '5_6172_trend_pullback': {"entry_long": {"op": "and", "args": [{"op": "gt", "a": {"src": "close"}, "b": {"op": "ind", "name": "ema", "n": 150}}, {"op": "lte", "a": {"src": "low"}, "b": {"op": "ind", "name": "ema", "n": 15}}, {"op": "gt", "a": {"src": "close"}, "b": {"src": "open"}}]}, "entry_short": {"op": "and", "args": [{"op": "lt", "a": {"src": "close"}, "b": {"op": "ind", "name": "ema", "n": 150}}, {"op": "gte", "a": {"src": "high"}, "b": {"op": "ind", "name": "ema", "n": 15}}, {"op": "lt", "a": {"src": "close"}, "b": {"src": "open"}}]}, "stop": 3.0, "rr": 4.0}
,
    '5_6334_fvg': {"entry_long": {"op": "and", "args": [{"op": "gt", "a": {"src": "close"}, "b": {"op": "ind", "name": "donchian_high", "n": 30}}, {"op": "fvg", "dir": 1}]}, "entry_short": {"op": "and", "args": [{"op": "lt", "a": {"src": "close"}, "b": {"op": "ind", "name": "donchian_low", "n": 30}}, {"op": "fvg", "dir": -1}]}, "stop": 2.5, "rr": 3.0}
,
    'TPAT_breakout': {"entry_long": {"op": "and", "args": [{"op": "gt", "a": {"src": "close"}, "b": {"op": "ind", "name": "donchian_high", "n": 25}}, {"op": "volume_confirm", "n": 20, "mult": 1.6}]}, "entry_short": {"op": "lt", "a": {"src": "close"}, "b": {"op": "ind", "name": "donchian_low", "n": 25}}, "stop": 2.5, "rr": 5.0}
,
    'Tools_momentum': {"entry_long": {"op": "and", "args": [{"op": "gt", "a": {"op": "ind", "name": "roc", "n": 10}, "b": {"const": 0}}, {"op": "gt", "a": {"src": "close"}, "b": {"op": "ind", "name": "ema", "n": 40}}]}, "entry_short": {"op": "and", "args": [{"op": "lt", "a": {"op": "ind", "name": "roc", "n": 10}, "b": {"const": 0}}, {"op": "lt", "a": {"src": "close"}, "b": {"op": "ind", "name": "ema", "n": 40}}]}, "stop": 2.0, "rr": 6.0},
    '5_6172_fvg': {"entry_long": {"op": "and", "args": [{"op": "gt", "a": {"src": "close"}, "b": {"op": "ind", "name": "donchian_high", "n": 40}}, {"op": "fvg", "dir": 1}]}, "entry_short": {"op": "and", "args": [{"op": "lt", "a": {"src": "close"}, "b": {"op": "ind", "name": "donchian_low", "n": 40}}, {"op": "fvg", "dir": -1}]}, "stop": 3.0, "rr": 4.0}
}

TOP10_SPECS = {
    'T_3bar_orb': {"entry_long": {"args": [{"end": 15, "op": "session", "start": 13}, {"a": {"a": {"src": "low"}, "n": 1, "op": "lag"}, "b": {"a": {"src": "low"}, "n": 2, "op": "lag"}, "op": "lt"}, {"a": {"a": {"src": "low"}, "n": 2, "op": "lag"}, "b": {"a": {"src": "low"}, "n": 3, "op": "lag"}, "op": "lt"}, {"a": {"a": {"src": "high"}, "n": 1, "op": "lag"}, "b": {"a": {"src": "high"}, "n": 2, "op": "lag"}, "op": "lt"}, {"a": {"a": {"src": "high"}, "n": 2, "op": "lag"}, "b": {"a": {"src": "high"}, "n": 3, "op": "lag"}, "op": "lt"}, {"a": {"a": {"src": "high"}, "n": 1, "op": "lag"}, "b": {"a": {"src": "low"}, "n": 2, "op": "lag"}, "op": "gt"}, {"a": {"src": "close"}, "b": {"a": {"src": "high"}, "n": 2, "op": "lag"}, "op": "gt"}], "op": "and"}, "entry_short": {"args": [{"end": 15, "op": "session", "start": 13}, {"a": {"a": {"src": "high"}, "n": 1, "op": "lag"}, "b": {"a": {"src": "high"}, "n": 2, "op": "lag"}, "op": "gt"}, {"a": {"a": {"src": "high"}, "n": 2, "op": "lag"}, "b": {"a": {"src": "high"}, "n": 3, "op": "lag"}, "op": "gt"}, {"a": {"a": {"src": "low"}, "n": 1, "op": "lag"}, "b": {"a": {"src": "low"}, "n": 2, "op": "lag"}, "op": "gt"}, {"a": {"a": {"src": "low"}, "n": 2, "op": "lag"}, "b": {"a": {"src": "low"}, "n": 3, "op": "lag"}, "op": "gt"}, {"a": {"a": {"src": "low"}, "n": 1, "op": "lag"}, "b": {"a": {"src": "high"}, "n": 2, "op": "lag"}, "op": "lt"}, {"a": {"src": "close"}, "b": {"a": {"src": "low"}, "n": 2, "op": "lag"}, "op": "lt"}], "op": "and"}, "stop": 2.0, "rr": 6.0},
    'T_burford_fvg': {"entry_long": {"args": [{"a": {"src": "close"}, "b": {"n": 55, "name": "donchian_high", "op": "ind"}, "op": "gt"}, {"dir": 1, "op": "fvg"}], "op": "and"}, "entry_short": {"args": [{"a": {"src": "close"}, "b": {"n": 55, "name": "donchian_low", "op": "ind"}, "op": "lt"}, {"dir": -1, "op": "fvg"}], "op": "and"}, "stop": 3.0, "rr": 4.0},
    'T_burford_mom': {"entry_long": {"args": [{"a": {"n": 10, "name": "roc", "op": "ind"}, "b": {"const": 0}, "op": "gt"}, {"a": {"src": "close"}, "b": {"n": 21, "name": "ema", "op": "ind"}, "op": "gt"}], "op": "and"}, "entry_short": {"args": [{"a": {"n": 10, "name": "roc", "op": "ind"}, "b": {"const": 0}, "op": "lt"}, {"a": {"src": "close"}, "b": {"n": 21, "name": "ema", "op": "ind"}, "op": "lt"}], "op": "and"}, "stop": 2.5, "rr": 5.0},
    'T_gartley': {"entry_long": {"args": [{"dir": 1, "n": 50, "op": "trend"}, {"a": {"a": {"src": "low"}, "n": 1, "op": "lag"}, "b": {"n": 20, "name": "ema", "op": "ind"}, "op": "lt"}, {"args": [{"dir": 1, "op": "candle", "pattern": "engulfing"}, {"dir": 1, "op": "candle", "pattern": "pin"}], "op": "or"}], "op": "and"}, "entry_short": {"args": [{"dir": -1, "n": 50, "op": "trend"}, {"a": {"a": {"src": "high"}, "n": 1, "op": "lag"}, "b": {"n": 20, "name": "ema", "op": "ind"}, "op": "gte"}, {"args": [{"dir": -1, "op": "candle", "pattern": "engulfing"}, {"dir": -1, "op": "candle", "pattern": "pin"}], "op": "or"}], "op": "and"}, "stop": 2.0, "rr": 6.0},
    'T_pennant': {"entry_long": {"args": [{"end": 15, "op": "session", "start": 13}, {"a": {"dir": 0, "op": "candle", "pattern": "inside"}, "n": 1, "op": "lag"}, {"a": {"src": "close"}, "b": {"a": {"src": "high"}, "n": 1, "op": "lag"}, "op": "gt"}], "op": "and"}, "entry_short": {"args": [{"end": 15, "op": "session", "start": 13}, {"a": {"dir": 0, "op": "candle", "pattern": "inside"}, "n": 1, "op": "lag"}, {"a": {"src": "close"}, "b": {"a": {"src": "low"}, "n": 1, "op": "lag"}, "op": "lt"}], "op": "and"}, "stop": 1.5, "rr": 3.0},
    'T_pinbar': {"entry_long": {"args": [{"dir": 1, "op": "candle", "pattern": "pin"}, {"dir": 1, "n": 50, "op": "trend"}, {"a": {"a": {"src": "low"}, "b": {"n": 20, "name": "donchian_low", "op": "ind"}, "op": "sub"}, "b": {"a": {"n": 14, "name": "atr", "op": "ind"}, "b": {"const": 0.25}, "op": "mul"}, "op": "lt"}], "op": "and"}, "entry_short": {"args": [{"dir": -1, "op": "candle", "pattern": "pin"}, {"dir": -1, "n": 50, "op": "trend"}, {"a": {"a": {"n": 20, "name": "donchian_high", "op": "ind"}, "b": {"src": "high"}, "op": "sub"}, "b": {"a": {"n": 14, "name": "atr", "op": "ind"}, "b": {"const": 0.25}, "op": "mul"}, "op": "lt"}], "op": "and"}, "stop": 3.0, "rr": 4.0},
    'T_trendday_pb': {"entry_long": {"args": [{"dir": 1, "n": 24, "op": "trend"}, {"a": {"n": 14, "name": "vol_ratio", "op": "ind"}, "b": {"const": 1.3}, "op": "gt"}, {"args": [{"dir": 1, "op": "candle", "pattern": "pin"}, {"dir": 1, "op": "candle", "pattern": "engulfing"}], "op": "or"}], "op": "and"}, "entry_short": {"args": [{"dir": -1, "n": 24, "op": "trend"}, {"a": {"n": 14, "name": "vol_ratio", "op": "ind"}, "b": {"const": 1.3}, "op": "gt"}, {"args": [{"dir": -1, "op": "candle", "pattern": "pin"}, {"dir": -1, "op": "candle", "pattern": "engulfing"}], "op": "or"}], "op": "and"}, "stop": 2.0, "rr": 6.0},
    'T_rsi_meanrev': {"entry_long": {"args": [{"a": {"n": 2, "name": "rsi", "op": "ind"}, "b": {"const": 10.0}, "op": "lt"}, {"a": {"src": "close"}, "b": {"n": 100, "name": "ema", "op": "ind"}, "op": "gt"}], "op": "and"}, "entry_short": {"args": [{"a": {"n": 2, "name": "rsi", "op": "ind"}, "b": {"const": 90.0}, "op": "gt"}, {"a": {"src": "close"}, "b": {"n": 100, "name": "ema", "op": "ind"}, "op": "lt"}], "op": "and"}, "stop": 2.5, "rr": 5.0}
}


# ----------------------------------------------------------------------------- bar engine (same-direction units, risk-% sizing, stop wins ties)
@njit(cache=True)
def simulate(o, h, l, c, sig, atr, swap_hour, wday, stop_atr, rr, risk_pct, max_pos, trail, trail_trig, trail_mult,
             spread, slip, swap, lev, init, minlot_cap, wk, veto):
    """Same-direction multi-unit engine (max_pos units), optional close-based trailing stop."""
    M = 4; n = len(o)
    eqc = np.full(n, init); eql = np.full(n, init); balc = np.full(n, init); ent = np.zeros(n, np.int8)
    ud = np.zeros(M, np.int64); ue = np.zeros(M); us = np.zeros(M); ut = np.zeros(M)
    uo = np.zeros(M); uw = np.zeros(M); ua = np.zeros(M); udist = np.zeros(M); ubest = np.zeros(M); unew = np.zeros(M, np.int64)
    noz = np.zeros(n); tdir = np.zeros(n + 4, np.int8); tpnl = np.zeros(n + 4); nt = 0; maxconc = 0
    bal = init; cs = spread / 2 + slip
    uin = np.zeros(M, np.int64); rec = np.zeros((n + 4, 6))
    for t in range(1, n):
        for j in range(M): unew[j] = 0
        nopen = 0; dirn = 0
        for j in range(M):
            if ud[j] != 0: nopen += 1; dirn = ud[j]
        s = sig[t - 1]; a = atr[t - 1]
        if s != 0 and a == a and a > 0 and nopen < max_pos and (dirn == 0 or dirn == s) and wk[t] == 0 and veto[t] == 0:
            dd = stop_atr * a; dc = dd + 2 * cs
            lots = np.floor(risk_pct / 100.0 * init / (dc * 100.0) / 0.01) * 0.01
            if lots < 0.01 and minlot_cap > 0 and 0.01 * dc * 100.0 <= minlot_cap / 100.0 * init: lots = 0.01   # min-lot override
            mx = np.floor(0.9 * bal * lev / (100.0 * o[t]) / 0.01) * 0.01
            if lots > mx: lots = mx
            if lots >= 0.01:
                for j in range(M):
                    if ud[j] == 0:
                        ud[j] = s; ue[j] = o[t]; us[j] = o[t] - s * dd; ut[j] = o[t] + s * rr * dc
                        uo[j] = lots * 100.0; uw[j] = -cs * uo[j]; ua[j] = a; udist[j] = dd; ubest[j] = o[t]; unew[j] = 1
                        bal -= cs * uo[j]; ent[t] = 1; uin[j] = t
                        break
        tpadj = 0.0; worst_open = 0.0
        for j in range(M):
            if ud[j] == 0: continue
            pos = ud[j]; ex = 0.0; kind = 0
            if pos == 1:
                wpx = l[t]
                if unew[j] == 0 and o[t] <= us[j]: ex = o[t]; kind = 1
                elif l[t] <= us[j]: ex = us[j]; kind = 1
                elif h[t] >= ut[j]: ex = ut[j]; kind = 2
            else:
                wpx = h[t]
                if unew[j] == 0 and o[t] >= us[j]: ex = o[t]; kind = 1
                elif h[t] >= us[j]: ex = us[j]; kind = 1
                elif l[t] <= ut[j]: ex = ut[j]; kind = 2
            if kind != 0:
                real = pos * (ex - ue[j]) * uo[j] - cs * uo[j]
                if kind == 2:
                    flw = pos * (wpx - ue[j]) * uo[j] - cs * uo[j]
                    if flw < real: tpadj += flw - real
                bal += real; tdir[nt] = pos; tpnl[nt] = uw[j] + real; rec[nt, 0] = uin[j]; rec[nt, 1] = t; rec[nt, 2] = pos; rec[nt, 3] = ue[j]; rec[nt, 4] = uo[j]; rec[nt, 5] = uw[j] + real; nt += 1; ud[j] = 0
            else:
                worst_open += pos * (wpx - ue[j]) * uo[j] - cs * uo[j]
        if wk[t] == 1:                                         # no-weekend-holding rule: flatten every open unit at this bar's close
            for j in range(M):
                if ud[j] != 0:
                    real = ud[j] * (c[t] - ue[j]) * uo[j] - cs * uo[j]
                    bal += real; tdir[nt] = ud[j]; tpnl[nt] = uw[j] + real; nt += 1; ud[j] = 0
        nconc = 0; close_open = 0.0
        for j in range(M):
            if ud[j] != 0: nconc += 1
        if nconc > maxconc: maxconc = nconc
        if nconc > 0 and swap_hour[t] == 21:
            for j in range(M):
                if ud[j] != 0:
                    sw = swap * uo[j] * (3.0 if wday[t] == 2 else 1.0)
                    bal -= sw; uw[j] -= sw
        for j in range(M):
            if ud[j] != 0: close_open += ud[j] * (c[t] - ue[j]) * uo[j] - cs * uo[j]
        so = 0.0
        for j in range(M):
            if ud[j] != 0: so += uo[j]
        noz[t] = so; balc[t] = bal
        eqc[t] = bal + close_open
        eql[t] = min(bal + worst_open + tpadj, eqc[t])
        for j in range(M):                                    # trailing update on CLOSE: later bars only
            if ud[j] != 0:
                if ud[j] == 1:
                    if c[t] > ubest[j]: ubest[j] = c[t]
                else:
                    if c[t] < ubest[j]: ubest[j] = c[t]
                if trail == 1 and ud[j] * (ubest[j] - ue[j]) >= trail_trig * udist[j]:
                    ns = ubest[j] - ud[j] * trail_mult * ua[j]
                    if ud[j] == 1 and ns > us[j]: us[j] = ns
                    elif ud[j] == -1 and ns < us[j]: us[j] = ns
    nr = nt
    for j in range(M):                                        # still open at the end of the data: marked at the last close
        if ud[j] != 0:
            rec[nr, 0] = uin[j]; rec[nr, 1] = n - 1; rec[nr, 2] = ud[j]; rec[nr, 3] = ue[j]; rec[nr, 4] = uo[j]
            rec[nr, 5] = uw[j] + ud[j] * (c[n - 1] - ue[j]) * uo[j] - cs * uo[j]; nr += 1
    return eqc, eql, ent, tdir[:nt], tpnl[:nt], maxconc, noz, rec[:nr], balc



def run_sleeve(d, sig, atr, swap_hour, p, risk_scale, minlot_cap, flat_fri, lev, veto=None, extra_rt=0.0):
    if flat_fri:
        dur = int(round(d.Date.diff().dt.total_seconds().median() / 60))
        wk = ((d.Date.dt.weekday.values == 4) & (d.Date.dt.hour.values * 60 + d.Date.dt.minute.values + dur >= 21 * 60)).astype(np.int8)
    else: wk = np.zeros(len(d), np.int8)
    if veto is None: veto = np.zeros(len(d), np.int8)
    f = lambda x: np.ascontiguousarray(x, dtype=np.float64)
    return simulate(f(d.Open.values), f(d.High.values), f(d.Low.values), f(d.Close.values), sig, atr, swap_hour,
                    d.Date.dt.weekday.values.astype(np.int64), p["stop"], p["rr"], p["risk"] * risk_scale, p["max_pos"], p["trail"], p["trig"], p["mult"],
                    BASE_COST["spread"] + extra_rt, BASE_COST["slip"], BASE_COST["swap"], float(lev), INIT, float(minlot_cap), wk, veto)


def swap_flags(d):
    """21 on the last bar of each trading day (rolls at 17:00 New York, DST-aware), else -1."""
    td = (d.Date.dt.tz_convert("America/New_York") + pd.Timedelta(hours=7)).dt.date
    return np.where((td != td.shift(-1)).values, 21, -1).astype(np.int64)


def day_labels(d, tz):
    """Calendar-day label of every bar for a firm's daily-loss clock. UTC | Europe/Prague (FTMO: 00:00 CE(S)T) | NY17 (MT5 server midnight = 17:00 New York)."""
    t = d.Date
    if tz == "UTC": lab = t.dt.tz_convert("UTC").dt.tz_localize(None)
    elif tz == "NY17": lab = (t.dt.tz_convert("America/New_York") + pd.Timedelta(hours=7)).dt.tz_localize(None)
    else: lab = t.dt.tz_convert(tz).dt.tz_localize(None)
    return pd.DatetimeIndex(lab.dt.floor("D").values)


def carry_matrix(d, rec, idx0, ids, spread):
    """carry[d, j]   = close P&L booked on day d+1+j by positions that were still open at the close of day d;
       carfl[d, j]   = floating P&L (equity minus balance) those same positions still show at the close of day d+1+j."""
    last = np.r_[np.where(ids[1:] != ids[:-1])[0], len(ids) - 1]
    day_close = dict(zip(ids[last], last))
    c = d.Close.values; sw = swap_flags(d) == 21; wd = d.Date.dt.weekday.values
    cs = spread / 2 + BASE_COST["slip"]
    out = np.zeros((len(idx0), CARRY)); outf = np.zeros((len(idx0), CARRY))
    for tin, tout, pos, ue, uo, pnl in rec:
        tin, tout = int(tin), int(tout)
        days = np.unique(ids[tin:tout + 1])
        if len(days) < 2: continue
        swb = np.cumsum(np.where(sw[tin:tout + 1], BASE_COST["swap"] * uo * np.where(wd[tin:tout + 1] == 2, 3.0, 1.0), 0.0))
        mark = np.array([pos * (c[day_close[k]] - ue) * uo - 2 * cs * uo - swb[day_close[k] - tin] for k in days[:-1]])
        flo = np.array([pos * (c[day_close[k]] - ue) * uo - cs * uo for k in days[:-1]])         # open P&L still to be realised (exit cost only)
        inc = np.diff(np.r_[mark, pnl])                       # P&L of days[1:]
        for a in range(len(days) - 1):
            for b in range(a + 1, len(days)):
                end = days[a + 1]
                for dd_ in range(days[a], end):               # also covers calendar rows with no bars for this sleeve
                    j = days[b] - dd_ - 1
                    assert j < CARRY
                    out[dd_, j] += inc[b - 1]
                    if b < len(days) - 1: outf[dd_, j] += flo[b]       # still open at that day's close
    return out, outf


def daily_path(eqc, eql, ent, balc, ids, n):
    """Per-day close P&L (pc), worst intraday P&L (pl), entry flag (tr) and open/floating P&L at the close (fl), on the firm's own day grid (n rows)."""
    last = np.r_[np.where(ids[1:] != ids[:-1])[0], len(ids) - 1]; first = np.r_[0, last[:-1] + 1]
    ec = eqc[last]; prev = np.r_[INIT, ec[:-1]]; pc = ec - prev
    pl = np.minimum(np.minimum.reduceat(np.minimum(eql, eqc), first) - prev, np.minimum(pc, 0))
    tr = np.maximum.reduceat(ent, first).astype(np.int8); fl_d = (eqc - balc)[last]; pos = ids[last]
    PC = np.zeros(n); PL = np.zeros(n); TR = np.zeros(n, np.int8); PC[pos] = pc; PL[pos] = pl; TR[pos] = tr
    src = np.searchsorted(pos, np.arange(n), side="right") - 1
    FL = np.where(src >= 0, fl_d[np.maximum(src, 0)], 0.0)       # open P&L persists on calendar rows without bars
    return PC, PL, TR, FL


def max_drawdown(pc, pl):
    cum = np.cumsum(pc); prev = np.r_[0.0, cum[:-1]]
    peak = np.maximum.accumulate(np.r_[0.0, cum])[:-1]
    return float((peak - (prev + pl)).max())


# ----------------------------------------------------------------------------- one prop-account life
# prm vector (see mkprm): FEE NPH T1 T2 DDD DDP MDD MMODE MIND1 MIND2 MINDF SPLIT INACT REFIDX CYC PTHR PTHRF DRM PMIN PFEE
@njit(cache=True)
def life(PC, PL, TR, FLR, CAR, CARFL, oi, cal, start, prm, nocarry):
    """Arrays are indexed [set, day]: set 0 = challenge scale, 1 = funded scale before the first payout, 2 = funded scale after it.
    Phase passes and payouts use CLOSED profit only (equity minus any open profit; open losses still count). Daily-loss reference per DRM:
    0 prior-day equity, 1 prior-day balance (closed), 2 higher of the two."""
    fee = prm[0]; nph = int(prm[1]); t1 = prm[2]; t2 = prm[3]; ddd = prm[4]; ddp = prm[5]; mdd = prm[6]; mmode = int(prm[7]); mind1 = int(prm[8]); mind2 = int(prm[9])
    mindf = int(prm[10]); split = prm[11]; inact = prm[12]; refidx = int(prm[13]); cyc = prm[14]; pthr = prm[15]; pthrF = prm[16]; drm = int(prm[17]); pmin = prm[18]; pfee = prm[19]
    n = PC.shape[1]; ev = -1; init = 10000.0
    if (nocarry & 4) != 0 and start > 0: ev = start - 1      # a re-bought account starts with NO open trades
    eq = init; ref = init; floor = init - mdd; phase = 0; td = 0; npay = 0; paid = 0.0; refund = 0.0; refd = False; last_pay = 0.0; fs = 0.0; lt = cal[start]
    if nph == 0:
        last_pay = cal[start]; fs = cal[start]
    for k in range(start, n):
        cd = cal[k]; fnd = phase >= nph
        s = 0
        if fnd: s = 1 if npay == 0 else 2
        p = PC[s, k]; low = eq + PL[s, k]; flk = FLR[s, k]; trk = TR[s, k]
        if nocarry > 0 and ev >= 0 and k - ev - 1 < CAR.shape[2] and oi[k] - oi[ev] == k - ev:
            j = k - ev - 1; cr = CAR[s, oi[ev], j]; cf = CARFL[s, oi[ev], j]
            lw = min(low - eq - cr, p - cr, 0.0); p -= cr; low = eq + lw; flk -= cf
        if trk == 1: lt = cd
        idle = inact > 0 and cd - lt >= inact
        dl = 1e12
        if ddd > 0: dl = ddd
        if ddp > 0: dl = ddp * ref
        if idle or ref - low >= dl or low <= floor:
            return k + 1, paid, refund, phase, npay, 1, (cd - fs if fnd else 0.0)
        eq += p
        if mmode == 1:
            if trk == 1: td += 1
        elif mmode == 2:
            if p >= (pthrF if fnd else pthr): td += 1
        eqr = eq - max(flk, 0.0)                                   # closed-trade view: open profit does not count, open loss does
        if phase < nph:
            tg = t1 if phase == 0 else t2
            need = mind1 if phase == 0 else mind2
            if eqr >= init * (1 + tg) and td >= need:
                if (nocarry & 1) != 0: ev = k
                phase += 1; eq = init; ref = init; floor = init - mdd; td = 0; lt = cd
                if phase == nph:
                    last_pay = cd; fs = cd
                continue
        elif cd - last_pay >= cyc:
            pr = eqr - init
            if pr <= 0: last_pay = cd
            elif pr >= pmin and td >= mindf:
                if (nocarry & 2) != 0: ev = k
                paid += pr * split * (1.0 - pfee); npay += 1; eq -= pr
                if (not refd) and npay >= refidx and refidx > 0:
                    refund = fee; refd = True
                td = 0; last_pay = cd
        bl = eq - flk
        if drm == 0: ref = eq
        elif drm == 1: ref = bl
        else: ref = max(bl, eq)
    return n, paid, refund, phase, npay, 0, (cal[n - 1] - fs if phase >= nph else 0.0)


DEFAULTS = dict(fee=0., nph=2, t1=0., t2=0., ddd=0., ddp=0., mdd=1000., mmode=0, mind1=0, mind2=0, mindf=0, split=.8, inact=30, refidx=0, cyc=14, pthr=50., pthrF=50., drm=0, pmin=0., pfee=0.)
KEYS = ["fee", "nph", "t1", "t2", "ddd", "ddp", "mdd", "mmode", "mind1", "mind2", "mindf", "split", "inact", "refidx", "cyc", "pthr", "pthrF", "drm", "pmin", "pfee"]
def mkprm(f): g = {**DEFAULTS, **f}; return np.array([float(g[k]) for k in KEYS])


def W(S, ix):
    """Slice a set-stack to a window of days (the carry matrices stay whole and are addressed through oi)."""
    PC, PL, TR, FLR, CAR, CARFL, oi = S
    return (PC[:, ix], PL[:, ix], TR[:, ix], FLR[:, ix], CAR, CARFL, oi[ix])


def _life(S, cal, k, prm, nocarry): return life(S[0], S[1], S[2], S[3], S[4], S[5], S[6], cal, k, prm, nocarry)


def chain(S, cal, f, offs, nocarry):
    """Buy -> play until breach (or end of data) -> re-buy the next day. Returns mean over start offsets of
    (net $/month, gross payouts $/month, fees $/month, buys/year, worst cumulative cash dip $). Payouts are credited when an account life ends."""
    prm = mkprm(f); fee_ = prm[0]; out = []
    for off in offs:
        k = off; fees = pay = ref = 0.0; att = 0; cash = 0.0; mn = 0.0
        while k < len(cal) - 5:
            fees += fee_; att += 1; mn = min(mn, cash - fee_)
            e, p, rf, ph, npy, b, fd = _life(S, cal, k, prm, nocarry)
            pay += p; ref += rf; cash += p + rf - fee_; k = e + 1
        mo = (cal[-1] - cal[off]) / 30.44; out.append(((pay + ref - fees) / mo, (pay + ref) / mo, fees / mo, att / mo * 12, -mn))
    return np.array(out).mean(0)


def lifestats(S, cal, f, offs, nocarry):
    """One row per account life: (reached_funded, days_to_funded, blown, n_payouts, days_funded_before_end). Blown = breach OR closed for inactivity."""
    prm = mkprm(f); nph = int(prm[1]); out = []
    for off in offs:
        k = off
        while k < len(cal) - 5:
            e, p, rf, ph, npy, b, fd = _life(S, cal, k, prm, nocarry)
            tot = cal[min(e - 1, len(cal) - 1)] - cal[k]; funded = ph >= nph
            out.append((funded, (tot - fd) if (funded and nph > 0) else 0.0, bool(b), npy, fd if funded else 0.0)); k = e + 1
    return out


def fmt_stats(L, nph):
    if not L: return "lives: none"
    n = len(L); fun = [x for x in L if x[0]]; txt = f"lives {n}"
    d = np.array([x[1] for x in fun]) if fun else np.array([0.0])
    txt += f" | reach funded {100*len(fun)/n:.0f}% | days to get funded: avg {d.mean():.0f}, median {np.median(d):.0f}"
    done = [x for x in fun if x[2]]                                    # funded lives that ended by breach / inactivity (not cut off by the end of the data)
    nopay = [x for x in done if x[3] == 0]
    if done:
        txt += (f" | funded accounts blown with NO payout: {100*len(nopay)/len(done):.0f}% of {len(done)} ended"
                f" (avg {np.mean([x[4] for x in nopay]) if nopay else 0:.0f} days funded before the blow); ended after >=1 payout: {100*(len(done)-len(nopay))/len(done):.0f}%")
    paid = [x[3] for x in fun]; txt += f" | payouts per funded account: avg {np.mean(paid) if paid else 0:.1f}"
    return txt


# ----------------------------------------------------------------------------- the four accounts (rules re-read from the 2026-12-05 rulebooks)
# tz = the firm's daily-loss clock; drm = daily-loss reference (0 equity, 1 closed balance, 2 higher of both); no_hedge = opposite positions in one account prohibited;
# poscap = largest single position's margin as a share of the account; extra = extra round-trip cost in $/oz (CTI $5/lot commission = $0.05/oz).
ACCOUNTS = [
    dict(name="AquaFunded 2-Step Standard", group="aqua", cs=1.0, fs0=0.5, fs=0.8, lev_c=20, lev_f=10, tz="UTC", no_hedge=False, poscap=0.80, extra=0.0,
         f=dict(fee=71.20, nph=2, t1=.08, t2=.05, ddp=.05, mdd=800, mmode=2, mind1=3, mind2=3, mindf=3, split=.9, inact=30, refidx=4, cyc=14, drm=2, pmin=100., pfee=.03)),
    dict(name="CTI 2-Step", group="cti", cs=1.0, fs0=0.5, fs=1.0, lev_c=10, lev_f=10, tz="NY17", no_hedge=True, poscap=None, extra=0.05,
         f=dict(fee=99., nph=2, t1=.10, t2=.05, ddd=500, mdd=1000, mmode=2, mind1=3, mind2=3, mindf=7, pthrF=12.5, split=.8, inact=30, cyc=30, drm=1, pmin=200.)),
    dict(name="FTMO 2-Step Swing", group="ftmo", cs=1.0, fs0=0.5, fs=1.0, lev_c=20, lev_f=20, tz="Europe/Prague", no_hedge=False, poscap=None, extra=0.0,
         f=dict(fee=100., nph=2, t1=.10, t2=.05, ddd=500, mdd=1000, mmode=1, mind1=4, mind2=4, split=.8, inact=30, refidx=1, cyc=14, drm=1, pmin=20.)),
    dict(name="FundedNext Lite 2-Step", group="fn", cs=1.0, fs0=0.5, fs=1.0, lev_c=25, lev_f=15, tz="NY17", no_hedge=False, poscap=None, extra=0.0,
         f=dict(fee=59.99, nph=2, t1=.08, t2=.04, ddd=400, mdd=800, mmode=1, mind1=2, mind2=2, split=.8, inact=60, refidx=3, cyc=14, drm=1)),
]

S_ = lambda n: "S_" + n
GROUPS = {
    "aqua": [S_("5_6172_candlestick"), S_("Tools_momentum"), S_("5_6172_fvg"), S_("5_6334_fvg")],
    "cti":  ["B", "C", S_("Tools_breakout"), S_("TPAT_breakout")],
    "ftmo": ["A", "E", "F", "T_T_pinbar"],
    "fn":   ["D", S_("5_6172_trend_pullback"), "T_T_burford_fvg", "T_T_trendday_pb"],
}
MARGIN_CAP = 0.90          # sum of margins of all open positions may not exceed this share of the $10,000 account (new entries beyond it are rejected)


def build_signals(m, h):
    sg = {"A": ny_signal(m), "B": don_signal(h, DON["N"]), "C": wil_signal(m, WIL["k"]), "D": sqz_signal(h, SQZ["minlen"]),
          "E": dth_signal(m, DTH["N"], DTH["k"]), "F": pb48_signal(h)}
    swM = np.where(m.Date.dt.minute.values == 45, m.Date.dt.hour.values, -1).astype(np.int64); swH = h.Date.dt.hour.values.astype(np.int64)
    cfg = {"A": (m, swM, NY), "B": (h, swH, DON), "C": (m, swM, WIL), "D": (h, swH, SQZ), "E": (m, swM, DTH), "F": (h, swH, PB48)}
    for nm, sp in SHORTLIST_SPECS.items():
        sg["S_" + nm] = dsl_signal(h, sp); cfg["S_" + nm] = (h, swH, dict(stop=sp["stop"], rr=sp["rr"], risk=0.5, max_pos=1, trail=0, trig=0.0, mult=0.0))
    for nm, sp in TOP10_SPECS.items():
        sg["T_" + nm] = dsl_signal(h, sp); cfg["T_" + nm] = (h, swH, dict(stop=sp["stop"], rr=sp["rr"], risk=0.5, max_pos=1, trail=0, trig=0.0, mult=0.0))
    return sg, cfg, {k: list(v) for k, v in GROUPS.items()}


def audit(m, h, sg, cfg):
    rng = np.random.default_rng(5); bad = 0; tot = 0
    for k, (d, _, _) in cfg.items():
        sig = sg[k][0]
        for cut in rng.integers(3000, len(d) - 60, 4 if len(d) < 100000 else 2):
            c = d.iloc[:cut].reset_index(drop=True)
            if k == "A": s2 = ny_signal(c)[0]
            elif k == "B": s2 = don_signal(c, DON["N"])[0]
            elif k == "C": s2 = wil_signal(c, WIL["k"])[0]
            elif k == "D": s2 = sqz_signal(c, SQZ["minlen"])[0]
            elif k == "E": s2 = dth_signal(c, DTH["N"], DTH["k"])[0]
            elif k == "F": s2 = pb48_signal(c)[0]
            else: s2 = dsl_signal(c, (SHORTLIST_SPECS if k.startswith("S_") else TOP10_SPECS)[k[2:]])[0]
            bad += int((s2 != sig[:cut]).sum()); tot += 1
    print(f"no-lookahead truncation audit: {tot} cuts over {len(cfg)} signals -> mismatches = {bad}")


# ----------------------------------------------------------------------------- world: data, signals, per-clock day grids, account-level simulation
class World:
    def __init__(s, m15, h1, old_swap=False):
        s.m, s.h = load(m15), load(h1)
        s.sg, cfg, s.groups = build_signals(s.m, s.h)
        if not old_swap:
            fl = {id(s.m): swap_flags(s.m), id(s.h): swap_flags(s.h)}
            cfg = {k: (d, fl[id(d)], p) for k, (d, _, p) in cfg.items()}
        s.cfg = cfg; s.GR = {}; s.SIM = {}; s.PATH = {}

    def grid(s, tz):
        if tz in s.GR: return s.GR[tz]
        labs = {id(d): day_labels(d, tz) for d in (s.m, s.h)}
        idx0 = pd.DatetimeIndex(np.union1d(labs[id(s.m)].values, labs[id(s.h)].values))
        ids = {k: idx0.get_indexer(v) for k, v in labs.items()}
        s.GR[tz] = dict(idx0=idx0, ids=ids, cal=np.floor(idx0.to_julian_date().values).astype(np.float64), years=idx0.year.values); return s.GR[tz]

    def margin_pass(s, keys, runs, lev, no_hedge, poscap):
        """Replay all of the group's trades in time order as ONE account: reject an entry if it would push total margin above MARGIN_CAP of the account,
        if one position alone would exceed poscap, or (no_hedge) if it is opposite to a position already open. Returns {sleeve: [entry bars to veto]}, peak margin share, kept trades."""
        tr = []
        for order, k in enumerate(keys):
            d = s.cfg[k][0]; dates = d.Date.values; dur = np.timedelta64(int(round(d.Date.diff().dt.total_seconds().median() / 60)), "m")
            for tin, tout, pos, ue, uo, pnl in runs[k][7]:
                tr.append((dates[int(tin)], order, k, int(tin), dates[int(tout)] + dur, int(pos), uo * ue / lev))
        tr.sort(key=lambda x: (x[0], x[1])); act = []; veto = {k: [] for k in keys}; peak = 0.0; kept = 0
        for te, order, k, tin, tx, pos, mg in tr:
            act = [a for a in act if a[0] > te]; tot = sum(a[2] for a in act)
            bad = tot + mg > MARGIN_CAP * INIT or (poscap is not None and mg > poscap * INIT) or (no_hedge and any(a[1] == -pos for a in act))
            if bad: veto[k].append(tin)
            else: act.append((tx, pos, mg)); peak = max(peak, tot + mg); kept += 1
        return veto, peak / INIT, kept

    def sim(s, group, scale, lev, no_hedge, poscap, extra):
        key = (group, round(scale, 3), float(lev), no_hedge, poscap, extra)
        if key in s.SIM: return s.SIM[key]
        keys = s.groups[group]; vt = {k: np.zeros(len(s.cfg[k][0]), np.int8) for k in keys}
        for it in range(12):
            runs = {}
            for k in keys:
                d, sw, p = s.cfg[k]; runs[k] = run_sleeve(d, *s.sg[k], sw, p, scale, 0.0 if k == "C" else 0.5, False, lev, vt[k], extra)
            nv, peak, kept = s.margin_pass(keys, runs, lev, no_hedge, poscap)
            if not any(len(v) for v in nv.values()): break
            for k, v in nv.items(): vt[k][v] = 1
        s.SIM[key] = dict(runs=runs, peak=peak, vetoed=int(sum(v.sum() for v in vt.values())), kept=kept); return s.SIM[key]

    def paths(s, key, tz, extra):
        pk = (key, tz)
        if pk in s.PATH: return s.PATH[pk]
        g = s.grid(tz); n = len(g["idx0"]); sim = s.SIM[key]
        PC, PL, FL = np.zeros(n), np.zeros(n), np.zeros(n); TR = np.zeros(n, np.int8); CAR = np.zeros((n, CARRY)); CARFL = np.zeros((n, CARRY)); per = {}; worst = 0.0
        for k, r in sim["runs"].items():
            d = s.cfg[k][0]; ids = g["ids"][id(d)]
            pc, pl, tr, fl = daily_path(r[0], r[1], r[2], r[8], ids, n)
            PC += pc; PL += pl; TR = np.maximum(TR, tr); FL += fl
            c_, f_ = carry_matrix(d, r[7], g["idx0"], ids, BASE_COST["spread"] + extra); CAR += c_; CARFL += f_
            tp = r[4]; worst = min(worst, tp.min() if len(tp) else 0.0)
            per[k] = (len(tp), float(tp.sum()), float((tp > 0).mean()) if len(tp) else 0.0, float(tp[r[3] == 1].sum()), float(tp[r[3] == -1].sum()))
        s.PATH[pk] = dict(PC=PC, PL=PL, TR=TR, FL=FL, CAR=CAR, CARFL=CARFL, per=per, worst=worst); return s.PATH[pk]

    def series(s, ac):
        """(stack of three sets [challenge, funded-before-first-payout, funded-after], info)"""
        specs = [(ac["cs"], ac["lev_c"]), (ac["fs0"], ac["lev_f"]), (ac["fs"], ac["lev_f"])]; P = []
        for sc, lv in specs:
            sim = s.sim(ac["group"], sc, lv, ac["no_hedge"], ac["poscap"], ac["extra"]); key = (ac["group"], round(sc, 3), float(lv), ac["no_hedge"], ac["poscap"], ac["extra"])
            P.append((sim, s.paths(key, ac["tz"], ac["extra"])))
        g = s.grid(ac["tz"]); n = len(g["idx0"])
        S = (np.stack([p["PC"] for _, p in P]), np.stack([p["PL"] for _, p in P]), np.stack([p["TR"] for _, p in P]), np.stack([p["FL"] for _, p in P]),
             np.stack([p["CAR"] for _, p in P]), np.stack([p["CARFL"] for _, p in P]), np.arange(n))
        return S, dict(sim=P[2][0], path=P[2][1], grid=g)


def windows(g, from_year):
    y = g["years"]; return np.where(y >= from_year)[0], np.where((y >= from_year) & (y <= 2020))[0], np.where(y >= 2021)[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--m15", default="XAU_M15.csv"); ap.add_argument("--h1", default="XAU_H1.csv")
    ap.add_argument("--no-mc", action="store_true"); ap.add_argument("--audit", action="store_true"); ap.add_argument("--paths", type=int, default=150)
    ap.add_argument("--from-year", type=int, default=2016); ap.add_argument("--old-swap", action="store_true")
    a = ap.parse_args(); t0 = time.time(); nocarry = 1 | 4                    # bits: 1 phase pass, 2 payout, 4 re-buy (a new account starts with no open trades)
    w = World(a.m15, a.h1, a.old_swap)
    print(f"M15 {len(w.m):,} bars {w.m.Date.iloc[0]:%Y-%m-%d}..{w.m.Date.iloc[-1]:%Y-%m-%d} | H1 {len(w.h):,} bars | account ${INIT:,.0f}")
    if a.audit: audit(w.m, w.h, w.sg, w.cfg); return
    offs = list(range(0, 140, 10)); SS = {}
    print("\n" + "=" * 120)
    for ac in ACCOUNTS:
        S, info = w.series(ac); SS[ac["name"]] = (S, info); f = ac["f"]; g = info["grid"]; cal = g["cal"]
        full, train, test = windows(g, a.from_year); sim, ph = info["sim"], info["path"]
        print(f"{ac['name'].upper()} | group '{ac['group']}' ({len(w.groups[ac['group']])} rules) | challenge x{ac['cs']} / funded x{ac['fs0']}->{ac['fs']} | fee ${f['fee']:.2f} | daily-loss clock {ac['tz']}")
        print("  rules (trades, net $ at the funded scale, win%): " + "; ".join(f"{k[2:] if k[:2] in ('S_','T_') else k} {v[0]} / {v[1]:+,.0f} / {100*v[2]:.0f}%" for k, v in ph["per"].items()))
        print(f"  funded-scale profile: raw total ${ph['PC'][full].sum():+,.0f} | max DD ${max_drawdown(ph['PC'][full], ph['PL'][full]):,.0f} | worst single trade ${ph['worst']:,.0f}"
              f" | peak margin ENFORCED across the account {100*sim['peak']:.0f}% (cap {100*MARGIN_CAP:.0f}%) | entries rejected by margin/hedge rules: {sim['vetoed']} of {sim['vetoed']+sim['kept']}"
              f" | long ${sum(v[3] for v in ph['per'].values()):+,.0f} / short ${sum(v[4] for v in ph['per'].values()):+,.0f}")
        tot = chain(W(S, full), cal[full], f, offs, nocarry); a1 = chain(W(S, train), cal[train], f, offs, nocarry); a2 = chain(W(S, test), cal[test], f, offs, nocarry)
        print(f"  history 2016-26: NET ${tot[0]:+.0f}/mo = payouts ${tot[1]:.0f} - fees ${tot[2]:.0f} | {tot[3]:.1f} buys/yr | worst cash dip ${tot[4]:,.0f}  ||  2016-20 ${a1[0]:+.0f}/mo   2021-26 ${a2[0]:+.0f}/mo")
        print("  life stats (history): " + fmt_stats(lifestats(W(S, full), cal[full], f, offs, nocarry), 2))
        print("-" * 120)
    if a.no_mc: return
    mon = {}; 
    for ac in ACCOUNTS:
        g = SS[ac["name"]][1]["grid"]; full = windows(g, a.from_year)[0]; per = pd.PeriodIndex(g["idx0"][full], freq="M")
        mon[ac["name"]] = (full, {p_: np.where(per == p_)[0] for p_ in sorted(set(per))})
    months = sorted(set.intersection(*[set(v[1]) for v in mon.values()]))
    rng = np.random.default_rng(11); R = []; LS = [[] for _ in ACCOUNTS]
    for _ in range(a.paths):
        pk = rng.integers(0, len(months), 120); row = []
        for ai, ac in enumerate(ACCOUNTS):
            S, info = SS[ac["name"]]; cal = info["grid"]["cal"]; full, blocks = mon[ac["name"]]; rows = []; cc = []; off = 0.0
            for i in pk:
                b = blocks[months[i]]; rows.append(b); c = cal[full][b]; ms = months[i].start_time.to_julian_date(); cc.append(c - np.floor(ms) + off); off += months[i].days_in_month
            rows = np.concatenate(rows); cc = np.concatenate(cc); Sw = W(S, full[rows])
            row.append(chain(Sw, cc, ac["f"], [0], nocarry)); LS[ai] += lifestats(Sw, cc, ac["f"], [0], nocarry)
        R.append(row)
    R = np.array(R); tot = R[:, :, 0].sum(1); cap = R[:, :, 4].sum(1)
    print(f"MONTE CARLO ({a.paths} paths x 10 years of resampled whole calendar months; every account sees the same months)")
    for ac, r in zip(ACCOUNTS, R.mean(0)): print(f"  {ac['name']:26s} net ${r[0]:6.0f}/mo  payouts ${r[1]:5.0f}  fees ${r[2]:4.0f}  buys/yr {r[3]:4.1f}")
    for ac, L_ in zip(ACCOUNTS, LS): print(f"  life stats (MC) {ac['name']}: " + fmt_stats(L_, 2))
    print(f"  PORTFOLIO  NET mean ${tot.mean():.0f}/mo  p5 ${np.percentile(tot, 5):.0f}  median ${np.median(tot):.0f}  p95 ${np.percentile(tot, 95):.0f}  P(net<0) {100*np.mean(tot<0):.1f}%"
          f"  | payouts ${R[:,:,1].sum(1).mean():.0f}  fees ${R[:,:,2].sum(1).mean():.0f}  | upfront ${sum(ac['f']['fee'] for ac in ACCOUNTS):.0f}  worst cash dip mean ${cap.mean():.0f}  p95 ${np.percentile(cap, 95):.0f}")
    print(f"done in {time.time() - t0:.0f}s. Not modelled: FundedNext EA add-on price, Aqua $50 news-profit cap, FundedNext 40% news haircut, CTI/Aqua payout extras (VIP ladder, 10% immediate payout); "
          f"ESTIMATE items: all fees, CTI/FTMO gold leverage, FTMO/FundedNext/CTI exact daily-reset clock; withdrawing ALL closed profit each cycle is a modelling choice.")


if __name__ == "__main__":
    main()
