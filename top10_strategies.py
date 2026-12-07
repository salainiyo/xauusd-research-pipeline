#!/usr/bin/env python3
"""
Top 10 Strategies from Prop-Firm Ranking
=========================================
These are the winning strategies from the per-firm/program evaluation.
Each strategy is a callable that takes a DataFrame with OHLCV columns
and returns (signal, atr) arrays.

Usage:
    from top10_strategies import zl_pinbar_range_reversal_3e53907c
    sig, atr = zl_pinbar_range_reversal_3e53907c(df)
"""

from __future__ import annotations

import strategy_dsl as _dsl


# =============================================================================
# 1. zl_pinbar_range_reversal_3e53907c — WINS 4 PROGRAMS
#    FTMO instant, AquaFunded instant_pro/standard, E8 One
# =============================================================================
def zl_pinbar_range_reversal_3e53907c(df):
    """Pin bar at range extreme, with-trend.
    Long: bullish pin + 50-bar uptrend + low within 0.25×ATR of 20-bar Donchian low
    Short: bearish pin + 50-bar downtrend + high within 0.25×ATR of 20-bar Donchian high
    Source: 51 Trading Strategies by Zebra Learn, p.399-404
    Wins: FTMO instant, AquaFunded instant_pro, AquaFunded instant_standard, E8 One
    """
    return _dsl.build(
        df,
        {'args': [{'dir': 1, 'op': 'candle', 'pattern': 'pin'},
                  {'dir': 1, 'n': 50, 'op': 'trend'},
                  {'a': {'a': {'src': 'low'},
                        'b': {'n': 20, 'name': 'donchian_low', 'op': 'ind'},
                        'op': 'sub'},
                    'b': {'a': {'n': 14, 'name': 'atr', 'op': 'ind'}, 'b': {'const': 0.25}, 'op': 'mul'},
                    'op': 'lt'}],
         'op': 'and'},
        {'args': [{'dir': -1, 'op': 'candle', 'pattern': 'pin'},
                  {'dir': -1, 'n': 50, 'op': 'trend'},
                  {'a': {'a': {'n': 20, 'name': 'donchian_high', 'op': 'ind'},
                        'b': {'src': 'high'},
                        'op': 'sub'},
                    'b': {'a': {'n': 14, 'name': 'atr', 'op': 'ind'}, 'b': {'const': 0.25}, 'op': 'mul'},
                    'op': 'lt'}],
         'op': 'and'},
    )


