"""Author StrategyBriefs from the books_2 deep-read extractions.

Every brief here is derived from a page-marked extraction under
``research/evidence/newbooks/`` (page numbers come from the ``=== p.N ===``
markers). Rules are causal DSL trees (AGENTS.md §4/§8): the engine computes
them at bar close and shifts one bar, so a "enter next bar/candle" book rule
maps exactly.

Names are the readable strategy identity (``strategy_gen_<name>_<fp>`` after
compile). Re-running is idempotent: briefs are written by content fingerprint.

    python3 scripts/build_new_briefs.py [--dry-run]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT))
sys.path.insert(0, str(_ROOT / "src"))

import paths  # noqa: E402
from knowledge.brief import StrategyBrief  # noqa: E402
from knowledge.synth import save_briefs  # noqa: E402


# ---------------------------------------------------------------------------
# Compact DSL constructors (all validated by StrategyBrief on construction)
# ---------------------------------------------------------------------------
def SRC(s):
    return {"src": s}


def C(v):
    return {"const": float(v)}


def I(name, **kw):
    return {"op": "ind", "name": name, **kw}


def GT(a, b): return {"op": "gt", "a": a, "b": b}
def LT(a, b): return {"op": "lt", "a": a, "b": b}
def GTE(a, b): return {"op": "gte", "a": a, "b": b}
def LTE(a, b): return {"op": "lte", "a": a, "b": b}
def XUP(a, b): return {"op": "cross_above", "a": a, "b": b}
def XDN(a, b): return {"op": "cross_below", "a": a, "b": b}
def ADD(a, b): return {"op": "add", "a": a, "b": b}
def SUB(a, b): return {"op": "sub", "a": a, "b": b}
def MUL(a, b): return {"op": "mul", "a": a, "b": b}
def DIV(a, b): return {"op": "div", "a": a, "b": b}
def AND(*a): return {"op": "and", "args": list(a)}
def OR(*a): return {"op": "or", "args": list(a)}
def NOT(a): return {"op": "not", "a": a}
def LAG(n, a): return {"op": "lag", "n": n, "a": a}
def CANDLE(p, d=0): return {"op": "candle", "pattern": p, "dir": d}
def VC(n=20, mult=1.5): return {"op": "volume_confirm", "n": n, "mult": mult}
def TREND(d, n): return {"op": "trend", "dir": d, "n": n}
def SESS(a, b): return {"op": "session", "start": a, "end": b}
def PDH(): return {"op": "prev_day_high"}
def PDL(): return {"op": "prev_day_low"}
def FVG(d): return {"op": "fvg", "dir": d}


def RNG(lag=0):
    """Bar range, optionally lagged: sub(high, low)."""
    node = SUB(SRC("high"), SRC("low"))
    return LAG(lag, node) if lag else node


# BB width normalised by close: (upper - lower) / close
def BBW(n=20, k=2.0):
    return DIV(SUB(I("bb_upper", n=n, k=k), I("bb_lower", n=n, k=k)), SRC("close"))


def MACD_HIST(fast=12, slow=26, sig=9):
    return SUB(I("macd", fast=fast, slow=slow, signal=sig),
               I("macd_signal", fast=fast, slow=slow, signal=sig))


# ---------------------------------------------------------------------------
# Brief definitions
# ---------------------------------------------------------------------------
# Each entry: name, title, book (file stem of extraction), pages, premise,
# direction, entry_long, entry_short, sl_mode, sl_value, rr, notes.
B = []


def brief(name, title, book, pages, premise, direction, long_, short_, *,
          sl_mode="atr", sl_value=2.0, rr=2.0, notes=""):
    # A one-sided brief neutralises the other side with a never-firing tree
    # ({"const": 0}); direction filtering is also applied downstream.
    if long_ is None:
        long_ = {"const": 0}
    if short_ is None:
        short_ = {"const": 0}
    B.append(dict(name=name, title=title, book=book, pages=pages,
                  premise=premise, direction=direction,
                  entry_long=long_, entry_short=short_,
                  sl_mode=sl_mode, sl_value=sl_value, rr=rr, notes=notes))


# ===== Report-Parabolic SAR Trading Strategy (read in full) =================
brief("psar_ma_cross_reversal",
      "Parabolic SAR flip + 20/40 EMA cross reversal",
      "report_parabolic_sar_trading_strategy", "p.5-10",
      "A Parabolic SAR dot flips to the other side of price while the 20 and "
      "40 period MAs cross in the same direction; enter next candle.",
      "both",
      AND(LT(I("psar"), SRC("close")), GT(I("ema", n=20), I("ema", n=40))),
      AND(GT(I("psar"), SRC("close")), LT(I("ema", n=20), I("ema", n=40))),
      sl_mode="fixed", sl_value=4.0, rr=2.0,
      notes="Book: stop 30-50 pips (~$3-5/oz); exit on opposite MA cross. "
            "State-based (both conditions hold) rather than cross-detected.")

# ===== Street Smarts (Connors/Raschke) ======================================
brief("street_turtle_soup_20d",
      "Turtle Soup: failed 20-day breakout fade",
      "street_smarts_high_probability_short_term_trading_strategies_by",
      "p.16-17",
      "A new 20-day extreme that closes back inside the range traps breakout "
      "traders; fade the failed break.",
      "both",
      AND(LT(SRC("low"), I("donchian_low", n=460)),
          GT(SRC("close"), I("donchian_low", n=460))),
      AND(GT(SRC("high"), I("donchian_high", n=460)),
          LT(SRC("close"), I("donchian_high", n=460))),
      sl_mode="atr", sl_value=0.5, rr=2.0,
      notes="donchian n=460 ~20 trading days on H1 (~1840 on M15). 'prior "
            "extreme >=4 sessions old' qualifier not expressible; dropped.")

brief("street_turtle_soup_plus_one",
      "Turtle Soup Plus One (day-two failed breakout)",
      "street_smarts_high_probability_short_term_trading_strategies_by",
      "p.26-31",
      "Day one closes beyond the 20-day extreme; day two pierces it again but "
      "closes back inside. The day-two reversal is often larger.",
      "both",
      AND(LT(LAG(1, SRC("low")), LAG(1, I("donchian_low", n=460))),
          LT(LAG(1, SRC("close")), LAG(1, I("donchian_low", n=460))),
          LT(SRC("low"), LAG(1, I("donchian_low", n=460))),
          GT(SRC("close"), LAG(1, I("donchian_low", n=460)))),
      AND(GT(LAG(1, SRC("high")), LAG(1, I("donchian_high", n=460))),
          GT(LAG(1, SRC("close")), LAG(1, I("donchian_high", n=460))),
          GT(SRC("high"), LAG(1, I("donchian_high", n=460))),
          LT(SRC("close"), LAG(1, I("donchian_high", n=460)))),
      sl_mode="atr", sl_value=0.5, rr=2.0,
      notes="Day-one/day-two encoded as consecutive bars; n=460 is the H1 "
            "20-day proxy.")

brief("street_80_20_reversal",
      "80-20's: opposite-extreme day reversal",
      "street_smarts_high_probability_short_term_trading_strategies_by",
      "p.35-36",
      "Yesterday opened near one extreme and closed near the other; today's "
      "penetration of yesterday's extreme that closes back inside reverses.",
      "both",
      AND(GTE(DIV(SUB(LAG(1, SRC("open")), LAG(1, SRC("low"))),
                  SUB(LAG(1, SRC("high")), LAG(1, SRC("low")))), C(0.8)),
          LTE(DIV(SUB(LAG(1, SRC("close")), LAG(1, SRC("low"))),
                  SUB(LAG(1, SRC("high")), LAG(1, SRC("low")))), C(0.2)),
          LT(SRC("low"), LAG(1, SRC("low"))),
          GT(SRC("close"), LAG(1, SRC("low")))),
      AND(LTE(DIV(SUB(LAG(1, SRC("open")), LAG(1, SRC("low"))),
                  SUB(LAG(1, SRC("high")), LAG(1, SRC("low")))), C(0.2)),
          GTE(DIV(SUB(LAG(1, SRC("close")), LAG(1, SRC("low"))),
                  SUB(LAG(1, SRC("high")), LAG(1, SRC("low")))), C(0.8)),
          GT(SRC("high"), LAG(1, SRC("high"))),
          LT(SRC("close"), LAG(1, SRC("high")))),
      sl_mode="atr", sl_value=1.0, rr=1.0,
      notes="Book is a day-trade scalp; daily-bar notions encoded on the bar "
            "series. Penetration depth (5-15 ticks) discretionary.")

brief("street_momentum_pinball",
      "Momentum Pinball (RSI-2 + range break)",
      "street_smarts_high_probability_short_term_trading_strategies_by",
      "p.40-41",
      "Short-term RSI exhaustion on day one plus a first-range breakout on "
      "day two captures a one-to-two day swing.",
      "both",
      AND(LT(LAG(1, I("rsi", n=2)), C(30)),
          GT(SRC("close"), I("donchian_high", n=1))),
      AND(GT(LAG(1, I("rsi", n=2)), C(70)),
          LT(SRC("close"), I("donchian_low", n=1))),
      sl_mode="atr", sl_value=1.0, rr=1.5,
      notes="LBR/RSI(3 of ROC1) proxied by rsi(2) on close; 'first hour range' "
            "proxied by donchian_high(1) (prior bar high).")

brief("street_anti_stoch_hook",
      "Anti: stochastic hook continuation",
      "street_smarts_high_probability_short_term_trading_strategies_by",
      "p.52-53",
      "With the slow stochastic trending, a fast-stochastic hook back in the "
      "trend direction marks explosive continuation.",
      "both",
      AND(GT(I("stoch_d", n=7, k=4, d=10), LAG(1, I("stoch_d", n=7, k=4, d=10))),
          GT(I("stoch_k", n=7, k=4), LAG(1, I("stoch_k", n=7, k=4))),
          LT(LAG(1, I("stoch_k", n=7, k=4)), LAG(2, I("stoch_k", n=7, k=4)))),
      AND(LT(I("stoch_d", n=7, k=4, d=10), LAG(1, I("stoch_d", n=7, k=4, d=10))),
          LT(I("stoch_k", n=7, k=4), LAG(1, I("stoch_k", n=7, k=4))),
          GT(LAG(1, I("stoch_k", n=7, k=4)), LAG(2, I("stoch_k", n=7, k=4)))),
      sl_mode="atr", sl_value=1.5, rr=2.0,
      notes="7-%K smoothed-4 / 10-%D mapped to stoch_k(n=7,k=4)/stoch_d(n=7,k=4,d=10).")

brief("street_holy_grail_adx_pullback",
      "Holy Grail: ADX trend pullback to 20-EMA",
      "street_smarts_high_probability_short_term_trading_strategies_by",
      "p.62-63",
      "In a strong trend (ADX>30 rising), the first pullback to the 20-period "
      "EMA resumes the trend; enter on the prior-bar break.",
      "both",
      AND(GT(I("adx", n=14), C(30)),
          GT(I("adx", n=14), LAG(1, I("adx", n=14))),
          LTE(SRC("low"), I("ema", n=20)),
          GT(SRC("close"), LAG(1, SRC("high")))),
      AND(GT(I("adx", n=14), C(30)),
          GT(I("adx", n=14), LAG(1, I("adx", n=14))),
          GTE(SRC("high"), I("ema", n=20)),
          LT(SRC("close"), LAG(1, SRC("low")))),
      sl_mode="atr", sl_value=1.5, rr=2.0,
      notes="Touch + prior-bar breakout collapsed into one bar-close rule.")

brief("street_adx_gapper",
      "ADX Gapper: counter-gap with the trend",
      "street_smarts_high_probability_short_term_trading_strategies_by",
      "p.67-70",
      "In a strong ADX trend, an open gapped against the trend that closes "
      "back through the prior extreme is a correction to buy/sell.",
      "both",
      AND(GT(I("adx", n=12), C(30)), TREND(1, 28),
          LT(SRC("open"), PDL()), GT(SRC("close"), PDL())),
      AND(GT(I("adx", n=12), C(30)), TREND(-1, 28),
          GT(SRC("open"), PDH()), LT(SRC("close"), PDH())),
      sl_mode="atr", sl_value=1.0, rr=2.0,
      notes="+DI/-DI unavailable; trend(28) is the DI proxy. Gold gaps mainly "
            "at the UTC day boundary / weekend.")

brief("street_whiplash_gap_reversal",
      "Whiplash gap reversal",
      "street_smarts_high_probability_short_term_trading_strategies_by",
      "p.75",
      "A morning gap against the prior day that closes back in the gap "
      "direction (top/bottom half of range) follows through overnight.",
      "both",
      AND(LT(SRC("open"), PDL()), GT(SRC("close"), SRC("open")),
          GT(DIV(SUB(SRC("close"), SRC("low")),
                 SUB(SRC("high"), SRC("low"))), C(0.5))),
      AND(GT(SRC("open"), PDH()), LT(SRC("close"), SRC("open")),
          LT(DIV(SUB(SRC("close"), SRC("low")),
                 SUB(SRC("high"), SRC("low"))), C(0.5))),
      sl_mode="atr", sl_value=2.0, rr=2.0,
      notes="MOC entry approximated by next-open fill; day-range position kept.")

brief("street_id_nr4_breakout",
      "ID/NR4 volatility-expansion breakout",
      "street_smarts_high_probability_short_term_trading_strategies_by",
      "p.113-119",
      "An inside day that is also the narrowest range of the last four days "
      "precedes a trend day; bracket the break of its range.",
      "both",
      AND(LT(LAG(1, SRC("high")), LAG(2, SRC("high"))),
          GT(LAG(1, SRC("low")), LAG(2, SRC("low"))),
          LT(RNG(1), RNG(2)), LT(RNG(1), RNG(3)), LT(RNG(1), RNG(4)),
          GT(SRC("close"), LAG(1, SRC("high")))),
      AND(LT(LAG(1, SRC("high")), LAG(2, SRC("high"))),
          GT(LAG(1, SRC("low")), LAG(2, SRC("low"))),
          LT(RNG(1), RNG(2)), LT(RNG(1), RNG(3)), LT(RNG(1), RNG(4)),
          LT(SRC("close"), LAG(1, SRC("low")))),
      sl_mode="atr", sl_value=1.0, rr=3.0,
      notes="Daily-bar construction; on H1 lag(1)=prior hour. Brackets use "
            "prior-bar high/low as the NR4 bar extreme proxy.")

# ===== The Complete Strategy Guide to Day Trading ===========================
brief("csg_pivot_breakout_volume",
      "Pivot breakout with +50% volume and 5% anti-chase cap",
      "the_complete_strategy_guide_to_day_trading_for_a_living_in_2019",
      "p.73",
      "Buy the pivot-point breakout confirmed by a >=50% volume surge, never "
      "chasing more than 5% beyond the pivot.",
      "long",
      AND(GT(SRC("close"), I("donchian_high", n=20)), VC(50, 1.5),
          LTE(DIV(SUB(SRC("close"), I("donchian_high", n=20)),
                  I("donchian_high", n=20)), C(0.05))),
      None,
      sl_mode="atr", sl_value=2.0, rr=3.0,
      notes="'Pivot point' is a chart-pattern base, proxied by donchian(20); "
            "long-side stock playbook (one-sided, excluded by the direction gate).")

brief("csg_golden_cross_50_200",
      "50/200 MA golden cross",
      "the_complete_strategy_guide_to_day_trading_for_a_living_in_2019",
      "p.99",
      "Automated-system example: enter long when the 50-period MA crosses "
      "above the 200-period MA.",
      "both",
      XUP(I("sma", n=50), I("sma", n=200)),
      XDN(I("sma", n=50), I("sma", n=200)),
      sl_mode="atr", sl_value=3.0, rr=3.0,
      notes="Book illustrates on 5-minute charts; periods applied on the "
            "trading timeframe (H1 50/200 = fast).")

brief("csg_weekly_ma_alignment",
      "Weekly MA alignment trend filter",
      "the_complete_strategy_guide_to_day_trading_for_a_living_in_2019",
      "p.54-55",
      "Trade only with the larger trend: price above its rising 10-week MA "
      "(or below a falling one).",
      "both",
      AND(GT(SRC("close"), I("sma", n=1610)),
          GT(I("sma", n=1610), LAG(1, I("sma", n=1610)))),
      AND(LT(SRC("close"), I("sma", n=1610)),
          LT(I("sma", n=1610), LAG(1, I("sma", n=1610)))),
      sl_mode="atr", sl_value=3.0, rr=3.0,
      notes="10 weeks ~1610 H1 bars (70 days). Book applies it as a stock-market "
            "filter; reinterpreted as a self-trend filter.")

# ===== 51 Trading Strategies (Zebra Learn) =================================
brief("zl_bb9ema_gap_fade",
      "Bollinger 9-EMA gap stop-hunt reversal",
      "51_trading_strategies_by_zebra_learn", "p.14-29",
      "In an established trend a counter-gap onto the opposite Bollinger band "
      "(asymmetric band-to-9EMA distance) is a stop-hunt that resumes trend.",
      "both",
      AND(GT(LAG(1, SRC("close")), I("ema", n=9)),
          LT(SRC("open"), LAG(1, SRC("close"))),
          LTE(SRC("low"), I("bb_lower", n=20, k=2.0)),
          GT(SUB(I("ema", n=9), I("bb_lower", n=20, k=2.0)),
             SUB(I("bb_upper", n=20, k=2.0), I("ema", n=9))),
          GT(SRC("close"), SRC("open"))),
      AND(LT(LAG(1, SRC("close")), I("ema", n=9)),
          GT(SRC("open"), LAG(1, SRC("close"))),
          GTE(SRC("high"), I("bb_upper", n=20, k=2.0)),
          GT(SUB(I("bb_upper", n=20, k=2.0), I("ema", n=9)),
             SUB(I("ema", n=9), I("bb_lower", n=20, k=2.0))),
          LT(SRC("close"), SRC("open"))),
      sl_mode="atr", sl_value=1.5, rr=2.0,
      notes="BB period not stated (20/2 assumed). 30-minute chart in book.")

brief("zl_willr_sma14_pullback",
      "Williams %R 14 pullback to -50 with SMA14",
      "51_trading_strategies_by_zebra_learn", "p.30-34",
      "In a trend, after Williams %R reached its extreme, a -50 midline "
      "recross resumes the trend with a minimal stop.",
      "both",
      AND(GT(SRC("close"), I("sma", n=14)),
          XUP(I("willr", n=14), C(-50)),
          GTE(LAG(3, I("willr", n=14)), C(-20))),
      AND(LT(SRC("close"), I("sma", n=14)),
          XUP(I("willr", n=14), C(-50)),
          LTE(LAG(3, I("willr", n=14)), C(-80))),
      sl_mode="atr", sl_value=1.5, rr=2.0,
      notes="Recent-extreme condition approximated with lag(3).")

brief("zl_triangle_volume_breakout",
      "Triangle/range contraction breakout on volume",
      "51_trading_strategies_by_zebra_learn", "p.42-50",
      "After a contraction (range < 5% of price) a high-volume bullish "
      "breakout continues the trend.",
      "long",
      AND(TREND(1, 50), LT(BBW(20, 2.0), C(0.05)),
          GT(SRC("close"), I("donchian_high", n=20)),
          GT(SRC("close"), SRC("open")), VC(20, 1.5)),
      None,
      sl_mode="atr", sl_value=2.0, rr=2.0,
      notes="Triangle trendlines not expressible; contraction+breakout is the "
            "declared proxy. Long-only cash-market strategy.")

brief("zl_bb_squeeze_breakout",
      "Bollinger squeeze then band breakout",
      "51_trading_strategies_by_zebra_learn", "p.64-71",
      "A flat Bollinger-band squeeze precedes a volatility expansion: break "
      "of the band with rising band width starts the move.",
      "both",
      AND(GT(SRC("close"), I("bb_upper", n=20, k=2.0)),
          GT(BBW(), LAG(1, BBW())),
          LT(LAG(3, BBW()), C(0.04))),
      AND(LT(SRC("close"), I("bb_lower", n=20, k=2.0)),
          GT(BBW(), LAG(1, BBW())),
          LT(LAG(3, BBW()), C(0.04))),
      sl_mode="atr", sl_value=2.0, rr=3.0,
      notes="BB Width not a primitive; (upper-lower)/mid rising vs prior bar. "
            "Squeeze threshold 4% is a declared constant.")

brief("zl_ichimoku_cloud",
      "Ichimoku tenkan/kijun + cloud breakout",
      "51_trading_strategies_by_zebra_learn", "p.73-78",
      "Conversion above Base and price above the cloud is a bullish regime; "
      "enter the cloud breakout, stop at the cloud.",
      "both",
      AND(GT(DIV(ADD(I("donchian_high", n=9), I("donchian_low", n=9)), C(2)),
             DIV(ADD(I("donchian_high", n=26), I("donchian_low", n=26)), C(2))),
          GT(SRC("close"),
             DIV(ADD(DIV(ADD(I("donchian_high", n=9), I("donchian_low", n=9)), C(2)),
                     DIV(ADD(I("donchian_high", n=26), I("donchian_low", n=26)), C(2))),
                 C(2))),
          GT(SRC("close"),
             DIV(ADD(I("donchian_high", n=52), I("donchian_low", n=52)), C(2)))),
      AND(LT(DIV(ADD(I("donchian_high", n=9), I("donchian_low", n=9)), C(2)),
             DIV(ADD(I("donchian_high", n=26), I("donchian_low", n=26)), C(2))),
          LT(SRC("close"),
             DIV(ADD(DIV(ADD(I("donchian_high", n=9), I("donchian_low", n=9)), C(2)),
                     DIV(ADD(I("donchian_high", n=26), I("donchian_low", n=26)), C(2))),
                 C(2))),
          LT(SRC("close"),
             DIV(ADD(I("donchian_high", n=52), I("donchian_low", n=52)), C(2)))),
      sl_mode="atr", sl_value=2.0, rr=3.0,
      notes="Ichimoku rebuilt from midpoints via donchian; spans evaluated "
            "undisplaced (approximation). Chikou unused.")

brief("zl_supertrend_pivot_breakout",
      "Supertrend + prior-day breakout",
      "51_trading_strategies_by_zebra_learn", "p.90-97",
      "Price beyond the prior day's extreme while on the trend side of the "
      "Supertrend continues intraday; Supertrend trails.",
      "both",
      AND(GT(SRC("close"), PDH()),
          GT(SRC("close"), I("supertrend", n=7, mult=3.0)),
          GT(SRC("close"), SRC("open"))),
      AND(LT(SRC("close"), PDL()),
          LT(SRC("close"), I("supertrend", n=7, mult=3.0)),
          LT(SRC("close"), SRC("open"))),
      sl_mode="atr", sl_value=1.0, rr=2.0,
      notes="R1/S1 pivot break proxied by prior-day high/low; Supertrend mult "
            "not stated (3.0 assumed).")

brief("zl_rsi_volume_osc_dip",
      "RSI 30/70 with volume-oscillator tandem",
      "51_trading_strategies_by_zebra_learn", "p.108-115",
      "At a pivot, RSI and a volume oscillator reach their extremes together; "
      "enter on the reversal candle.",
      "both",
      AND(LT(I("rsi", n=14), C(30)),
          LT(DIV(SUB(I("sma", n=5, src="volume"), I("sma", n=10, src="volume")),
                 I("sma", n=10, src="volume")), C(-0.3)),
          GT(SRC("close"), SRC("open"))),
      AND(GT(I("rsi", n=14), C(70)),
          GT(DIV(SUB(I("sma", n=5, src="volume"), I("sma", n=10, src="volume")),
                 I("sma", n=10, src="volume")), C(0.3)),
          LT(SRC("close"), SRC("open"))),
      sl_mode="atr", sl_value=1.5, rr=2.0,
      notes="Volume-oscillator periods not stated (5/10 assumed); Dukascopy "
            "tick volume is a proxy.")

brief("zl_double_rsi_htf",
      "Dual-timeframe RSI (fast oversold inside slow bullish)",
      "51_trading_strategies_by_zebra_learn", "p.126-133",
      "A fast-frame RSI oversold pivot that agrees with a slow-frame RSI above "
      "50 filters whipsaws.",
      "both",
      AND(LT(I("rsi", n=14), C(30)), GT(I("rsi", n=168), C(50)),
          GT(SRC("close"), SRC("open"))),
      AND(GT(I("rsi", n=14), C(70)), LT(I("rsi", n=168), C(50)),
          LT(SRC("close"), SRC("open"))),
      sl_mode="atr", sl_value=1.5, rr=3.0,
      notes="HTF RSI(168) approximates the 1-hour RSI on 5-min bars; rescale "
            "per frame (M15->56).")

brief("zl_donchian_pullback_retouch",
      "Donchian touch, pullback, re-break",
      "51_trading_strategies_by_zebra_learn", "p.204-211",
      "After touching the Donchian band, a 3-4 bar pullback that holds and a "
      "re-break of the band resumes the move.",
      "both",
      AND(GTE(LAG(3, SRC("high")), LAG(3, I("donchian_high", n=20))),
          LT(LAG(1, SRC("low")), LAG(1, I("donchian_high", n=20))),
          GT(SRC("close"), I("donchian_high", n=20))),
      AND(LTE(LAG(3, SRC("low")), LAG(3, I("donchian_low", n=20))),
          GT(LAG(1, SRC("high")), LAG(1, I("donchian_low", n=20))),
          LT(SRC("close"), I("donchian_low", n=20))),
      sl_mode="atr", sl_value=1.5, rr=2.0,
      notes="Channel length not stated (20 assumed).")

brief("zl_supertrend_rsi_positional",
      "Supertrend flip + RSI 60/40 positional",
      "51_trading_strategies_by_zebra_learn", "p.230-237",
      "RSI leaving the 40-60 zone with a Supertrend flip confirms a positional "
      "trend entry.",
      "both",
      AND(XUP(I("rsi", n=14), C(60)), GT(SRC("close"), I("supertrend", n=10, mult=3.0))),
      AND(XDN(I("rsi", n=14), C(40)), LT(SRC("close"), I("supertrend", n=10, mult=3.0))),
      sl_mode="atr", sl_value=2.0, rr=3.0,
      notes="Supertrend/RSI periods not stated (10,3 / 14 assumed).")

brief("zl_psar_rsi_scalp",
      "Parabolic SAR + RSI50 + candle colour scalp",
      "51_trading_strategies_by_zebra_learn", "p.254-261",
      "SAR side of price, RSI side of 50 and candle colour all agree on a "
      "fast chart.",
      "both",
      AND(LT(I("psar"), SRC("close")), GT(I("rsi", n=14), C(50)),
          GT(SRC("close"), SRC("open"))),
      AND(GT(I("psar"), SRC("close")), LT(I("rsi", n=14), C(50)),
          LT(SRC("close"), SRC("open"))),
      sl_mode="atr", sl_value=1.0, rr=2.0,
      notes="Heiken-Ashi colour proxied by plain candle colour.")

brief("zl_rsi_vwap_scalp",
      "RSI extreme at session-VWAP snap-back",
      "51_trading_strategies_by_zebra_learn", "p.272-279",
      "Session VWAP as fair-value magnet: RSI extreme while price holds/"
      "rejects VWAP gives a quick snap-back.",
      "both",
      AND(LT(I("rsi", n=14), C(30)), LTE(SRC("low"), I("vwap")),
          GT(SRC("close"), I("vwap"))),
      AND(GT(I("rsi", n=14), C(70)), GTE(SRC("high"), I("vwap")),
          LT(SRC("close"), I("vwap"))),
      sl_mode="atr", sl_value=1.0, rr=2.0,
      notes="Session VWAP (reset 00:00 UTC); the book's NSE anchor differs.")

brief("zl_ema_scalp_first_hour",
      "First-hour EMA extension fade",
      "51_trading_strategies_by_zebra_learn", "p.287-291",
      "In the first hour, a candle that closes beyond a fast EMA without "
      "touching it over-extends; fade the break of its extreme.",
      "both",
      AND(SESS(0, 1),
          LT(LAG(1, SRC("high")), LAG(1, I("ema", n=5))),
          GT(SRC("high"), LAG(1, SRC("high")))),
      AND(SESS(0, 1),
          GT(LAG(1, SRC("low")), LAG(1, I("ema", n=5))),
          LT(SRC("low"), LAG(1, SRC("low")))),
      sl_mode="atr", sl_value=1.0, rr=3.0,
      notes="'First hour' anchored to UTC 00-01; alternatives (07-08, 12-13) "
            "sweepable.")

brief("zl_ema9_21_consolidation_break",
      "9/21 EMA cross out of consolidation",
      "51_trading_strategies_by_zebra_learn", "p.384-390",
      "An EMA 9/21 cross that emerges from a tight range is followed by a "
      "directional range break.",
      "both",
      AND(XUP(I("ema", n=9), I("ema", n=21)), LT(BBW(20, 2.0), C(0.03)),
          GT(SRC("close"), LAG(1, I("donchian_high", n=20))),
          GT(SRC("close"), SRC("open"))),
      AND(XDN(I("ema", n=9), I("ema", n=21)), LT(BBW(20, 2.0), C(0.03)),
          LT(SRC("close"), LAG(1, I("donchian_low", n=20))),
          LT(SRC("close"), SRC("open"))),
      sl_mode="atr", sl_value=1.5, rr=2.0,
      notes="'Consolidation' quantified as BB width < 3% of close.")

brief("zl_pinbar_range_reversal",
      "Pin bar at range extreme, with-trend",
      "51_trading_strategies_by_zebra_learn", "p.399-404",
      "In a trending range, a pin bar at the range extreme marks a failed "
      "breakout; fade it back into the range.",
      "both",
      AND(CANDLE("pin", 1), TREND(1, 50),
          LT(SUB(SRC("low"), I("donchian_low", n=20)),
             MUL(I("atr", n=14), C(0.25)))),
      AND(CANDLE("pin", -1), TREND(-1, 50),
          LT(SUB(I("donchian_high", n=20), SRC("high")),
             MUL(I("atr", n=14), C(0.25)))),
      sl_mode="atr", sl_value=1.0, rr=2.0,
      notes="Range extremes proxied by donchian(20); proximity 0.25 ATR.")

# ===== Trade What You See (Pesavento) ======================================
brief("pw_abcd_confirmation",
      "AB=CD completion with confirmation bar",
      "trade_what_you_see_how_to_profit_from_pattern_recognition_by_larry",
      "p.52-64",
      "Price at a fresh swing extreme completing a measured move, confirmed "
      "by a reversal candle, marks the D reversal.",
      "both",
      AND(LT(SRC("low"), I("donchian_low", n=20)),
          OR(CANDLE("pin", 1), CANDLE("engulfing", 1))),
      AND(GT(SRC("high"), I("donchian_high", n=20)),
          OR(CANDLE("pin", -1), CANDLE("engulfing", -1))),
      sl_mode="atr", sl_value=1.5, rr=2.0,
      notes="AB=CD projection & Fib ratios not expressible; fresh extreme + "
            "reversal candle is the declared proxy.")

brief("pw_gartley_trend_retest",
      "Gartley 222 with-trend retest",
      "trade_what_you_see_how_to_profit_from_pattern_recognition_by_larry",
      "p.71-78",
      "A deep with-trend retracement (higher low in an uptrend) completes the "
      "222 and resumes the trend.",
      "both",
      AND(TREND(1, 50), LT(LAG(1, SRC("low")), I("ema", n=20)),
          OR(CANDLE("engulfing", 1), CANDLE("pin", 1))),
      AND(TREND(-1, 50), GTE(LAG(1, SRC("high")), I("ema", n=20)),
          OR(CANDLE("engulfing", -1), CANDLE("pin", -1))),
      sl_mode="atr", sl_value=1.5, rr=2.0,
      notes="XA/AB/BC/CD geometry dropped; trend=EMA50, deep pullback=EMA20.")

brief("pw_three_drives_fade",
      "Three drives to a fresh extreme, fade",
      "trade_what_you_see_how_to_profit_from_pattern_recognition_by_larry",
      "p.96-102",
      "Three consecutive drives into a fresh extreme mark exhaustion; a "
      "reversal candle at the third drive fades it.",
      "both",
      AND(LT(SRC("close"), I("donchian_low", n=10)),
          LT(LAG(1, SRC("close")), LAG(1, I("donchian_low", n=10))),
          OR(CANDLE("pin", 1), CANDLE("engulfing", 1))),
      AND(GT(SRC("close"), I("donchian_high", n=10)),
          GT(LAG(1, SRC("close")), LAG(1, I("donchian_high", n=10))),
          OR(CANDLE("pin", -1), CANDLE("engulfing", -1))),
      sl_mode="atr", sl_value=1.5, rr=2.0,
      notes="Drive numbering / 1.272-1.618 extensions dropped; 2-bar fresh "
            "extremes + reversal candle is the proxy.")

brief("pw_opening_price_retracement",
      "Opening-price pullback continuation",
      "trade_what_you_see_how_to_profit_from_pattern_recognition_by_larry",
      "p.112-116",
      "30-60 minutes in, price holding above (below) the session anchor and "
      "printing a reversal candle continues away from the open.",
      "both",
      AND(SESS(1, 12), GT(SRC("close"), I("vwap")),
          OR(CANDLE("pin", 1), CANDLE("engulfing", 1))),
      AND(SESS(1, 12), LT(SRC("close"), I("vwap")),
          OR(CANDLE("pin", -1), CANDLE("engulfing", -1))),
      sl_mode="atr", sl_value=1.5, rr=2.0,
      notes="Day-open price not a primitive; session VWAP (reset 00:00 UTC) "
            "is the declared anchor proxy.")

brief("pw_trend_day_pullback",
      "Trend-day shallow pullback continuation",
      "trade_what_you_see_how_to_profit_from_pattern_recognition_by_larry",
      "p.144-157",
      "On an expansion (trend) day, shallow with-trend pullbacks that turn "
      "continue to new extremes.",
      "both",
      AND(TREND(1, 24), GT(I("vol_ratio", n=14), C(1.3)),
          OR(CANDLE("pin", 1), CANDLE("engulfing", 1))),
      AND(TREND(-1, 24), GT(I("vol_ratio", n=14), C(1.3)),
          OR(CANDLE("pin", -1), CANDLE("engulfing", -1))),
      sl_mode="atr", sl_value=1.5, rr=2.0,
      notes="Absolute ES-point pullback limit replaced by vol_ratio>1.3 "
            "expansion proxy.")

brief("pw_nr7_breakout",
      "NR7 breakout",
      "trade_what_you_see_how_to_profit_from_pattern_recognition_by_larry",
      "p.146",
      "The narrowest range of the last seven bars precedes expansion; break "
      "of the prior day's extreme runs.",
      "both",
      AND(LT(RNG(1), RNG(2)), LT(RNG(1), RNG(3)), LT(RNG(1), RNG(4)),
          LT(RNG(1), RNG(5)), LT(RNG(1), RNG(6)), LT(RNG(1), RNG(7)),
          GT(SRC("close"), PDH())),
      AND(LT(RNG(1), RNG(2)), LT(RNG(1), RNG(3)), LT(RNG(1), RNG(4)),
          LT(RNG(1), RNG(5)), LT(RNG(1), RNG(6)), LT(RNG(1), RNG(7)),
          LT(SRC("close"), PDL())),
      sl_mode="atr", sl_value=1.0, rr=3.0,
      notes="NR7 fully expressible; exit inherited from trend-day chapter.")

brief("pw_double_bottom_reclaim",
      "Double bottom stop-run reclaim",
      "trade_what_you_see_how_to_profit_from_pattern_recognition_by_larry",
      "p.129-132",
      "A second low that barely ticks through the first then reverses on a "
      "wide-range bar is a momentum-shift long.",
      "both",
      AND(LTE(SRC("low"), I("donchian_low", n=20)),
          GT(SRC("close"), LAG(1, SRC("low"))),
          GT(RNG(), MUL(I("atr", n=14), C(2.0)))),
      AND(GTE(SRC("high"), I("donchian_high", n=20)),
          LT(SRC("close"), LAG(1, SRC("high"))),
          GT(RNG(), MUL(I("atr", n=14), C(2.0)))),
      sl_mode="atr", sl_value=1.5, rr=2.0,
      notes="Two-swing structure dropped; wide range = 2x ATR(14).")

# ===== Supply and Demand Trading (Frank) ===================================
brief("sd_zone_confirmation_retest",
      "Supply/demand zone pierce-and-reject",
      "supply_and_demand_trading_how_to_master_the_trading_zones_by_frank",
      "p.33-87",
      "Price pierces a fresh zone and a momentum candle closes back out of "
      "it; enter with the zone edge defining risk.",
      "both",
      AND(LTE(SRC("low"), I("donchian_low", n=20)),
          GT(SRC("close"), I("donchian_low", n=20)),
          OR(CANDLE("engulfing", 1), CANDLE("pin", 1))),
      AND(GTE(SRC("high"), I("donchian_high", n=20)),
          LT(SRC("close"), I("donchian_high", n=20)),
          OR(CANDLE("engulfing", -1), CANDLE("pin", -1))),
      sl_mode="atr", sl_value=1.0, rr=3.0,
      notes="Zone detection proxied by donchian(20); base-count/ERC/freshness "
            "scoring not expressible.")

brief("sd_zone_limit_with_trend",
      "With-trend limit at demand/supply zone",
      "supply_and_demand_trading_how_to_master_the_trading_zones_by_frank",
      "p.44-77",
      "In a trend, a pin bar at a fresh zone (proximal line) is a passive "
      "zone entry with a tight distal stop.",
      "both",
      AND(TREND(1, 50), LTE(SRC("low"), I("donchian_low", n=20)),
          CANDLE("pin", 1)),
      AND(TREND(-1, 50), GTE(SRC("high"), I("donchian_high", n=20)),
          CANDLE("pin", -1)),
      sl_mode="atr", sl_value=1.0, rr=3.0,
      notes="Limit-at-zone mechanics approximated by next-open fill on the "
            "zone-touch bar.")

brief("sd_flip_zone_retest",
      "Broken zone flip retest",
      "supply_and_demand_trading_how_to_master_the_trading_zones_by_frank",
      "p.89-94",
      "A decisively broken zone flips role; the first retest of the flipped "
      "level continues the new trend.",
      "both",
      AND(GT(LAG(1, SRC("close")), LAG(1, I("donchian_high", n=20))),
          LTE(SRC("low"), LAG(1, I("donchian_high", n=20))),
          GT(SRC("close"), LAG(1, I("donchian_high", n=20)))),
      AND(LT(LAG(1, SRC("close")), LAG(1, I("donchian_low", n=20))),
          GTE(SRC("high"), LAG(1, I("donchian_low", n=20))),
          LT(SRC("close"), LAG(1, I("donchian_low", n=20)))),
      sl_mode="atr", sl_value=1.0, rr=3.0,
      notes="Flip level = broken donchian extreme; retest = dip back to it "
            "with a close holding beyond.")

brief("sd_trendline_break_retest",
      "Trendline-break first continuation retest",
      "supply_and_demand_trading_how_to_master_the_trading_zones_by_frank",
      "p.97-107",
      "After an over-extended trend breaks its line, the retest of the first "
      "continuation structure is the reversal entry.",
      "both",
      AND(TREND(-1, 50), GT(LAG(1, SRC("close")), LAG(1, I("donchian_low", n=20))),
          GTE(SRC("high"), LAG(1, I("donchian_low", n=20))),
          GT(SRC("close"), LAG(1, I("donchian_low", n=20)))),
      AND(TREND(1, 50), LT(LAG(1, SRC("close")), LAG(1, I("donchian_low", n=20))),
          LTE(SRC("high"), LAG(1, I("donchian_low", n=20))),
          LT(SRC("close"), LAG(1, I("donchian_low", n=20)))),
      sl_mode="atr", sl_value=1.0, rr=3.0,
      notes=">=3 continuation-structure counter and trendline drawing not "
            "expressible; swing-level break+retest encodes the principle.")

brief("sd_starting_gap_reversal",
      "Starting gap counter-trend reversal",
      "supply_and_demand_trading_how_to_master_the_trading_zones_by_frank",
      "p.109-115",
      "A gap against the prevailing trend signals a new imbalance; return "
      "into the pre-gap candle's zone that holds is the reversal entry.",
      "both",
      AND(GT(LAG(1, SRC("open")), LAG(2, SRC("close"))), TREND(-1, 50),
          LTE(SRC("low"), LAG(2, SRC("low"))),
          GT(SRC("close"), LAG(1, SRC("open")))),
      AND(LT(LAG(1, SRC("open")), LAG(2, SRC("close"))), TREND(1, 50),
          GTE(SRC("high"), LAG(2, SRC("high"))),
          LT(SRC("close"), LAG(1, SRC("open")))),
      sl_mode="atr", sl_value=1.5, rr=3.0,
      notes="Pre-gap candle zone approximated by its high/low; gold gaps are "
            "mostly weekend boundaries.")

brief("sd_ending_gap_reversal",
      "Ending gap into opposing zone",
      "supply_and_demand_trading_how_to_master_the_trading_zones_by_frank",
      "p.109-112",
      "A gap with the trend that runs into an opposing zone exhausts the move; "
      "the rejection at the zone reverses.",
      "both",
      AND(LT(LAG(1, SRC("open")), LAG(2, SRC("close"))), TREND(1, 50),
          LTE(SRC("low"), I("donchian_low", n=20)),
          OR(CANDLE("pin", 1), CANDLE("engulfing", 1))),
      AND(GT(LAG(1, SRC("open")), LAG(2, SRC("close"))), TREND(-1, 50),
          GTE(SRC("high"), I("donchian_high", n=20)),
          OR(CANDLE("pin", -1), CANDLE("engulfing", -1))),
      sl_mode="atr", sl_value=1.5, rr=3.0,
      notes="Opposing-zone location proxied by donchian extremes.")

brief("sd_zone_pullback_stoch",
      "Zone test with washed-out momentum",
      "supply_and_demand_trading_how_to_master_the_trading_zones_by_frank",
      "p.117-124",
      "In an uptrend, buy a demand-zone test only when momentum is washed "
      "out; CCI proxy via stochastic extremum.",
      "both",
      AND(GT(SRC("close"), I("sma", n=20)),
          LT(I("stoch_k", n=14, k=3), C(20)),
          LTE(SRC("low"), I("donchian_low", n=20))),
      AND(LT(SRC("close"), I("sma", n=20)),
          GT(I("stoch_k", n=14, k=3), C(80)),
          GTE(SRC("high"), I("donchian_high", n=20))),
      sl_mode="atr", sl_value=1.0, rr=3.0,
      notes="CCI(-100) not a primitive; stochastic 20/80 is the declared proxy; "
            "20-day MA kept as SMA20.")

brief("sd_curve_bias_thirds",
      "Curve-position directional bias (thirds)",
      "supply_and_demand_trading_how_to_master_the_trading_zones_by_frank",
      "p.129-141",
      "Price in the low/high third of its range only allows buys/sells; enter "
      "on a reversal candle in that third.",
      "both",
      AND(LT(SUB(SRC("close"), I("donchian_low", n=40)),
             MUL(C(0.333), SUB(I("donchian_high", n=40), I("donchian_low", n=40)))),
          OR(CANDLE("pin", 1), CANDLE("engulfing", 1))),
      AND(GT(SUB(SRC("close"), I("donchian_low", n=40)),
             MUL(C(0.667), SUB(I("donchian_high", n=40), I("donchian_low", n=40)))),
          OR(CANDLE("pin", -1), CANDLE("engulfing", -1))),
      sl_mode="atr", sl_value=1.5, rr=3.0,
      notes="Single-timeframe donchian(40) band replaces HTF zone nesting.")

# ===== Building Reliable Trading Systems (Fitschen) ========================
brief("fit_gold_ma20_reversal",
      "Gold 20-day MA reversal (always-in)",
      "building_reliable_trading_systems_tradable_strategies_that_perform",
      "p.24-25",
      "A 20-period MA reversal on gold: long when the average turns up, short "
      "when it turns down (always in the market).",
      "both",
      XUP(I("sma", n=20), LAG(1, I("sma", n=20))),
      XDN(I("sma", n=20), LAG(1, I("sma", n=20))),
      sl_mode="atr", sl_value=2.0, rr=2.0,
      notes="Book tested daily gold 1975-2011; reversal exits are the opposite "
            "signal. Applied on the trading timeframe.")

brief("fit_donchian_reversal_20",
      "20-day Donchian stop-and-reverse",
      "building_reliable_trading_systems_tradable_strategies_that_perform",
      "p.60-86",
      "Classic Donchian breakout reversal: go long on a new 20-day high, short "
      "on a new 20-day low (always-in).",
      "both",
      GT(SRC("close"), I("donchian_high", n=20)),
      LT(SRC("close"), I("donchian_low", n=20)),
      sl_mode="atr", sl_value=2.0, rr=2.0,
      notes="Book measures on closes; DSL donchian uses highs/lows (slight "
            "variant). 3-SD catastrophic stop not expressible (ATR proxy).")

brief("fit_donchian_filtered",
      "Donchian with pullback + 70-day trend filter",
      "building_reliable_trading_systems_tradable_strategies_that_perform",
      "p.104-118",
      "Wait for a one-bar pullback after the 20-day breakout and trade only "
      "with the 70-day trend to cut whipsaws.",
      "both",
      AND(GT(LAG(1, SRC("close")), LAG(1, I("donchian_high", n=20))),
          LT(SRC("close"), LAG(1, SRC("close"))),
          GT(SRC("close"), LAG(70, SRC("close")))),
      AND(LT(LAG(1, SRC("close")), LAG(1, I("donchian_low", n=20))),
          GT(SRC("close"), LAG(1, SRC("close"))),
          LT(SRC("close"), LAG(70, SRC("close")))),
      sl_mode="atr", sl_value=2.0, rr=2.0,
      notes="Setup-then-pullback encoded as yesterday-breakout + today-pullback. "
            "Absolute dollar vol cutoffs dropped (not transferable).")

brief("fit_hourly_1sd_momentum",
      "Hourly 1-SD momentum (10-bar)",
      "building_reliable_trading_systems_tradable_strategies_that_perform",
      "p.47-48",
      "On hourly bars commodities trend: buy closes >=1 SD above the 10-bar "
      "average, sell closes <=1 SD below.",
      "both",
      GTE(SRC("close"), I("bb_upper", n=10, k=1.0)),
      LTE(SRC("close"), I("bb_lower", n=10, k=1.0)),
      sl_mode="atr", sl_value=2.0, rr=2.0,
      notes="BB k=1.0 encodes mean+/-1SD; book exits at next day's close (time "
            "exit not expressible in the rule tree).")

brief("fit_dual_ma_40_80",
      "40/80 dual-MA crossover",
      "building_reliable_trading_systems_tradable_strategies_that_perform",
      "p.54-55",
      "A 40/80 MA pair confirmed the trend best on commodities; cross is the "
      "entry.",
      "both",
      XUP(I("sma", n=40), I("sma", n=80)),
      XDN(I("sma", n=40), I("sma", n=80)),
      sl_mode="atr", sl_value=2.0, rr=2.0,
      notes="MA type not stated (SMA assumed).")

brief("fit_rsi_trend_53_47",
      "RSI used as trend (53/47)",
      "building_reliable_trading_systems_tradable_strategies_that_perform",
      "p.57-63",
      "RSI above a bullish threshold marks upward velocity; long >=53, short "
      "<=47 on the 80-bar RSI.",
      "both",
      GTE(I("rsi", n=80), C(53)),
      LTE(I("rsi", n=80), C(47)),
      sl_mode="atr", sl_value=2.0, rr=2.0,
      notes="Thresholds 53/47 exact; length swept 10-80, 80 used (top-3 entry).")

brief("fit_stddev_breakout_2sd",
      "80-bar 2-SD band breakout",
      "building_reliable_trading_systems_tradable_strategies_that_perform",
      "p.59-63",
      "Breaking a 2-standard-deviation band around the 80-bar average captures "
      "volatility expansion.",
      "both",
      GT(SRC("close"), I("bb_upper", n=80, k=2.0)),
      LT(SRC("close"), I("bb_lower", n=80, k=2.0)),
      sl_mode="atr", sl_value=2.0, rr=2.0,
      notes="BB k=2.0 encodes mean+/-2SD of closes.")

brief("fit_ma50_lookback_filter",
      "50-MA reversal with 110-bar trend filter",
      "building_reliable_trading_systems_tradable_strategies_that_perform",
      "p.17-19",
      "A 50-period MA reversal restricted to the 110-bar look-back trend "
      "direction (book's curve-fitting cautionary template).",
      "both",
      AND(XUP(I("sma", n=50), LAG(1, I("sma", n=50))),
          GT(SRC("close"), LAG(110, SRC("close")))),
      AND(XDN(I("sma", n=50), LAG(1, I("sma", n=50))),
          LT(SRC("close"), LAG(110, SRC("close")))),
      sl_mode="atr", sl_value=2.0, rr=2.0,
      notes="Treated as a template, not validated parameters (book's own caveat).")

brief("fit_fade_donchian_divergence",
      "Fade the 14-day breakout divergence",
      "building_reliable_trading_systems_tradable_strategies_that_perform",
      "p.139-141",
      "A new 14-day extreme that closes back against it had negative momentum "
      "follow-through on commodities; fade it.",
      "both",
      AND(GT(LAG(1, SRC("close")), LAG(1, I("donchian_high", n=14))),
          LT(SRC("close"), LAG(1, SRC("close")))),
      AND(LT(LAG(1, SRC("close")), LAG(1, I("donchian_low", n=14))),
          GT(SRC("close"), LAG(1, SRC("close")))),
      sl_mode="atr", sl_value=2.0, rr=2.0,
      notes="Momentum leg (14-bar ROC divergence) dropped; price setup only.")

brief("fit_gap_fade_open",
      "Overnight gap fade",
      "building_reliable_trading_systems_tradable_strategies_that_perform",
      "p.142-144",
      "Commodity overnight gaps mean-revert; fade a gap beyond the prior "
      "day's extreme.",
      "both",
      LT(SRC("open"), PDL()),
      GT(SRC("open"), PDH()),
      sl_mode="atr", sl_value=2.0, rr=1.0,
      notes="Book exits next open (time exit not expressible); gold gaps are "
            "mainly weekend boundaries.")

brief("fit_stock_donchian_scalp_8d",
      "Stock 8-day Donchian low-break scalp",
      "building_reliable_trading_systems_tradable_strategies_that_perform",
      "p.73-80",
      "Stocks mean-revert: buy weakness at an 8-day low, long-only.",
      "long",
      LT(SRC("close"), I("donchian_low", n=8)),
      None,
      sl_mode="atr", sl_value=2.0, rr=2.0,
      notes="Stock-specific mean-reversion (one-sided, excluded by the "
            "direction gate); time/profit exits not expressible.")

# ===== Master Mind of Day Trading ==========================================
brief("mm_ib_breakout",
      "Initial-balance breakout",
      "master_mind_of_day_trading_how_to_make_money_in_intraday_trading",
      "p.88-106",
      "A decisive break of the first-range high/low on a small/medium range "
      "day extends toward the range-multiple target.",
      "both",
      AND(SESS(1, 23), GT(SRC("high"), I("donchian_high", n=4))),
      AND(SESS(1, 23), LT(SRC("low"), I("donchian_low", n=4))),
      sl_mode="atr", sl_value=1.0, rr=2.0,
      notes="IB = first 4 bars (donchian(4)); true session-anchored IB not a "
            "primitive. IB-size filter engine-level.")

brief("mm_vwap_pullback",
      "VWAP pullback with reversal candle",
      "master_mind_of_day_trading_how_to_make_money_in_intraday_trading",
      "p.97-100",
      "VWAP is the day's point of control; a reversal candle at VWAP resumes "
      "the day's direction.",
      "both",
      AND(SESS(1, 23), CANDLE("engulfing", 1), LTE(SRC("low"), I("vwap")),
          GTE(SRC("close"), I("vwap"))),
      AND(SESS(1, 23), CANDLE("engulfing", -1), GTE(SRC("high"), I("vwap")),
          LTE(SRC("close"), I("vwap"))),
      sl_mode="atr", sl_value=1.0, rr=2.0,
      notes="15-min in book; session VWAP reset 00:00 UTC.")

brief("mm_swing_breakout",
      "Swing-structure breakout (session)",
      "master_mind_of_day_trading_how_to_make_money_in_intraday_trading",
      "p.100-103",
      "With a small/medium IB in place, a close through the last swing "
      "extreme continues the session trend.",
      "both",
      AND(SESS(1, 23), GT(SRC("close"), I("donchian_high", n=4))),
      AND(SESS(1, 23), LT(SRC("close"), I("donchian_low", n=4))),
      sl_mode="atr", sl_value=1.0, rr=2.0,
      notes="Fractal swing pivots not a primitive; donchian(4) close-break "
            "proxy (distinct from mm_ib_breakout's high/low trigger).")

# ===== Pivots, Patterns and Intraday Swing Trades ==========================
brief("pv_fade_prev_day_break",
      "Fade the initial prior-day extreme break",
      "pivots_patterns_and_intraday_swing_trades_derivatives_analysis",
      "p.52-54",
      "Stops cluster beyond yesterday's extreme; the initial break that "
      "reclaims the level fades the stopped-out crowd.",
      "both",
      XUP(SRC("close"), PDL()),
      XDN(SRC("close"), PDH()),
      sl_mode="atr", sl_value=1.0, rr=2.0,
      notes="Reclaim-after-break encoding; floor-pivot numbers not expressible.")

brief("pv_3bar_orb_reversal",
      "Three-bar opening-range reversal",
      "pivots_patterns_and_intraday_swing_trades_derivatives_analysis",
      "p.33-35",
      "First three bars in a tight mini-trend, then a break the other way "
      "beyond the middle bar.",
      "both",
      AND(SESS(13, 15),
          LT(LAG(1, SRC("low")), LAG(2, SRC("low"))),
          LT(LAG(2, SRC("low")), LAG(3, SRC("low"))),
          LT(LAG(1, SRC("high")), LAG(2, SRC("high"))),
          LT(LAG(2, SRC("high")), LAG(3, SRC("high"))),
          GT(LAG(1, SRC("high")), LAG(2, SRC("low"))),
          GT(SRC("close"), LAG(2, SRC("high")))),
      AND(SESS(13, 15),
          GT(LAG(1, SRC("high")), LAG(2, SRC("high"))),
          GT(LAG(2, SRC("high")), LAG(3, SRC("high"))),
          GT(LAG(1, SRC("low")), LAG(2, SRC("low"))),
          GT(LAG(2, SRC("low")), LAG(3, SRC("low"))),
          LT(LAG(1, SRC("low")), LAG(2, SRC("high"))),
          LT(SRC("close"), LAG(2, SRC("low")))),
      sl_mode="atr", sl_value=1.0, rr=2.0,
      notes="1-min book bars; session 13-15 UTC ~ US open (DST-dependent).")

brief("pv_orb_matched_extremes",
      "Matched-extreme opening-range reversal",
      "pivots_patterns_and_intraday_swing_trades_derivatives_analysis",
      "p.38-39",
      "Two bars printing matching extremes at the opening range signal a "
      "failed breakout; enter the opposite end.",
      "both",
      AND(SESS(13, 14), LT(SUB(SRC("low"), LAG(1, SRC("low"))), C(0.1)),
          LT(SUB(LAG(1, SRC("low")), LAG(2, SRC("low"))), C(0.1)),
          GT(SRC("close"), LAG(1, SRC("high")))),
      AND(SESS(13, 14), LT(SUB(SRC("high"), LAG(1, SRC("high"))), C(0.1)),
          LT(SUB(LAG(1, SRC("high")), LAG(2, SRC("high"))), C(0.1)),
          LT(SRC("close"), LAG(1, SRC("low")))),
      sl_mode="atr", sl_value=1.0, rr=2.0,
      notes="Exact-price equality approximated by a $0.10 tolerance.")

brief("pv_orb_pennant_breakout",
      "Opening pennant bracket breakout",
      "pivots_patterns_and_intraday_swing_trades_derivatives_analysis",
      "p.36-37",
      "Early-session compression (inside bar) bracketed by stop orders catches "
      "the opening breakout either way.",
      "both",
      AND(SESS(13, 15), LAG(1, CANDLE("inside")),
          GT(SRC("close"), LAG(1, SRC("high")))),
      AND(SESS(13, 15), LAG(1, CANDLE("inside")),
          LT(SRC("close"), LAG(1, SRC("low")))),
      sl_mode="atr", sl_value=1.0, rr=2.0,
      notes="Pennant geometry approximated by an inside-bar compression bar; "
            "breakout is taken on the bar after the compression.")

brief("pv_kilroy_orb_reclaim",
      "Midday ORB spike-and-reclaim (Kilroy)",
      "pivots_patterns_and_intraday_swing_trades_derivatives_analysis",
      "p.43-45",
      "A midday spike through the far side of the range that closes back "
      "inside is an in-trend re-entry signal.",
      "both",
      AND(SESS(15, 20), LT(SRC("low"), I("donchian_low", n=12)),
          GT(SRC("close"), I("donchian_low", n=12))),
      AND(SESS(15, 20), GT(SRC("high"), I("donchian_high", n=12)),
          LT(SRC("close"), I("donchian_high", n=12))),
      sl_mode="atr", sl_value=1.0, rr=2.0,
      notes="Opening range not a primitive; donchian(12) far-side proxy.")

brief("pv_ema_trampoline_89_200",
      "89/200 EMA trampoline (no-cross pullback)",
      "pivots_patterns_and_intraday_swing_trades_derivatives_analysis",
      "p.112-168",
      "On a trend day, a spike through the 200-EMA that closes back on the "
      "trend side resumes, provided the 89/200 have not crossed.",
      "both",
      AND(GT(I("ema", n=89), I("ema", n=200)),
          LT(DIV(SUB(I("ema", n=89), I("ema", n=200)), SRC("close")), C(0.01)),
          LT(SRC("low"), I("ema", n=200)),
          GT(SRC("close"), I("ema", n=200))),
      AND(LT(I("ema", n=89), I("ema", n=200)),
          LT(DIV(SUB(I("ema", n=200), I("ema", n=89)), SRC("close")), C(0.01)),
          GT(SRC("high"), I("ema", n=200)),
          LT(SRC("close"), I("ema", n=200))),
      sl_mode="atr", sl_value=1.0, rr=2.0,
      notes="Pinch width 1% of close is a declared constant; 1-min book bars.")

brief("pv_pre_breakout_pause",
      "Post-breakout pause bar continuation",
      "pivots_patterns_and_intraday_swing_trades_derivatives_analysis",
      "p.142-145",
      "After a thrust, a single opposite-colour pause bar; entering beyond it "
      "in the thrust direction reduces whipsaw.",
      "both",
      AND(GT(LAG(2, SRC("close")), LAG(3, SRC("close"))),
          LT(LAG(1, SRC("close")), LAG(1, SRC("open"))),
          GT(SRC("close"), LAG(1, SRC("high")))),
      AND(LT(LAG(2, SRC("close")), LAG(3, SRC("close"))),
          GT(LAG(1, SRC("close")), LAG(1, SRC("open"))),
          LT(SRC("close"), LAG(1, SRC("low")))),
      sl_mode="atr", sl_value=1.0, rr=2.0,
      notes="Single-bar pause variant only; multi-bar pause not expressible.")

brief("pv_midday_channel_breakout",
      "Midday channel-contraction breakout",
      "pivots_patterns_and_intraday_swing_trades_derivatives_analysis",
      "p.158-161",
      "Midday congestion (tight range) resolving with a directional break "
      "continues toward the measured move.",
      "both",
      AND(SESS(15, 19), LT(DIV(SUB(I("donchian_high", n=20), I("donchian_low", n=20)),
                            SRC("close")), C(0.005)),
          GT(SRC("close"), I("donchian_high", n=20))),
      AND(SESS(15, 19), LT(DIV(SUB(I("donchian_high", n=20), I("donchian_low", n=20)),
                            SRC("close")), C(0.005)),
          LT(SRC("close"), I("donchian_low", n=20))),
      sl_mode="atr", sl_value=1.0, rr=2.0,
      notes="Channel width threshold 0.5% is a declared constant.")

brief("pv_stoch_split_reversal",
      "Stochastic split momentum reversal",
      "pivots_patterns_and_intraday_swing_trades_derivatives_analysis",
      "p.136-140",
      "A stochastic hook back up after a deep oversold trip while %K recrosses "
      "%D signals the extreme will hold.",
      "both",
      AND(XUP(I("stoch_k", n=14, k=3), I("stoch_d", n=14, k=3, d=7)),
          LT(LAG(1, I("stoch_k", n=14, k=3)), C(20))),
      AND(XDN(I("stoch_k", n=14, k=3), I("stoch_d", n=14, k=3, d=7)),
          GT(LAG(1, I("stoch_k", n=14, k=3)), C(80))),
      sl_mode="atr", sl_value=1.0, rr=2.0,
      notes="Two-timeframe split construction dropped; single-frame K14/D7 hook.")

# ===== Mastering the Trade (John Carter) ===================================
brief("carter_ttm_squeeze",
      "TTM squeeze fire-off",
      "mastering_the_trade_proven_techniques_for_profiting_from_intraday",
      "p.247-251",
      "Bollinger bands contracting inside a volatility channel precede an "
      "expansion; the first close beyond the band in the momentum direction "
      "fires.",
      "both",
      AND(LAG(1, LT(BBW(), C(0.02))), GT(SRC("close"), I("bb_upper", n=20, k=2.0)),
          OR(GT(I("roc", n=12), C(0)),
             GT(I("roc", n=12), LAG(1, I("roc", n=12))))),
      AND(LAG(1, LT(BBW(), C(0.02))), LT(SRC("close"), I("bb_lower", n=20, k=2.0)),
          OR(LT(I("roc", n=12), C(0)),
             LT(I("roc", n=12), LAG(1, I("roc", n=12))))),
      sl_mode="fixed", sl_value=1.5, rr=2.0,
      notes="Keltner channels not a primitive; squeeze proxied by BB width<2% "
            "of close (declared), momentum by roc(12) sign/slope.")

brief("carter_rtm_atr_meanrev",
      "RTM mean-reversion to 13/21 EMA zone",
      "mastering_the_trade_proven_techniques_for_profiting_from_intraday",
      "p.235-238",
      "Price reverts to the 13/21 EMA mean in the direction of the band slope; "
      "enter the pullback to the mean.",
      "both",
      AND(GT(I("ema", n=13), I("ema", n=21)),
          GT(I("ema", n=13), LAG(1, I("ema", n=13))),
          LT(SRC("low"), I("ema", n=13)),
          GT(SRC("close"), I("ema", n=21))),
      AND(LT(I("ema", n=13), I("ema", n=21)),
          LT(I("ema", n=13), LAG(1, I("ema", n=13))),
          GT(SRC("high"), I("ema", n=13)),
          LT(SRC("close"), I("ema", n=21))),
      sl_mode="atr", sl_value=2.0, rr=1.0,
      notes="Author takes ~1 ATR of movement (tight target).")

brief("carter_three_closes",
      "Three consecutive closes momentum",
      "mastering_the_trade_proven_techniques_for_profiting_from_intraday",
      "p.302-305",
      "Three consecutive higher closes flip long; three lower closes flip "
      "short (fully mechanical, any timeframe).",
      "both",
      AND(GT(SRC("close"), LAG(1, SRC("close"))),
          GT(LAG(1, SRC("close")), LAG(2, SRC("close")))),
      AND(LT(SRC("close"), LAG(1, SRC("close"))),
          LT(LAG(1, SRC("close")), LAG(2, SRC("close")))),
      sl_mode="atr", sl_value=2.0, rr=2.0,
      notes="Exit is the opposite three-close signal; no stop in the book.")

brief("carter_propulsion_ema_pullback",
      "8/21 EMA propulsion pullback",
      "mastering_the_trade_proven_techniques_for_profiting_from_intraday",
      "p.373-376",
      "After the 8 EMA crosses the 21 EMA, pullbacks to the 8 EMA with the "
      "trend offer entries on a fixed percent grid.",
      "both",
      AND(GT(I("ema", n=8), I("ema", n=21)), LTE(SRC("low"), I("ema", n=8)),
          GT(SRC("close"), I("ema", n=21))),
      AND(LT(I("ema", n=8), I("ema", n=21)), GTE(SRC("high"), I("ema", n=8)),
          LT(SRC("close"), I("ema", n=21))),
      sl_mode="atr", sl_value=2.0, rr=2.0,
      notes="Percent stop/target (0.5%/1%) engine-level; pullback = EMA8 touch "
            "with close on trend side of EMA21.")

brief("carter_lohp_reversal",
      "HOLP/LOHP reversal off the extreme bar",
      "mastering_the_trade_proven_techniques_for_profiting_from_intraday",
      "p.349-353",
      "In an uptrend making new highs, a close below the recent low (near the "
      "high bar) shortens; the LOHP buys the mirror.",
      "both",
      AND(LT(I("donchian_low", n=20), LAG(10, I("donchian_low", n=20))),
          GT(SRC("close"), I("donchian_high", n=2))),
      AND(GT(I("donchian_high", n=20), LAG(10, I("donchian_high", n=20))),
          LT(SRC("close"), I("donchian_low", n=2))),
      sl_mode="atr", sl_value=1.5, rr=2.0,
      notes="Low-of-high-bar needs argmax state; proxied by recent-new-extreme "
            "context + 2-bar close break.")

brief("carter_brick_reversal",
      "Brick reversal breakout",
      "mastering_the_trade_proven_techniques_for_profiting_from_intraday",
      "p.321-323",
      "After a three-close down brick, a break back above the earlier swing "
      "high joins the mid-day reversal.",
      "both",
      AND(LT(LAG(1, SRC("close")), LAG(2, SRC("close"))),
          LT(LAG(2, SRC("close")), LAG(3, SRC("close"))),
          LT(LAG(3, SRC("close")), LAG(4, SRC("close"))),
          GT(SRC("close"), I("donchian_high", n=11))),
      AND(GT(LAG(1, SRC("close")), LAG(2, SRC("close"))),
          GT(LAG(2, SRC("close")), LAG(3, SRC("close"))),
          GT(LAG(3, SRC("close")), LAG(4, SRC("close"))),
          LT(SRC("close"), I("donchian_low", n=11))),
      sl_mode="atr", sl_value=1.0, rr=2.0,
      notes="Brick line proxied by donchian(11) of the pre-decline swing.")

brief("carter_pivot_pullback",
      "Floor-pivot first-retracement",
      "mastering_the_trade_proven_techniques_for_profiting_from_intraday",
      "p.185-194",
      "After price penetrates the prior-day midpoint pivot, the first "
      "retracement to it continues in the direction of the break.",
      "both",
      AND(SESS(13, 20),
          GT(SRC("close"), DIV(ADD(PDH(), PDL()), C(2))),
          LT(SRC("low"), DIV(ADD(PDH(), PDL()), C(2)))),
      AND(SESS(13, 20),
          LT(SRC("close"), DIV(ADD(PDH(), PDL()), C(2))),
          GT(SRC("high"), DIV(ADD(PDH(), PDL()), C(2)))),
      sl_mode="atr", sl_value=1.0, rr=1.0,
      notes="Prior session close unavailable; prior-day H/L midpoint is the "
            "book's own traded level. Session 13-20 UTC ~ US hours.")

brief("carter_gap_fade",
      "Opening gap fade to prior extreme",
      "mastering_the_trade_proven_techniques_for_profiting_from_intraday",
      "p.172-176",
      "Opening gaps in index futures fill the same day; fade a gap beyond the "
      "prior day's extreme.",
      "both",
      AND(SESS(13, 15), LT(SRC("open"), PDL())),
      AND(SESS(13, 15), GT(SRC("open"), PDH())),
      sl_mode="atr", sl_value=1.0, rr=1.0,
      notes="Prior-session close not a primitive; gap-beyond-prior-extreme is "
            "a stronger condition than the book's 1-pt minimum.")

brief("carter_squeeze_sneak",
      "Squeeze-wave sneak (B and C waves agree)",
      "mastering_the_trade_proven_techniques_for_profiting_from_intraday",
      "p.285-294",
      "When a squeeze begins with the medium and long momentum waves above "
      "zero and rising, scale into longs before the fire-off.",
      "both",
      AND(LT(BBW(), C(0.02)),
          NOT(LAG(1, LT(BBW(), C(0.02)))),
          GT(I("roc", n=15), C(0)),
          GT(I("roc", n=30), C(0)),
          GT(I("roc", n=15), LAG(1, I("roc", n=15))),
          GT(I("roc", n=30), LAG(1, I("roc", n=30)))),
      AND(LT(BBW(), C(0.02)),
          NOT(LAG(1, LT(BBW(), C(0.02)))),
          LT(I("roc", n=15), C(0)),
          LT(I("roc", n=30), C(0)),
          LT(I("roc", n=15), LAG(1, I("roc", n=15))),
          LT(I("roc", n=30), LAG(1, I("roc", n=30)))),
      sl_mode="atr", sl_value=2.0, rr=2.0,
      notes="TTM waves are proprietary; roc(15)/roc(30) sign+slope proxy "
            "(weakest mapping in the set). Scaling-in simplified to first bar.")

# ===== The Wyckoff Methodology in Depth ====================================
brief("wy_spring_shakeout_long",
      "Wyckoff spring / terminal shakeout",
      "the_wyckoff_methodology_in_depth_how_to_trade_financial_markets",
      "p.137-147",
      "A false breakdown below a developed range low that closes back inside "
      "transfers stock to strong hands and precedes markup.",
      "long",
      AND(LT(SRC("low"), I("donchian_low", n=20)),
          GT(SRC("close"), I("donchian_low", n=20)),
          GT(SRC("close"), SRC("open"))),
      None,
      sl_mode="atr", sl_value=1.0, rr=2.0,
      notes="Range definition judgmental; donchian(20) proxy. Low-volume "
            "spring directly tradable; high-volume waits for the test.")

brief("wy_spring_test_long",
      "Wyckoff spring test (no-supply)",
      "the_wyckoff_methodology_in_depth_how_to_trade_financial_markets",
      "p.130-149",
      "After a spring, a low-volume, narrow test that holds above the spring "
      "low confirms the offer is exhausted.",
      "long",
      AND(GT(SRC("low"), I("donchian_low", n=20)),
          LT(SUB(SRC("low"), I("donchian_low", n=20)),
             MUL(I("atr", n=14), C(0.5))),
          LT(SRC("volume"), LAG(1, SRC("volume"))),
          LT(SRC("volume"), LAG(2, SRC("volume")))),
      None,
      sl_mode="atr", sl_value=1.0, rr=2.0,
      notes="Spring-occurred state not expressible; 'test holds near range low "
            "on falling volume' is the proxy. 0.5xATR proximity is declared.")

brief("wy_utad_short",
      "Wyckoff UTAD (upthrust after distribution)",
      "the_wyckoff_methodology_in_depth_how_to_trade_financial_markets",
      "p.150-153",
      "A false breakout above a developed range high that closes back inside "
      "traps breakout buyers and precedes markdown.",
      "short",
      None,
      AND(GT(SRC("high"), I("donchian_high", n=20)),
          LT(SRC("close"), I("donchian_high", n=20)),
          LT(SRC("close"), SRC("open"))),
      sl_mode="atr", sl_value=1.0, rr=2.0,
      notes="Mirror of the spring; range/donchian(20) proxy.")

brief("wy_utad_test_short",
      "Wyckoff UTAD test (no-demand)",
      "the_wyckoff_methodology_in_depth_how_to_trade_financial_markets",
      "p.132-200",
      "After a UTAD, a rally that halts below the UTAD high on reduced range "
      "and volume is the professional short entry.",
      "short",
      None,
      AND(LT(SRC("high"), I("donchian_high", n=20)),
          LT(SUB(I("donchian_high", n=20), SRC("high")),
             MUL(I("atr", n=14), C(0.5))),
          LT(SRC("volume"), LAG(1, SRC("volume"))),
          LT(SRC("volume"), LAG(2, SRC("volume")))),
      sl_mode="atr", sl_value=1.0, rr=2.0,
      notes="UTAD-state tracking judgmental; proximity 0.5xATR declared.")

brief("wy_sos_bar_long",
      "Wyckoff sign-of-strength bar",
      "the_wyckoff_methodology_in_depth_how_to_trade_financial_markets",
      "p.162-209",
      "A wide-range, high-volume bar closing at its highs and above prior "
      "resistance evidences institutional buying.",
      "long",
      AND(GT(RNG(), MUL(I("atr", n=14), C(1.5))), VC(20, 1.5),
          GT(SRC("close"), DIV(ADD(SRC("high"), SRC("low")), C(2))),
          GT(SRC("close"), I("donchian_high", n=20))),
      None,
      sl_mode="atr", sl_value=1.0, rr=2.0,
      notes="Quantified per book's suggestion: 1.5xATR range, 1.5x volume, "
            "close above N-bar high.")

brief("wy_sow_bar_short",
      "Wyckoff sign-of-weakness bar",
      "the_wyckoff_methodology_in_depth_how_to_trade_financial_markets",
      "p.164-220",
      "A wide-range, high-volume bearish bar closing at its lows and below "
      "prior support signals aggressive institutional selling.",
      "short",
      None,
      AND(GT(RNG(), MUL(I("atr", n=14), C(1.5))), VC(20, 1.5),
          LT(SRC("close"), DIV(ADD(SRC("high"), SRC("low")), C(2))),
          LT(SRC("close"), I("donchian_low", n=20))),
      sl_mode="atr", sl_value=1.0, rr=2.0,
      notes="Mirror of the SOS bar; same quantifications.")

brief("wy_buec_pullback_long",
      "Wyckoff BUEC (back-up to edge of creek)",
      "the_wyckoff_methodology_in_depth_how_to_trade_financial_markets",
      "p.167-220",
      "After a decisive break of the range high, a narrow, low-volume pullback "
      "that holds above the range is the favourite low-risk entry.",
      "long",
      AND(GT(LAG(1, SRC("close")), LAG(1, I("donchian_high", n=20))),
          LT(SRC("low"), LAG(1, SRC("close"))),
          GT(SRC("low"), I("donchian_low", n=20)),
          LT(SRC("volume"), LAG(1, SRC("volume"))),
          LT(SRC("volume"), LAG(2, SRC("volume")))),
      None,
      sl_mode="atr", sl_value=1.0, rr=2.0,
      notes="Breakout-state memory approximated by 'yesterday closed above the "
            "prior range high'.")

brief("wy_control_flip",
      "Wyckoff reversal-of-movement (control flip)",
      "the_wyckoff_methodology_in_depth_how_to_trade_financial_markets",
      "p.210-215",
      "When the last significant bar's extreme is reclaimed by an opposite bar, "
      "control has flipped and the movement reverses.",
      "both",
      AND(LT(LAG(1, SRC("close")), LAG(1, SRC("open"))),
          GT(LAG(1, RNG()), MUL(I("atr", n=14), C(1.5))),
          GT(SRC("close"), LAG(1, SRC("high"))),
          GT(SRC("close"), SRC("open"))),
      AND(GT(LAG(1, SRC("close")), LAG(1, SRC("open"))),
          GT(LAG(1, RNG()), MUL(I("atr", n=14), C(1.5))),
          LT(SRC("close"), LAG(1, SRC("low"))),
          LT(SRC("close"), SRC("open"))),
      sl_mode="atr", sl_value=1.0, rr=2.0,
      notes="Last-significant-bar state approximated by previous bar; 1.5xATR "
            "significance declared.")

# ===== Trading the Measured Move ===========================================
brief("mmea_50pct_first_test_long",
      "Measured-move 50% first-test",
      "trading_the_measured_move_a_path_to_trading_success_in_a_world_of",
      "p.34-115",
      "Programs rest at the 50% retracement of the last rally; the first test "
      "of the 50% level in an uptrend is bought.",
      "long",
      AND(GT(SRC("close"), I("ema", n=50)),
          LTE(SRC("low"), ADD(I("donchian_low", n=40),
                             MUL(SUB(I("donchian_high", n=40), I("donchian_low", n=40)),
                                 C(0.5))))),
      None,
      sl_mode="fixed", sl_value=1.2, rr=2.0,
      notes="Fib anchor tracing not expressible; trailing-range 50% proxy; "
            "stop -12 ticks (~$1.20/oz, book /GC).")

brief("mmea_second_test",
      "Measured-move second-test fade",
      "trading_the_measured_move_a_path_to_trading_success_in_a_world_of",
      "p.115-121",
      "Fade the first test, go with the second: a return to the prior test "
      "extreme front-run with a tight stop.",
      "both",
      AND(LTE(SRC("low"), ADD(LAG(1, SRC("low")), MUL(I("atr", n=14), C(0.25)))),
          GT(SRC("close"), LAG(1, SRC("low")))),
      AND(GTE(SRC("high"), SUB(LAG(1, SRC("high")), MUL(I("atr", n=14), C(0.25)))),
          LT(SRC("close"), LAG(1, SRC("high")))),
      sl_mode="fixed", sl_value=0.4, rr=2.0,
      notes="First-test memory needs state; 1-bar test extreme + tight stop "
            "proxy (book front-runs 4 ticks ~$0.40/oz).")

brief("mmea_trend_break_next",
      "Measured-move trend break, enter next MM",
      "trading_the_measured_move_a_path_to_trading_success_in_a_world_of",
      "p.98-121",
      "A break of the opposing measured move confirms the trend change; buy "
      "the first pullback of the new trend.",
      "both",
      XUP(SRC("close"), I("donchian_high", n=20)),
      XDN(SRC("close"), I("donchian_low", n=20)),
      sl_mode="fixed", sl_value=1.2, rr=2.0,
      notes="61.8%-failure MM break proxied by N-bar range break (n=20).")

brief("mmea_618_failure",
      "61.8% measured-move failure reversal",
      "trading_the_measured_move_a_path_to_trading_success_in_a_world_of",
      "p.34-102",
      "A 61.8% retracement breach of the prevailing swing fails the series and "
      "marks the start of the opposite trend.",
      "both",
      GT(SRC("close"), SUB(I("donchian_high", n=40),
                           MUL(SUB(I("donchian_high", n=40), I("donchian_low", n=40)),
                               C(0.382)))),
      LT(SRC("close"), ADD(I("donchian_low", n=40),
                           MUL(SUB(I("donchian_high", n=40), I("donchian_low", n=40)),
                               C(0.382)))),
      sl_mode="fixed", sl_value=1.2, rr=2.0,
      notes="Swing anchors judgmental; 40-bar donchian window proxy.")

# ===== Trading Mastermind (Zebra Learn) ====================================
brief("zlm_engulfing_reversal",
      "Engulfing reversal in counter-trend",
      "trading_mastermind_become_a_trading_expert_from_scratch_by_zebralearn",
      "p.72-74",
      "A candle body that engulfs the prior opposite body in a counter-trend "
      "marks control transfer and reverses.",
      "both",
      AND(CANDLE("engulfing", 1), TREND(-1, 10)),
      AND(CANDLE("engulfing", -1), TREND(1, 10)),
      sl_mode="atr", sl_value=1.0, rr=2.0,
      notes="Prior-trend length (10) is our proxy; engulfing is the literal "
            "event.")

brief("zlm_doji_reversal",
      "Doji reversal after directional move",
      "trading_mastermind_become_a_trading_expert_from_scratch_by_zebralearn",
      "p.63-66",
      "A doji after a directional move signals the controlling side losing "
      "grip; the next bar confirms the reversal.",
      "both",
      AND(CANDLE("doji", 1), TREND(-1, 10)),
      AND(CANDLE("doji", -1), TREND(1, 10)),
      sl_mode="atr", sl_value=1.0, rr=2.0,
      notes="Open-vs-doji-close confirmation happens at fill time; dropped in "
            "the bar-close engine (next-open entry after doji).")

brief("zlm_harami_reversal",
      "Harami (inside) reversal",
      "trading_mastermind_become_a_trading_expert_from_scratch_by_zebralearn",
      "p.79-81",
      "A small opposite candle contained in a large candle's body shows "
      "stalling; a reversal follows.",
      "both",
      AND(CANDLE("inside", 1), LT(LAG(1, SRC("close")), LAG(1, SRC("open"))),
          TREND(-1, 10)),
      AND(CANDLE("inside", -1), GT(LAG(1, SRC("close")), LAG(1, SRC("open"))),
          TREND(1, 10)),
      sl_mode="atr", sl_value=1.0, rr=2.0,
      notes="DSL inside = range containment (book uses body containment).")

brief("zlm_dark_cloud_piercing",
      "Dark-cloud / piercing reversal",
      "trading_mastermind_become_a_trading_expert_from_scratch_by_zebralearn",
      "p.84-85",
      "A candle opening beyond the prior body but closing back inside it "
      "reverses the trend (dark cloud / piercing).",
      "both",
      AND(LT(SRC("open"), LAG(1, SRC("close"))),
          GT(SRC("close"), LAG(1, SRC("open"))),
          LT(SRC("close"), LAG(1, SRC("close"))),
          GT(SRC("close"), SRC("open")), TREND(-1, 10)),
      AND(GT(SRC("open"), LAG(1, SRC("close"))),
          LT(SRC("close"), LAG(1, SRC("close"))),
          GT(SRC("close"), LAG(1, SRC("open"))),
          LT(SRC("close"), SRC("open")), TREND(1, 10)),
      sl_mode="atr", sl_value=1.0, rr=2.0,
      notes="Prior-body containment rebuilt from open/close arithmetic.")

brief("zlm_ema_cross_adx",
      "9/18 EMA cross with ADX>25 filter",
      "trading_mastermind_become_a_trading_expert_from_scratch_by_zebralearn",
      "p.121-175",
      "Short/long EMA crossovers in trendy markets; ADX>25 removes the "
      "sideways whipsaw.",
      "both",
      AND(XUP(I("ema", n=9), I("ema", n=18)), GT(I("adx", n=14), C(25))),
      AND(XDN(I("ema", n=9), I("ema", n=18)), GT(I("adx", n=14), C(25))),
      sl_mode="atr", sl_value=2.0, rr=2.0,
      notes="9/18 EMA and ADX>25 literal; ADX period 14 assumed.")

brief("zlm_macd_signal_cross",
      "MACD signal-line cross",
      "trading_mastermind_become_a_trading_expert_from_scratch_by_zebralearn",
      "p.204-208",
      "The MACD line crossing its 9-period signal line generates buy/sell "
      "signals.",
      "both",
      XUP(I("macd", fast=12, slow=26, signal=9), I("macd_signal", fast=12, slow=26, signal=9)),
      XDN(I("macd", fast=12, slow=26, signal=9), I("macd_signal", fast=12, slow=26, signal=9)),
      sl_mode="atr", sl_value=2.0, rr=2.0,
      notes="12/26/9 literal; book notes many false crosses (pair with a gate).")

brief("zlm_bb_fade_rsi",
      "Bollinger band fade with RSI confirmation",
      "trading_mastermind_become_a_trading_expert_from_scratch_by_zebralearn",
      "p.170-184",
      "Price closing outside a Bollinger band reverts to the mean; RSI "
      "oversold/overbought confirms the fade.",
      "both",
      AND(LT(SRC("close"), I("bb_lower", n=20, k=2.0)), LT(I("rsi", n=14), C(30))),
      AND(GT(SRC("close"), I("bb_upper", n=20, k=2.0)), GT(I("rsi", n=14), C(70))),
      sl_mode="atr", sl_value=1.5, rr=2.0,
      notes="Band parameters 20/2.0 assumed (book never fixes them).")

brief("zlm_pattern_breakout_volume",
      "Chart-pattern breakout with volume",
      "trading_mastermind_become_a_trading_expert_from_scratch_by_zebralearn",
      "p.216-249",
      "All chart patterns trade the same: wait for the boundary breakout, "
      "heavy volume strengthens conviction.",
      "both",
      AND(XUP(SRC("close"), I("donchian_high", n=20)), VC(20, 1.5)),
      AND(XDN(SRC("close"), I("donchian_low", n=20)), VC(20, 1.5)),
      sl_mode="atr", sl_value=2.0, rr=2.0,
      notes="Pattern detection is chart-reading; N-bar range breakout + volume "
            "is the expressible core.")

# ===== Scalping - Top 5 Strategies =========================================
brief("scal_ema8_34_momentum",
      "8/34 EMA momentum re-cross",
      "scalping_trading_top_5_strategies_making_money_with_the_ultimate",
      "p.32-35",
      "Hourly 8/34 EMA alignment with a lower-timeframe re-cross of the 8 EMA "
      "times the strongest intraday leg.",
      "both",
      AND(GT(I("ema", n=8), I("ema", n=34)), GT(SRC("close"), I("ema", n=34)),
          XUP(SRC("close"), I("ema", n=8))),
      AND(LT(I("ema", n=8), I("ema", n=34)), LT(SRC("close"), I("ema", n=34)),
          XDN(SRC("close"), I("ema", n=8))),
      sl_mode="atr", sl_value=1.0, rr=2.0,
      notes="H1 context + M5 trigger collapsed onto one timeframe.")

brief("scal_ema50_100_stoch",
      "50/100 EMA trend with stochastic 20/80 reset",
      "scalping_trading_top_5_strategies_making_money_with_the_ultimate",
      "p.11-15",
      "Trade only with the 50/100 EMA alignment; a fast stochastic leaving "
      "oversold/overbought resets the pullback entry.",
      "both",
      AND(GT(I("ema", n=50), I("ema", n=100)), XUP(I("stoch_k", n=5, k=3), C(20))),
      AND(LT(I("ema", n=50), I("ema", n=100)), XDN(I("stoch_k", n=5, k=3), C(80))),
      sl_mode="atr", sl_value=1.0, rr=1.0,
      notes="Stochastic (5,3,3) literal; 'price close to EMAs' proximity "
            "dropped (not expressible).")

brief("scal_macd_stoch_pullback",
      "MACD histogram dip + stochastic reset",
      "scalping_trading_top_5_strategies_making_money_with_the_ultimate",
      "p.26-30",
      "In a trend the MACD histogram dips toward zero for ~one bar and turns "
      "while stochastic resets to the opposite extreme.",
      "both",
      AND(GT(MACD_HIST(), C(0)), GT(MACD_HIST(), LAG(1, MACD_HIST())),
          LT(LAG(1, MACD_HIST()), LAG(2, MACD_HIST())),
          XUP(I("stoch_k", n=14, k=3), I("stoch_d", n=14, k=3, d=3)),
          LT(LAG(1, I("stoch_k", n=14, k=3)), C(25))),
      AND(LT(MACD_HIST(), C(0)), LT(MACD_HIST(), LAG(1, MACD_HIST())),
          GT(LAG(1, MACD_HIST()), LAG(2, MACD_HIST())),
          XDN(I("stoch_k", n=14, k=3), I("stoch_d", n=14, k=3, d=3)),
          GT(LAG(1, I("stoch_k", n=14, k=3)), C(75))),
      sl_mode="atr", sl_value=1.0, rr=2.0,
      notes="MACD 12/26/9 and stochastic 14/3,3 assumed (book charts).")

brief("scal_bb_fade_retrace",
      "Bollinger band touch retrace (range)",
      "scalping_trading_top_5_strategies_making_money_with_the_ultimate",
      "p.17-22",
      "In a range, a bar touching a Bollinger extreme that closes back inside "
      "fades toward the mean.",
      "both",
      AND(LTE(LAG(1, SRC("low")), I("bb_lower", n=20, k=2.0)),
          GT(SRC("close"), I("bb_lower", n=20, k=2.0))),
      AND(GTE(LAG(1, SRC("high")), I("bb_upper", n=20, k=2.0)),
          LT(SRC("close"), I("bb_upper", n=20, k=2.0))),
      sl_mode="atr", sl_value=0.5, rr=1.0,
      notes="Range-bound precondition not parameterised; 20/2 assumed; half-"
            "bandwidth stop.")

# ===== The 5 Secrets to Highly Profitable Swing Trading (Ivanov) ===========
brief("ivan_perfect_breakout_long",
      "Perfect breakout: 2% thrust to a 10-day high",
      "the_5_secrets_to_highly_profitable_swing_trading_by_ivaylo_ivanov",
      "p.7-31",
      "After a tight consolidation in an uptrend, a >2% day to a new 10-day "
      "high on rising volume starts a momentum leg.",
      "long",
      AND(GT(SRC("close"), I("sma", n=5)),
          GT(I("sma", n=5), I("sma", n=20)),
          GT(SRC("close"), I("donchian_high", n=10)),
          GT(I("roc", n=1), C(0.02)),
          GT(DIV(SUB(SRC("close"), SRC("open")), SRC("open")), C(0.02)),
          VC(50, 1.0)),
      None,
      sl_mode="atr", sl_value=1.0, rr=2.0,
      notes="Equity screening dropped; 'previous uptrend/consolidation' "
            "qualitative; one-sided (direction gate excludes).")

brief("ivan_bearish_short_screen",
      "Bearish momentum short screen",
      "the_5_secrets_to_highly_profitable_swing_trading_by_ivaylo_ivanov",
      "p.24-25",
      "Below a declining MA stack, a sharp down day to a new 5-day low (not "
      "three straight down) continues lower.",
      "short",
      None,
      AND(LT(I("sma", n=20), I("sma", n=50)), LT(I("sma", n=5), I("sma", n=20)),
          LT(SRC("close"), I("sma", n=5)),
          LT(DIV(SUB(SRC("close"), SRC("open")), SRC("open")), C(-0.02)),
          LT(SRC("close"), I("donchian_low", n=5)),
          NOT(AND(LT(SRC("close"), LAG(1, SRC("close"))),
                  LT(LAG(1, SRC("close")), LAG(2, SRC("close"))),
                  LT(LAG(2, SRC("close")), LAG(3, SRC("close"))))),
          GTE(I("roc", n=5), C(-0.10))),
      sl_mode="atr", sl_value=1.0, rr=2.0,
      notes="Cross-instrument market-context plus dropped; one-sided (gate "
            "excludes).")


# ---------------------------------------------------------------------------
def build(save: bool = True, dry_run: bool = False) -> list:
    briefs = []
    errors = []
    for d in B:
        book = d["book"]
        pages = d["pages"]
        cites = [f"{d['title']} <{book}.txt> {pages}"]
        try:
            b = StrategyBrief(
                name=d["name"], title=d["title"], premise=d["premise"],
                edge_hypothesis=d["premise"], regime=book.replace("_", " ")[:40],
                direction=d["direction"],
                entry_long=d["entry_long"], entry_short=d["entry_short"],
                sl_mode=d["sl_mode"], sl_value=d["sl_value"], rr=d["rr"],
                citations=cites,
                rule_citations={"entry_long": [0], "entry_short": [0]},
                derived=True, source_book=book, notes=d["notes"],
            )
            briefs.append(b)
        except Exception as exc:  # noqa: BLE001
            errors.append((d["name"], str(exc)))
    print(f"built {len(briefs)} briefs; {len(errors)} invalid")
    for name, err in errors:
        print(f"  INVALID {name}: {err[:200]}")
    if errors:
        raise SystemExit(1)
    if save and not dry_run:
        out = save_briefs(briefs, paths.BRIEFS)
        print(f"wrote {len(out)} brief files to {paths.BRIEFS}")
        manifest = [{"name": b.name, "fingerprint": b.fingerprint(),
                     "source_book": b.source_book, "citations": b.citations,
                     "direction": b.direction, "premise": b.premise}
                    for b in briefs]
        mp = paths.EVIDENCE / "books2_briefs_manifest.json"
        mp.write_text(json.dumps(manifest, indent=2))
        print(f"wrote manifest {mp}")
    return briefs


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    build(save=not args.dry_run, dry_run=args.dry_run)