# =============================================================================
# 2. r_schabacker_technical_analysis_and_stoc_trend_0_00aa1e99 — WINS 3 PROGRAMS
#    AquaFunded 1step_pro, E8 Pro, E8 Classic
# =============================================================================
def r_schabacker_technical_analysis_and_stoc_trend_0_00aa1e99(df):
    """Strong trend filter: close > 30-EMA & 250-EMA (long) / close < 30 & 250-EMA (short)
    Source: R Schabacker Technical Analysis and Stock Market Profits
    Wins: AquaFunded 1step_pro, E8 Pro, E8 Classic
    """
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 30, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'},
                  {'a': {'src': 'close'}, 'b': {'n': 250, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'}],
         'op': 'and'},
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 30, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'},
                  {'a': {'src': 'close'}, 'b': {'n': 250, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'}],
         'op': 'and'},
    )


# =============================================================================
# 3. pw_gartley_trend_retest_363b7674 — WINS 4 PROGRAMS
#    FT+ 1step_express/2step_classic, FTMO 1step, FundedNext Stellar Lite
# =============================================================================
def pw_gartley_trend_retest_363b7674(df):
    """Gartley 222 with-trend retest.
    Long: 50-bar uptrend + pullback to 20-EMA + bullish engulfing/pin
    Short: 50-bar downtrend + rally to 20-EMA + bearish engulfing/pin
    Source: Trade What You See by Larry Pesavento, p.71-78
    Wins: FT+ 1step_express, FT+ 2step_classic, FTMO 1step, FundedNext Stellar Lite
    """
    return _dsl.build(
        df,
        {'args': [{'dir': 1, 'n': 50, 'op': 'trend'},
                  {'a': {'a': {'src': 'low'}, 'n': 1, 'op': 'lag'},
                   'b': {'n': 20, 'name': 'ema', 'op': 'ind'},
                   'op': 'lt'},
                  {'args': [{'dir': 1, 'op': 'candle', 'pattern': 'engulfing'},
                            {'dir': 1, 'op': 'candle', 'pattern': 'pin'}],
                   'op': 'or'}],
         'op': 'and'},
        {'args': [{'dir': -1, 'n': 50, 'op': 'trend'},
                  {'a': {'a': {'src': 'high'}, 'n': 1, 'op': 'lag'},
                   'b': {'n': 20, 'name': 'ema', 'op': 'ind'},
                   'op': 'gte'},
                  {'args': [{'dir': -1, 'op': 'candle', 'pattern': 'engulfing'},
                            {'dir': -1, 'op': 'candle', 'pattern': 'pin'}],
                   'op': 'or'}],
         'op': 'and'},
    )


# =============================================================================
# 4. pw_trend_day_pullback_d3e69234 — WINS 2 PROGRAMS
#    FundedNext Stellar Lite, AquaFunded 1step_standard
# =============================================================================
def pw_trend_day_pullback_d3e69234(df):
    """Trend-day shallow pullback continuation.
    Long: 24-bar uptrend + volume_ratio > 1.3 + bullish pin/engulfing
    Short: 24-bar downtrend + volume_ratio > 1.3 + bearish pin/engulfing
    Source: Trade What You See by Larry Pesavento
    Wins: FundedNext Stellar Lite, AquaFunded 1step_standard
    """
    return _dsl.build(
        df,
        {'args': [{'dir': 1, 'n': 24, 'op': 'trend'},
                  {'a': {'n': 14, 'name': 'vol_ratio', 'op': 'ind'}, 'b': {'const': 1.3}, 'op': 'gt'},
                  {'args': [{'dir': 1, 'op': 'candle', 'pattern': 'pin'},
                            {'dir': 1, 'op': 'candle', 'pattern': 'engulfing'}],
                   'op': 'or'}],
         'op': 'and'},
        {'args': [{'dir': -1, 'n': 24, 'op': 'trend'},
                  {'a': {'n': 14, 'name': 'vol_ratio', 'op': 'ind'}, 'b': {'const': 1.3}, 'op': 'gt'},
                  {'args': [{'dir': -1, 'op': 'candle', 'pattern': 'pin'},
                            {'dir': -1, 'op': 'candle', 'pattern': 'engulfing'}],
                   'op': 'or'}],
         'op': 'and'},
    )


# =============================================================================
# 5. john_burford_tramline_trading_a_practica_fvg_0_7c060ee5 — WINS 2 PROGRAMS
#    E8 Pro, AquaFunded 1step_standard
# =============================================================================
def john_burford_tramline_trading_a_practica_fvg_0_7c060ee5(df):
    """FVG breakout at Donchian extremes.
    Long: close > 55-bar Donchian high + bullish FVG
    Short: close < 55-bar Donchian low + bearish FVG
    Source: John Burford Tramline Trading — FVG
    Wins: E8 Pro, AquaFunded 1step_standard
    """
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'},
                   'b': {'n': 55, 'name': 'donchian_high', 'op': 'ind'},
                   'op': 'gt'},
                  {'dir': 1, 'op': 'fvg'}],
         'op': 'and'},
        {'args': [{'a': {'src': 'close'},
                   'b': {'n': 55, 'name': 'donchian_low', 'op': 'ind'},
                   'op': 'lt'},
                  {'dir': -1, 'op': 'fvg'}],
         'op': 'and'},
    )


# =============================================================================
# 6. john_burford_tramline_trading_a_practica_momentu_99869f35 — WINS 1 PROGRAM
#    E8 Pro
# =============================================================================
def john_burford_tramline_trading_a_practica_momentu_99869f35(df):
    """Momentum + EMA filter.
    Long: 10-bar ROC > 0 + close > 21-EMA
    Short: 10-bar ROC < 0 + close < 21-EMA
    Source: John Burford Tramline Trading — momentum
    Wins: E8 Pro
    """
    return _dsl.build(
        df,
        {'args': [{'a': {'n': 10, 'name': 'roc', 'op': 'ind'}, 'b': {'const': 0}, 'op': 'gt'},
                  {'a': {'src': 'close'}, 'b': {'n': 21, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'}],
         'op': 'and'},
        {'args': [{'a': {'n': 10, 'name': 'roc', 'op': 'ind'}, 'b': {'const': 0}, 'op': 'lt'},
                  {'a': {'src': 'close'}, 'b': {'n': 21, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'}],
         'op': 'and'},
    )


# =============================================================================
# 7. pv_3bar_orb_reversal_7a1c1f89 — WINS 6 PROGRAMS
#    E8 Classic, Aqua 2step/1step/2step_pro, FTMO 2-step, CTI 1step/2step
# =============================================================================
def pv_3bar_orb_reversal_7a1c1f89(df):
    """Three-bar opening-range reversal (13:00-15:00 session).
    Long: 3-bar compression (lower lows + higher highs) then breakout above 2-bar high
    Short: 3-bar compression then breakdown below 2-bar low
    Source: Pivots, Patterns & Intraday Swing Trades, p.33-35
    Wins: E8 Classic, Aqua 2step/1step/2step_pro, FTMO 2-step, CTI 1step/2step
    """
    return _dsl.build(
        df,
        {'args': [{'end': 15, 'op': 'session', 'start': 13},
                  {'a': {'a': {'src': 'low'}, 'n': 1, 'op': 'lag'},
                   'b': {'a': {'src': 'low'}, 'n': 2, 'op': 'lag'},
                   'op': 'lt'},
                  {'a': {'a': {'src': 'low'}, 'n': 2, 'op': 'lag'},
                   'b': {'a': {'src': 'low'}, 'n': 3, 'op': 'lag'},
                   'op': 'lt'},
                  {'a': {'a': {'src': 'high'}, 'n': 1, 'op': 'lag'},
                   'b': {'a': {'src': 'high'}, 'n': 2, 'op': 'lag'},
                   'op': 'lt'},
                  {'a': {'a': {'src': 'high'}, 'n': 2, 'op': 'lag'},
                   'b': {'a': {'src': 'high'}, 'n': 3, 'op': 'lag'},
                   'op': 'lt'},
                  {'a': {'a': {'src': 'high'}, 'n': 1, 'op': 'lag'},
                   'b': {'a': {'src': 'low'}, 'n': 2, 'op': 'lag'},
                   'op': 'gt'},
                  {'a': {'src': 'close'},
                   'b': {'a': {'src': 'high'}, 'n': 2, 'op': 'lag'},
                   'op': 'gt'}],
         'op': 'and'},
        {'args': [{'end': 15, 'op': 'session', 'start': 13},
                  {'a': {'a': {'src': 'high'}, 'n': 1, 'op': 'lag'},
                   'b': {'a': {'src': 'high'}, 'n': 2, 'op': 'lag'},
                   'op': 'gt'},
                  {'a': {'a': {'src': 'high'}, 'n': 2, 'op': 'lag'},
                   'b': {'a': {'src': 'high'}, 'n': 3, 'op': 'lag'},
                   'op': 'gt'},
                  {'a': {'a': {'src': 'low'}, 'n': 1, 'op': 'lag'},
                   'b': {'a': {'src': 'low'}, 'n': 2, 'op': 'lag'},
                   'op': 'gt'},
                  {'a': {'a': {'src': 'low'}, 'n': 2, 'op': 'lag'},
                   'b': {'a': {'src': 'low'}, 'n': 3, 'op': 'lag'},
                   'op': 'gt'},
                  {'a': {'a': {'src': 'low'}, 'n': 1, 'op': 'lag'},
                   'b': {'a': {'src': 'high'}, 'n': 2, 'op': 'lag'},
                   'op': 'lt'},
                  {'a': {'src': 'close'},
                   'b': {'a': {'src': 'low'}, 'n': 2, 'op': 'lag'},
                   'op': 'lt'}],
         'op': 'and'},
    )


# =============================================================================
# 8. pv_orb_pennant_breakout_e81fa773 — WINS 1 PROGRAM
#    FundedNext Stellar Lite
# =============================================================================
def pv_orb_pennant_breakout_e81fa773(df):
    """Opening pennant bracket breakout (13:00-15:00).
    Long: inside bar (pennant) then breakout above inside bar high
    Short: inside bar then breakdown below inside bar low
    Source: Pivots, Patterns & Intraday Swing Trades, p.36-37
    Wins: FundedNext Stellar Lite
    """
    return _dsl.build(
        df,
        {'args': [{'end': 15, 'op': 'session', 'start': 13},
                  {'a': {'dir': 0, 'op': 'candle', 'pattern': 'inside'}, 'n': 1, 'op': 'lag'},
                  {'a': {'src': 'close'},
                   'b': {'a': {'src': 'high'}, 'n': 1, 'op': 'lag'},
                   'op': 'gt'}],
         'op': 'and'},
        {'args': [{'end': 15, 'op': 'session', 'start': 13},
                  {'a': {'dir': 0, 'op': 'candle', 'pattern': 'inside'}, 'n': 1, 'op': 'lag'},
                  {'a': {'src': 'close'}, 'b': {'a': {'src': 'low'}, 'n': 1, 'op': 'lag'}, 'op': 'lt'}],
         'op': 'and'},
    )


# =============================================================================
# 9. trading_price_action_trends_technical_an_mean_re_b4f33a69 — WINS 1 PROGRAM
#    AquaFunded 2step_standard
# =============================================================================
def trading_price_action_trends_technical_an_mean_re_b4f33a69(df):
    """Mean reversion at extremes within trend.
    Long: 2-period RSI < 10 + close > 100-EMA (oversold in uptrend)
    Short: 2-period RSI > 90 + close < 100-EMA (overbought in downtrend)
    Source: Trading Price Action Trends by Al Brooks
    Wins: AquaFunded 2step_standard
    """
    return _dsl.build(
        df,
        {'args': [{'a': {'n': 2, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 10.0}, 'op': 'lt'},
                  {'a': {'src': 'close'}, 'b': {'n': 100, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'}],
         'op': 'and'},
        {'args': [{'a': {'n': 2, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 90.0}, 'op': 'gt'},
                  {'a': {'src': 'close'}, 'b': {'n': 100, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'}],
         'op': 'and'},
    )


# =============================================================================
# 10. pv_orb_pennant_breakout_e81fa773 — WINS 1 PROGRAM (tied)
#     FundedNext Stellar Lite
# =============================================================================
def pv_orb_pennant_breakout_e81fa773(df):
    """Opening pennant bracket breakout (13:00-15:00).
    Long: inside bar (pennant) then breakout above inside bar high
    Short: inside bar then breakdown below inside bar low
    Source: Pivots, Patterns & Intraday Swing Trades, p.36-37
    Wins: FundedNext Stellar Lite (tied)
    """
    return _dsl.build(
        df,
        {'args': [{'end': 15, 'op': 'session', 'start': 13},
                  {'a': {'dir': 0, 'op': 'candle', 'pattern': 'inside'}, 'n': 1, 'op': 'lag'},
                  {'a': {'src': 'close'},
                   'b': {'a': {'src': 'high'}, 'n': 1, 'op': 'lag'},
                   'op': 'gt'}],
         'op': 'and'},
        {'args': [{'end': 15, 'op': 'session', 'start': 13},
                  {'a': {'dir': 0, 'op': 'candle', 'pattern': 'inside'}, 'n': 1, 'op': 'lag'},
                  {'a': {'src': 'close'}, 'b': {'a': {'src': 'low'}, 'n': 1, 'op': 'lag'}, 'op': 'lt'}],
         'op': 'and'},
    )


# =============================================================================
# Registry for easy access
# =============================================================================
TOP10_STRATEGIES = {
    "zl_pinbar_range_reversal_3e53907c": zl_pinbar_range_reversal_3e53907c,
    "r_schabacker_technical_analysis_and_stoc_trend_0_00aa1e99": r_schabacker_technical_analysis_and_stoc_trend_0_00aa1e99,
    "pw_gartley_trend_retest_363b7674": pw_gartley_trend_retest_363b7674,
    "pw_trend_day_pullback_d3e69234": pw_trend_day_pullback_d3e69234,
    "john_burford_tramline_trading_a_practica_fvg_0_7c060ee5": john_burford_tramline_trading_a_practica_fvg_0_7c060ee5,
    "john_burford_tramline_trading_a_practica_momentu_99869f35": john_burford_tramline_trading_a_practica_momentu_99869f35,
    "pv_3bar_orb_reversal_7a1c1f89": pv_3bar_orb_reversal_7a1c1f89,
    "pv_orb_pennant_breakout_e81fa773": pv_orb_pennant_breakout_e81fa773,
    "trading_price_action_trends_technical_an_mean_re_b4f33a69": trading_price_action_trends_technical_an_mean_re_b4f33a69,
    "pv_orb_pennant_breakout_e81fa773": pv_orb_pennant_breakout_e81fa773,
}


def get_strategy(name: str):
    """Get strategy function by name."""
    return TOP10_STRATEGIES.get(name)


def list_strategies():
    """List all available strategies with descriptions."""
    descriptions = {
        "zl_pinbar_range_reversal_3e53907c": "Pin bar at range extreme (wins 4: FTMO instant, Aqua instant_pro/standard, E8 One)",
        "r_schabacker_technical_analysis_and_stoc_trend_0_00aa1e99": "Strong trend filter (wins 3: Aqua 1step_pro, E8 Pro/Classic)",
        "pw_gartley_trend_retest_363b7674": "Gartley 222 retest (wins 4: FT+ 1step/2step, FTMO 1step, FundedNext)",
        "pw_trend_day_pullback_d3e69234": "Trend-day pullback (wins 2: FundedNext, Aqua 1step_standard)",
        "john_burford_tramline_trading_a_practica_fvg_0_7c060ee5": "FVG breakout at Donchian (wins 2: E8 Pro, Aqua 1step)",
        "john_burford_tramline_trading_a_practica_momentu_99869f35": "ROC + EMA momentum (wins 1: E8 Pro)",
        "pv_3bar_orb_reversal_7a1c1f89": "3-bar ORB reversal (wins 6: E8 Classic, Aqua 2/1/2step, FTMO 2-step, CTI)",
        "pv_orb_pennant_breakout_e81fa773": "ORB pennant breakout (wins 1: FundedNext Stellar Lite)",
        "trading_price_action_trends_technical_an_mean_re_b4f33a69": "RSI mean reversion (wins 1: Aqua 2step_standard)",
        "pv_orb_pennant_breakout_e81fa773": "ORB pennant breakout (wins 1: FundedNext Stellar Lite - tied)",
    }
    for name, desc in descriptions.items():
        print(f"  {name}: {desc}")


if __name__ == "__main__":
    print("Top 10 Strategies from Prop-Firm Ranking")
    print("=" * 60)
    list_strategies()