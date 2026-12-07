"""Auto-generated strategy module (see knowledge/compiler.py).

Do not edit by hand: regenerate from knowledge/generated_registry.json.
"""

from __future__ import annotations

import pandas as pd  # noqa: F401

import strategy_dsl as _dsl  # noqa: F401

def strategy_gen_5_6172245617876665752_breakout_0_396b9c32(df):
    """Generated from '5_6172245617876665752 — breakout'. derived=True.
    Citations: 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.300; 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.201; 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.292"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'},
           'b': {'n': 40, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'gt'},
          {'mult': 1.4, 'n': 20, 'op': 'volume_confirm'}],
 'op': 'and'},
        {'a': {'src': 'close'}, 'b': {'n': 40, 'name': 'donchian_low', 'op': 'ind'}, 'op': 'lt'},
    )


def strategy_gen_5_6172245617876665752_candlestick_0_5ff58076(df):
    """Generated from '5_6172245617876665752 — candlestick'. derived=True.
    Citations: 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.294; 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.272; 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.274"""
    return _dsl.build(
        df,
        {'args': [{'dir': 1, 'op': 'candle', 'pattern': 'engulfing'},
          {'dir': 1, 'n': 200, 'op': 'trend'}],
 'op': 'and'},
        {'args': [{'dir': -1, 'op': 'candle', 'pattern': 'engulfing'},
          {'dir': -1, 'n': 200, 'op': 'trend'}],
 'op': 'and'},
    )


def strategy_gen_5_6172245617876665752_fvg_0_37e605f9(df):
    """Generated from '5_6172245617876665752 — fvg'. derived=True.
    Citations: 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.254; 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.253; 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.61"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'},
           'b': {'n': 40, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'gt'},
          {'dir': 1, 'op': 'fvg'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'},
           'b': {'n': 40, 'name': 'donchian_low', 'op': 'ind'},
           'op': 'lt'},
          {'dir': -1, 'op': 'fvg'}],
 'op': 'and'},
    )


def strategy_gen_5_6172245617876665752_gap_continuation_0_cd0d7be6(df):
    """Generated from '5_6172245617876665752 — gap_continuation'. derived=True.
    Citations: 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.325; 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.118; 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.215"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'open'},
           'b': {'a': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
                 'b': {'const': 1.002},
                 'op': 'mul'},
           'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'gt'},
          {'a': {'src': 'close'},
           'b': {'a': {'src': 'high'}, 'n': 1, 'op': 'lag'},
           'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'open'},
           'b': {'a': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
                 'b': {'const': 0.998},
                 'op': 'mul'},
           'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'a': {'src': 'low'}, 'n': 1, 'op': 'lag'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_5_6172245617876665752_inside_bar_breakout_0_91b1f6f7(df):
    """Generated from '5_6172245617876665752 — inside_bar_breakout'. derived=True.
    Citations: 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.325; 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.118; 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.215"""
    return _dsl.build(
        df,
        {'args': [{'a': {'op': 'candle', 'pattern': 'inside'}, 'n': 1, 'op': 'lag'},
          {'a': {'src': 'close'},
           'b': {'a': {'src': 'high'}, 'n': 1, 'op': 'lag'},
           'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'op': 'candle', 'pattern': 'inside'}, 'n': 1, 'op': 'lag'},
          {'a': {'src': 'close'}, 'b': {'a': {'src': 'low'}, 'n': 1, 'op': 'lag'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_5_6172245617876665752_mean_reversion_0_02040ed4(df):
    """Generated from '5_6172245617876665752 — mean_reversion'. derived=True.
    Citations: 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.320; 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.220; 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.249"""
    return _dsl.build(
        df,
        {'args': [{'a': {'n': 2, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 12.0}, 'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'n': 150, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'n': 2, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 88.0}, 'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'n': 150, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_5_6172245617876665752_momentum_0_a336d0ab(df):
    """Generated from '5_6172245617876665752 — momentum'. derived=True.
    Citations: 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.325; 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.118; 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.215"""
    return _dsl.build(
        df,
        {'args': [{'a': {'n': 10, 'name': 'roc', 'op': 'ind'}, 'b': {'const': 0}, 'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'n': 15, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'n': 10, 'name': 'roc', 'op': 'ind'}, 'b': {'const': 0}, 'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'n': 15, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_5_6172245617876665752_prev_day_breakout_0_bd166b01(df):
    """Generated from '5_6172245617876665752 — prev_day_breakout'. derived=True.
    Citations: 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.325; 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.118; 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.215"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'}, 'b': {'op': 'prev_day_high'}, 'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'}, 'b': {'op': 'prev_day_low'}, 'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_5_6172245617876665752_range_fade_0_140d6d73(df):
    """Generated from '5_6172245617876665752 — range_fade'. derived=True.
    Citations: 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.325; 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.118; 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.215"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'},
           'b': {'k': 2.0, 'n': 20, 'name': 'bb_lower', 'op': 'ind'},
           'op': 'lt'},
          {'a': {'n': 2, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 12.0}, 'op': 'lt'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'},
           'b': {'k': 2.0, 'n': 20, 'name': 'bb_upper', 'op': 'ind'},
           'op': 'gt'},
          {'a': {'n': 2, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 88.0}, 'op': 'gt'}],
 'op': 'and'},
    )


def strategy_gen_5_6172245617876665752_trend_0_0ed63098(df):
    """Generated from '5_6172245617876665752 — trend'. derived=True.
    Citations: 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.214; 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.73; 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.81"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 15, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'n': 150, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 15, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'n': 150, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_5_6172245617876665752_trend_pullback_0_30fbfbdc(df):
    """Generated from '5_6172245617876665752 — trend_pullback'. derived=True.
    Citations: 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.325; 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.118; 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.215"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 150, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'},
          {'a': {'src': 'low'}, 'b': {'n': 15, 'name': 'ema', 'op': 'ind'}, 'op': 'lte'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 150, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'},
          {'a': {'src': 'high'}, 'b': {'n': 15, 'name': 'ema', 'op': 'ind'}, 'op': 'gte'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_5_6228802820972216862_breakout_0_f05bab93(df):
    """Generated from '5_6228802820972216862 — breakout'. derived=True.
    Citations: 5_6228802820972216862 <5_6228802820972216862.pdf> ch.? p.410; 5_6228802820972216862 <5_6228802820972216862.pdf> ch.? p.349; 5_6228802820972216862 <5_6228802820972216862.pdf> ch.? p.413"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'},
           'b': {'n': 10, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'gt'},
          {'mult': 1.2, 'n': 20, 'op': 'volume_confirm'}],
 'op': 'and'},
        {'a': {'src': 'close'}, 'b': {'n': 10, 'name': 'donchian_low', 'op': 'ind'}, 'op': 'lt'},
    )


def strategy_gen_5_6228802820972216862_fvg_0_a68ba9b6(df):
    """Generated from '5_6228802820972216862 — fvg'. derived=True.
    Citations: 5_6228802820972216862 <5_6228802820972216862.pdf> ch.? p.411; 5_6228802820972216862 <5_6228802820972216862.pdf> ch.? p.379; 5_6228802820972216862 <5_6228802820972216862.pdf> ch.? p.421"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'},
           'b': {'n': 10, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'gt'},
          {'dir': 1, 'op': 'fvg'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'},
           'b': {'n': 10, 'name': 'donchian_low', 'op': 'ind'},
           'op': 'lt'},
          {'dir': -1, 'op': 'fvg'}],
 'op': 'and'},
    )


def strategy_gen_5_6228802820972216862_mean_reversion_0_020b8c25(df):
    """Generated from '5_6228802820972216862 — mean_reversion'. derived=True.
    Citations: 5_6228802820972216862 <5_6228802820972216862.pdf> ch.? p.342; 5_6228802820972216862 <5_6228802820972216862.pdf> ch.? p.36; 5_6228802820972216862 <5_6228802820972216862.pdf> ch.? p.51"""
    return _dsl.build(
        df,
        {'args': [{'a': {'n': 2, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 10.0}, 'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'n': 200, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'n': 2, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 90.0}, 'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'n': 200, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_5_6228802820972216862_momentum_0_1567c2e1(df):
    """Generated from '5_6228802820972216862 — momentum'. derived=True.
    Citations: 5_6228802820972216862 <5_6228802820972216862.pdf> ch.? p.373; 5_6228802820972216862 <5_6228802820972216862.pdf> ch.? p.341; 5_6228802820972216862 <5_6228802820972216862.pdf> ch.? p.344"""
    return _dsl.build(
        df,
        {'args': [{'a': {'n': 10, 'name': 'roc', 'op': 'ind'}, 'b': {'const': 0}, 'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'n': 20, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'n': 10, 'name': 'roc', 'op': 'ind'}, 'b': {'const': 0}, 'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'n': 20, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_5_6228802820972216862_range_fade_0_710a341c(df):
    """Generated from '5_6228802820972216862 — range_fade'. derived=True.
    Citations: 5_6228802820972216862 <5_6228802820972216862.pdf> ch.? p.373; 5_6228802820972216862 <5_6228802820972216862.pdf> ch.? p.341; 5_6228802820972216862 <5_6228802820972216862.pdf> ch.? p.344"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'},
           'b': {'k': 2.0, 'n': 20, 'name': 'bb_lower', 'op': 'ind'},
           'op': 'lt'},
          {'a': {'n': 2, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 10.0}, 'op': 'lt'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'},
           'b': {'k': 2.0, 'n': 20, 'name': 'bb_upper', 'op': 'ind'},
           'op': 'gt'},
          {'a': {'n': 2, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 90.0}, 'op': 'gt'}],
 'op': 'and'},
    )


def strategy_gen_5_6228802820972216862_trend_0_e48ec38f(df):
    """Generated from '5_6228802820972216862 — trend'. derived=True.
    Citations: 5_6228802820972216862 <5_6228802820972216862.pdf> ch.? p.368; 5_6228802820972216862 <5_6228802820972216862.pdf> ch.? p.109; 5_6228802820972216862 <5_6228802820972216862.pdf> ch.? p.65"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 20, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'n': 200, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 20, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'n': 200, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_5_6228802820972216862_trend_pullback_0_29c821a6(df):
    """Generated from '5_6228802820972216862 — trend_pullback'. derived=True.
    Citations: 5_6228802820972216862 <5_6228802820972216862.pdf> ch.? p.373; 5_6228802820972216862 <5_6228802820972216862.pdf> ch.? p.341; 5_6228802820972216862 <5_6228802820972216862.pdf> ch.? p.344"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 200, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'},
          {'a': {'src': 'low'}, 'b': {'n': 20, 'name': 'ema', 'op': 'ind'}, 'op': 'lte'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 200, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'},
          {'a': {'src': 'high'}, 'b': {'n': 20, 'name': 'ema', 'op': 'ind'}, 'op': 'gte'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_5_6334429699007053934_breakout_0_e900f8ef(df):
    """Generated from '5_6334429699007053934 — breakout'. derived=True.
    Citations: 5_6334429699007053934 <5_6334429699007053934.pdf> ch.PART ONE Chart Patterns 9 p.163; 5_6334429699007053934 <5_6334429699007053934.pdf> ch.PART ONE Chart Patterns 9 p.593; 5_6334429699007053934 <5_6334429699007053934.pdf> ch.PART ONE Chart Patterns 9 p.552"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'},
           'b': {'n': 30, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'gt'},
          {'mult': 1.3, 'n': 20, 'op': 'volume_confirm'}],
 'op': 'and'},
        {'a': {'src': 'close'}, 'b': {'n': 30, 'name': 'donchian_low', 'op': 'ind'}, 'op': 'lt'},
    )


def strategy_gen_5_6334429699007053934_fvg_0_ce6317c0(df):
    """Generated from '5_6334429699007053934 — fvg'. derived=True.
    Citations: 5_6334429699007053934 <5_6334429699007053934.pdf> ch.PART ONE Chart Patterns 9 p.271; 5_6334429699007053934 <5_6334429699007053934.pdf> ch.PART ONE Chart Patterns 9 p.396; 5_6334429699007053934 <5_6334429699007053934.pdf> ch.PART ONE Chart Patterns 9 p.394"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'},
           'b': {'n': 30, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'gt'},
          {'dir': 1, 'op': 'fvg'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'},
           'b': {'n': 30, 'name': 'donchian_low', 'op': 'ind'},
           'op': 'lt'},
          {'dir': -1, 'op': 'fvg'}],
 'op': 'and'},
    )


def strategy_gen_5_6334429699007053934_mean_reversion_0_961c940b(df):
    """Generated from '5_6334429699007053934 — mean_reversion'. derived=True.
    Citations: 5_6334429699007053934 <5_6334429699007053934.pdf> ch.PART ONE Chart Patterns 9 p.61; 5_6334429699007053934 <5_6334429699007053934.pdf> ch.PART ONE Chart Patterns 9 p.79; 5_6334429699007053934 <5_6334429699007053934.pdf> ch.PART ONE Chart Patterns 9 p.94"""
    return _dsl.build(
        df,
        {'args': [{'a': {'n': 3, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 15.0}, 'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'n': 100, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'n': 3, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 85.0}, 'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'n': 100, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_5_6334429699007053934_momentum_0_8aee1bf6(df):
    """Generated from '5_6334429699007053934 — momentum'. derived=True.
    Citations: 5_6334429699007053934 <5_6334429699007053934.pdf> ch.PART ONE Chart Patterns 9 p.365; 5_6334429699007053934 <5_6334429699007053934.pdf> ch.PART ONE Chart Patterns 9 p.93; 5_6334429699007053934 <5_6334429699007053934.pdf> ch.PART ONE Chart Patterns 9 p.497"""
    return _dsl.build(
        df,
        {'args': [{'a': {'n': 10, 'name': 'roc', 'op': 'ind'}, 'b': {'const': 0}, 'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'n': 34, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'n': 10, 'name': 'roc', 'op': 'ind'}, 'b': {'const': 0}, 'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'n': 34, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_5_6334429699007053934_range_fade_0_0297e662(df):
    """Generated from '5_6334429699007053934 — range_fade'. derived=True.
    Citations: 5_6334429699007053934 <5_6334429699007053934.pdf> ch.PART ONE Chart Patterns 9 p.365; 5_6334429699007053934 <5_6334429699007053934.pdf> ch.PART ONE Chart Patterns 9 p.93; 5_6334429699007053934 <5_6334429699007053934.pdf> ch.PART ONE Chart Patterns 9 p.497"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'},
           'b': {'k': 2.0, 'n': 20, 'name': 'bb_lower', 'op': 'ind'},
           'op': 'lt'},
          {'a': {'n': 3, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 15.0}, 'op': 'lt'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'},
           'b': {'k': 2.0, 'n': 20, 'name': 'bb_upper', 'op': 'ind'},
           'op': 'gt'},
          {'a': {'n': 3, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 85.0}, 'op': 'gt'}],
 'op': 'and'},
    )


def strategy_gen_5_6334429699007053934_trend_0_f464aeb3(df):
    """Generated from '5_6334429699007053934 — trend'. derived=True.
    Citations: 5_6334429699007053934 <5_6334429699007053934.pdf> ch.PART ONE Chart Patterns 9 p.365; 5_6334429699007053934 <5_6334429699007053934.pdf> ch.PART ONE Chart Patterns 9 p.93; 5_6334429699007053934 <5_6334429699007053934.pdf> ch.PART ONE Chart Patterns 9 p.497"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 34, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'n': 100, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 34, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'n': 100, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_5_6334429699007053934_trend_pullback_0_a093675c(df):
    """Generated from '5_6334429699007053934 — trend_pullback'. derived=True.
    Citations: 5_6334429699007053934 <5_6334429699007053934.pdf> ch.PART ONE Chart Patterns 9 p.365; 5_6334429699007053934 <5_6334429699007053934.pdf> ch.PART ONE Chart Patterns 9 p.93; 5_6334429699007053934 <5_6334429699007053934.pdf> ch.PART ONE Chart Patterns 9 p.497"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 100, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'},
          {'a': {'src': 'low'}, 'b': {'n': 34, 'name': 'ema', 'op': 'ind'}, 'op': 'lte'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 100, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'},
          {'a': {'src': 'high'}, 'b': {'n': 34, 'name': 'ema', 'op': 'ind'}, 'op': 'gte'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_al_brooks_trading_price_action_reversa_breakout__ea1482ae(df):
    """Generated from 'Al Brooks - Trading Price Action Reversals — breakout'. derived=True.
    Citations: Al Brooks - Trading Price Action Reversals <Al Brooks - Trading Price Action Reversals.pdf> ch.? p.55; Al Brooks - Trading Price Action Reversals <Al Brooks - Trading Price Action Reversals.pdf> ch.? p.11; Al Brooks - Trading Price Action Reversals <Al Brooks - Trading Price Action Reversals.pdf> ch.? p.10"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'},
           'b': {'n': 20, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'gt'},
          {'mult': 1.5, 'n': 20, 'op': 'volume_confirm'}],
 'op': 'and'},
        {'a': {'src': 'close'}, 'b': {'n': 20, 'name': 'donchian_low', 'op': 'ind'}, 'op': 'lt'},
    )


def strategy_gen_al_brooks_trading_price_action_reversa_fvg_0_ba865750(df):
    """Generated from 'Al Brooks - Trading Price Action Reversals — fvg'. derived=True.
    Citations: Al Brooks - Trading Price Action Reversals <Al Brooks - Trading Price Action Reversals.pdf> ch.? p.162; Al Brooks - Trading Price Action Reversals <Al Brooks - Trading Price Action Reversals.pdf> ch.? p.122; Al Brooks - Trading Price Action Reversals <Al Brooks - Trading Price Action Reversals.pdf> ch.? p.197"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'},
           'b': {'n': 20, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'gt'},
          {'dir': 1, 'op': 'fvg'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'},
           'b': {'n': 20, 'name': 'donchian_low', 'op': 'ind'},
           'op': 'lt'},
          {'dir': -1, 'op': 'fvg'}],
 'op': 'and'},
    )


def strategy_gen_al_brooks_trading_price_action_reversa_momentum__ffe94360(df):
    """Generated from 'Al Brooks - Trading Price Action Reversals — momentum'. derived=True.
    Citations: Al Brooks - Trading Price Action Reversals <Al Brooks - Trading Price Action Reversals.pdf> ch.? p.140; Al Brooks - Trading Price Action Reversals <Al Brooks - Trading Price Action Reversals.pdf> ch.? p.176; Al Brooks - Trading Price Action Reversals <Al Brooks - Trading Price Action Reversals.pdf> ch.? p.213"""
    return _dsl.build(
        df,
        {'args': [{'a': {'n': 10, 'name': 'roc', 'op': 'ind'}, 'b': {'const': 0}, 'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'n': 50, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'n': 10, 'name': 'roc', 'op': 'ind'}, 'b': {'const': 0}, 'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'n': 50, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_al_brooks_trading_price_action_reversa_trend_0_bd8ae9ba(df):
    """Generated from 'Al Brooks - Trading Price Action Reversals — trend'. derived=True.
    Citations: Al Brooks - Trading Price Action Reversals <Al Brooks - Trading Price Action Reversals.pdf> ch.? p.15; Al Brooks - Trading Price Action Reversals <Al Brooks - Trading Price Action Reversals.pdf> ch.? p.153; Al Brooks - Trading Price Action Reversals <Al Brooks - Trading Price Action Reversals.pdf> ch.? p.190"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 50, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'n': 200, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 50, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'n': 200, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_al_brooks_trading_price_action_reversa_trend_pul_0e13bf8e(df):
    """Generated from 'Al Brooks - Trading Price Action Reversals — trend_pullback'. derived=True.
    Citations: Al Brooks - Trading Price Action Reversals <Al Brooks - Trading Price Action Reversals.pdf> ch.? p.140; Al Brooks - Trading Price Action Reversals <Al Brooks - Trading Price Action Reversals.pdf> ch.? p.176; Al Brooks - Trading Price Action Reversals <Al Brooks - Trading Price Action Reversals.pdf> ch.? p.213"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 200, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'},
          {'a': {'src': 'low'}, 'b': {'n': 50, 'name': 'ema', 'op': 'ind'}, 'op': 'lte'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 200, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'},
          {'a': {'src': 'high'}, 'b': {'n': 50, 'name': 'ema', 'op': 'ind'}, 'op': 'gte'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_carter_brick_reversal_facebbba(df):
    """Generated from 'Brick reversal breakout'. derived=True.
    Citations: Brick reversal breakout <mastering_the_trade_proven_techniques_for_profiting_from_intraday.txt> p.321-323"""
    return _dsl.build(
        df,
        {'args': [{'a': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'src': 'close'}, 'n': 2, 'op': 'lag'},
           'op': 'lt'},
          {'a': {'a': {'src': 'close'}, 'n': 2, 'op': 'lag'},
           'b': {'a': {'src': 'close'}, 'n': 3, 'op': 'lag'},
           'op': 'lt'},
          {'a': {'a': {'src': 'close'}, 'n': 3, 'op': 'lag'},
           'b': {'a': {'src': 'close'}, 'n': 4, 'op': 'lag'},
           'op': 'lt'},
          {'a': {'src': 'close'},
           'b': {'n': 11, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'src': 'close'}, 'n': 2, 'op': 'lag'},
           'op': 'gt'},
          {'a': {'a': {'src': 'close'}, 'n': 2, 'op': 'lag'},
           'b': {'a': {'src': 'close'}, 'n': 3, 'op': 'lag'},
           'op': 'gt'},
          {'a': {'a': {'src': 'close'}, 'n': 3, 'op': 'lag'},
           'b': {'a': {'src': 'close'}, 'n': 4, 'op': 'lag'},
           'op': 'gt'},
          {'a': {'src': 'close'},
           'b': {'n': 11, 'name': 'donchian_low', 'op': 'ind'},
           'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_carter_gap_fade_53568383(df):
    """Generated from 'Opening gap fade to prior extreme'. derived=True.
    Citations: Opening gap fade to prior extreme <mastering_the_trade_proven_techniques_for_profiting_from_intraday.txt> p.17"""
    return _dsl.build(
        df,
        {'args': [{'end': 15, 'op': 'session', 'start': 13},
          {'a': {'src': 'open'}, 'b': {'op': 'prev_day_low'}, 'op': 'lt'}],
 'op': 'and'},
        {'args': [{'end': 15, 'op': 'session', 'start': 13},
          {'a': {'src': 'open'}, 'b': {'op': 'prev_day_high'}, 'op': 'gt'}],
 'op': 'and'},
    )


def strategy_gen_carter_lohp_reversal_84447662(df):
    """Generated from 'HOLP/LOHP reversal off the extreme bar'. derived=True.
    Citations: HOLP/LOHP reversal off the extreme bar <mastering_the_trade_proven_techniques_for_profiting_from_intraday.txt>"""
    return _dsl.build(
        df,
        {'args': [{'a': {'n': 20, 'name': 'donchian_low', 'op': 'ind'},
           'b': {'a': {'n': 20, 'name': 'donchian_low', 'op': 'ind'}, 'n': 10, 'op': 'lag'},
           'op': 'lt'},
          {'a': {'src': 'close'},
           'b': {'n': 2, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'n': 20, 'name': 'donchian_high', 'op': 'ind'},
           'b': {'a': {'n': 20, 'name': 'donchian_high', 'op': 'ind'}, 'n': 10, 'op': 'lag'},
           'op': 'gt'},
          {'a': {'src': 'close'},
           'b': {'n': 2, 'name': 'donchian_low', 'op': 'ind'},
           'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_carter_pivot_pullback_087f7ed6(df):
    """Generated from 'Floor-pivot first-retracement'. derived=True.
    Citations: Floor-pivot first-retracement <mastering_the_trade_proven_techniques_for_profiting_from_intraday.txt> p.185-19"""
    return _dsl.build(
        df,
        {'args': [{'end': 20, 'op': 'session', 'start': 13},
          {'a': {'src': 'close'},
           'b': {'a': {'a': {'op': 'prev_day_high'}, 'b': {'op': 'prev_day_low'}, 'op': 'add'},
                 'b': {'const': 2.0},
                 'op': 'div'},
           'op': 'gt'},
          {'a': {'src': 'low'},
           'b': {'a': {'a': {'op': 'prev_day_high'}, 'b': {'op': 'prev_day_low'}, 'op': 'add'},
                 'b': {'const': 2.0},
                 'op': 'div'},
           'op': 'lt'}],
 'op': 'and'},
        {'args': [{'end': 20, 'op': 'session', 'start': 13},
          {'a': {'src': 'close'},
           'b': {'a': {'a': {'op': 'prev_day_high'}, 'b': {'op': 'prev_day_low'}, 'op': 'add'},
                 'b': {'const': 2.0},
                 'op': 'div'},
           'op': 'lt'},
          {'a': {'src': 'high'},
           'b': {'a': {'a': {'op': 'prev_day_high'}, 'b': {'op': 'prev_day_low'}, 'op': 'add'},
                 'b': {'const': 2.0},
                 'op': 'div'},
           'op': 'gt'}],
 'op': 'and'},
    )


def strategy_gen_carter_propulsion_ema_pullback_d7aa1001(df):
    """Generated from '8/21 EMA propulsion pullback'. derived=True.
    Citations: 8/21 EMA propulsion pullback <mastering_the_trade_proven_techniques_for_profiting_from_intraday.txt> p.373-376"""
    return _dsl.build(
        df,
        {'args': [{'a': {'n': 8, 'name': 'ema', 'op': 'ind'},
           'b': {'n': 21, 'name': 'ema', 'op': 'ind'},
           'op': 'gt'},
          {'a': {'src': 'low'}, 'b': {'n': 8, 'name': 'ema', 'op': 'ind'}, 'op': 'lte'},
          {'a': {'src': 'close'}, 'b': {'n': 21, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'n': 8, 'name': 'ema', 'op': 'ind'},
           'b': {'n': 21, 'name': 'ema', 'op': 'ind'},
           'op': 'lt'},
          {'a': {'src': 'high'}, 'b': {'n': 8, 'name': 'ema', 'op': 'ind'}, 'op': 'gte'},
          {'a': {'src': 'close'}, 'b': {'n': 21, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_carter_rtm_atr_meanrev_d7729cd4(df):
    """Generated from 'RTM mean-reversion to 13/21 EMA zone'. derived=True.
    Citations: RTM mean-reversion to 13/21 EMA zone <mastering_the_trade_proven_techniques_for_profiting_from_intraday.txt> p"""
    return _dsl.build(
        df,
        {'args': [{'a': {'n': 13, 'name': 'ema', 'op': 'ind'},
           'b': {'n': 21, 'name': 'ema', 'op': 'ind'},
           'op': 'gt'},
          {'a': {'n': 13, 'name': 'ema', 'op': 'ind'},
           'b': {'a': {'n': 13, 'name': 'ema', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'gt'},
          {'a': {'src': 'low'}, 'b': {'n': 13, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'n': 21, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'n': 13, 'name': 'ema', 'op': 'ind'},
           'b': {'n': 21, 'name': 'ema', 'op': 'ind'},
           'op': 'lt'},
          {'a': {'n': 13, 'name': 'ema', 'op': 'ind'},
           'b': {'a': {'n': 13, 'name': 'ema', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'lt'},
          {'a': {'src': 'high'}, 'b': {'n': 13, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'n': 21, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_carter_squeeze_sneak_40c97766(df):
    """Generated from 'Squeeze-wave sneak (B and C waves agree)'. derived=True.
    Citations: Squeeze-wave sneak (B and C waves agree) <mastering_the_trade_proven_techniques_for_profiting_from_intraday.tx"""
    return _dsl.build(
        df,
        {'args': [{'a': {'a': {'a': {'k': 2.0, 'n': 20, 'name': 'bb_upper', 'op': 'ind'},
                       'b': {'k': 2.0, 'n': 20, 'name': 'bb_lower', 'op': 'ind'},
                       'op': 'sub'},
                 'b': {'src': 'close'},
                 'op': 'div'},
           'b': {'const': 0.02},
           'op': 'lt'},
          {'a': {'a': {'a': {'a': {'a': {'k': 2.0, 'n': 20, 'name': 'bb_upper', 'op': 'ind'},
                                   'b': {'k': 2.0, 'n': 20, 'name': 'bb_lower', 'op': 'ind'},
                                   'op': 'sub'},
                             'b': {'src': 'close'},
                             'op': 'div'},
                       'b': {'const': 0.02},
                       'op': 'lt'},
                 'n': 1,
                 'op': 'lag'},
           'op': 'not'},
          {'a': {'n': 15, 'name': 'roc', 'op': 'ind'}, 'b': {'const': 0.0}, 'op': 'gt'},
          {'a': {'n': 30, 'name': 'roc', 'op': 'ind'}, 'b': {'const': 0.0}, 'op': 'gt'},
          {'a': {'n': 15, 'name': 'roc', 'op': 'ind'},
           'b': {'a': {'n': 15, 'name': 'roc', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'gt'},
          {'a': {'n': 30, 'name': 'roc', 'op': 'ind'},
           'b': {'a': {'n': 30, 'name': 'roc', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'a': {'a': {'k': 2.0, 'n': 20, 'name': 'bb_upper', 'op': 'ind'},
                       'b': {'k': 2.0, 'n': 20, 'name': 'bb_lower', 'op': 'ind'},
                       'op': 'sub'},
                 'b': {'src': 'close'},
                 'op': 'div'},
           'b': {'const': 0.02},
           'op': 'lt'},
          {'a': {'a': {'a': {'a': {'a': {'k': 2.0, 'n': 20, 'name': 'bb_upper', 'op': 'ind'},
                                   'b': {'k': 2.0, 'n': 20, 'name': 'bb_lower', 'op': 'ind'},
                                   'op': 'sub'},
                             'b': {'src': 'close'},
                             'op': 'div'},
                       'b': {'const': 0.02},
                       'op': 'lt'},
                 'n': 1,
                 'op': 'lag'},
           'op': 'not'},
          {'a': {'n': 15, 'name': 'roc', 'op': 'ind'}, 'b': {'const': 0.0}, 'op': 'lt'},
          {'a': {'n': 30, 'name': 'roc', 'op': 'ind'}, 'b': {'const': 0.0}, 'op': 'lt'},
          {'a': {'n': 15, 'name': 'roc', 'op': 'ind'},
           'b': {'a': {'n': 15, 'name': 'roc', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'lt'},
          {'a': {'n': 30, 'name': 'roc', 'op': 'ind'},
           'b': {'a': {'n': 30, 'name': 'roc', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_carter_three_closes_b2304b44(df):
    """Generated from 'Three consecutive closes momentum'. derived=True.
    Citations: Three consecutive closes momentum <mastering_the_trade_proven_techniques_for_profiting_from_intraday.txt> p.30"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'},
           'b': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
           'op': 'gt'},
          {'a': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'src': 'close'}, 'n': 2, 'op': 'lag'},
           'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'},
           'b': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
           'op': 'lt'},
          {'a': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'src': 'close'}, 'n': 2, 'op': 'lag'},
           'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_carter_ttm_squeeze_a81bddc4(df):
    """Generated from 'TTM squeeze fire-off'. derived=True.
    Citations: TTM squeeze fire-off <mastering_the_trade_proven_techniques_for_profiting_from_intraday.txt> p.247-251"""
    return _dsl.build(
        df,
        {'args': [{'a': {'a': {'a': {'a': {'k': 2.0, 'n': 20, 'name': 'bb_upper', 'op': 'ind'},
                             'b': {'k': 2.0, 'n': 20, 'name': 'bb_lower', 'op': 'ind'},
                             'op': 'sub'},
                       'b': {'src': 'close'},
                       'op': 'div'},
                 'b': {'const': 0.02},
                 'op': 'lt'},
           'n': 1,
           'op': 'lag'},
          {'a': {'src': 'close'},
           'b': {'k': 2.0, 'n': 20, 'name': 'bb_upper', 'op': 'ind'},
           'op': 'gt'},
          {'args': [{'a': {'n': 12, 'name': 'roc', 'op': 'ind'},
                     'b': {'const': 0.0},
                     'op': 'gt'},
                    {'a': {'n': 12, 'name': 'roc', 'op': 'ind'},
                     'b': {'a': {'n': 12, 'name': 'roc', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
                     'op': 'gt'}],
           'op': 'or'}],
 'op': 'and'},
        {'args': [{'a': {'a': {'a': {'a': {'k': 2.0, 'n': 20, 'name': 'bb_upper', 'op': 'ind'},
                             'b': {'k': 2.0, 'n': 20, 'name': 'bb_lower', 'op': 'ind'},
                             'op': 'sub'},
                       'b': {'src': 'close'},
                       'op': 'div'},
                 'b': {'const': 0.02},
                 'op': 'lt'},
           'n': 1,
           'op': 'lag'},
          {'a': {'src': 'close'},
           'b': {'k': 2.0, 'n': 20, 'name': 'bb_lower', 'op': 'ind'},
           'op': 'lt'},
          {'args': [{'a': {'n': 12, 'name': 'roc', 'op': 'ind'},
                     'b': {'const': 0.0},
                     'op': 'lt'},
                    {'a': {'n': 12, 'name': 'roc', 'op': 'ind'},
                     'b': {'a': {'n': 12, 'name': 'roc', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
                     'op': 'lt'}],
           'op': 'or'}],
 'op': 'and'},
    )


def strategy_gen_csg_golden_cross_50_200_86d499b9(df):
    """Generated from '50/200 MA golden cross'. derived=True.
    Citations: 50/200 MA golden cross <the_complete_strategy_guide_to_day_trading_for_a_living_in_2019.txt> p.99"""
    return _dsl.build(
        df,
        {'a': {'n': 50, 'name': 'sma', 'op': 'ind'},
 'b': {'n': 200, 'name': 'sma', 'op': 'ind'},
 'op': 'cross_above'},
        {'a': {'n': 50, 'name': 'sma', 'op': 'ind'},
 'b': {'n': 200, 'name': 'sma', 'op': 'ind'},
 'op': 'cross_below'},
    )


def strategy_gen_csg_pivot_breakout_volume_20a6888e(df):
    """Generated from 'Pivot breakout with +50% volume and 5% anti-chase cap'. derived=True.
    Citations: Pivot breakout with +50% volume and 5% anti-chase cap <the_complete_strategy_guide_to_day_trading_for_a_living"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'},
           'b': {'n': 20, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'gt'},
          {'mult': 1.5, 'n': 50, 'op': 'volume_confirm'},
          {'a': {'a': {'a': {'src': 'close'},
                       'b': {'n': 20, 'name': 'donchian_high', 'op': 'ind'},
                       'op': 'sub'},
                 'b': {'n': 20, 'name': 'donchian_high', 'op': 'ind'},
                 'op': 'div'},
           'b': {'const': 0.05},
           'op': 'lte'}],
 'op': 'and'},
        {'const': 0},
    )


def strategy_gen_csg_weekly_ma_alignment_cd8db8b0(df):
    """Generated from 'Weekly MA alignment trend filter'. derived=True.
    Citations: Weekly MA alignment trend filter <the_complete_strategy_guide_to_day_trading_for_a_living_in_2019.txt> p.54-55"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 1610, 'name': 'sma', 'op': 'ind'}, 'op': 'gt'},
          {'a': {'n': 1610, 'name': 'sma', 'op': 'ind'},
           'b': {'a': {'n': 1610, 'name': 'sma', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 1610, 'name': 'sma', 'op': 'ind'}, 'op': 'lt'},
          {'a': {'n': 1610, 'name': 'sma', 'op': 'ind'},
           'b': {'a': {'n': 1610, 'name': 'sma', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_fit_donchian_filtered_c7b347ee(df):
    """Generated from 'Donchian with pullback + 70-day trend filter'. derived=True.
    Citations: Donchian with pullback + 70-day trend filter <building_reliable_trading_systems_tradable_strategies_that_perfo"""
    return _dsl.build(
        df,
        {'args': [{'a': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'n': 20, 'name': 'donchian_high', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'gt'},
          {'a': {'src': 'close'},
           'b': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
           'op': 'lt'},
          {'a': {'src': 'close'},
           'b': {'a': {'src': 'close'}, 'n': 70, 'op': 'lag'},
           'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'n': 20, 'name': 'donchian_low', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'lt'},
          {'a': {'src': 'close'},
           'b': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
           'op': 'gt'},
          {'a': {'src': 'close'},
           'b': {'a': {'src': 'close'}, 'n': 70, 'op': 'lag'},
           'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_fit_donchian_reversal_20_b8988749(df):
    """Generated from '20-day Donchian stop-and-reverse'. derived=True.
    Citations: 20-day Donchian stop-and-reverse <building_reliable_trading_systems_tradable_strategies_that_perform.txt> p.60"""
    return _dsl.build(
        df,
        {'a': {'src': 'close'}, 'b': {'n': 20, 'name': 'donchian_high', 'op': 'ind'}, 'op': 'gt'},
        {'a': {'src': 'close'}, 'b': {'n': 20, 'name': 'donchian_low', 'op': 'ind'}, 'op': 'lt'},
    )


def strategy_gen_fit_dual_ma_40_80_11cf5e6c(df):
    """Generated from '40/80 dual-MA crossover'. derived=True.
    Citations: 40/80 dual-MA crossover <building_reliable_trading_systems_tradable_strategies_that_perform.txt> p.54-55"""
    return _dsl.build(
        df,
        {'a': {'n': 40, 'name': 'sma', 'op': 'ind'},
 'b': {'n': 80, 'name': 'sma', 'op': 'ind'},
 'op': 'cross_above'},
        {'a': {'n': 40, 'name': 'sma', 'op': 'ind'},
 'b': {'n': 80, 'name': 'sma', 'op': 'ind'},
 'op': 'cross_below'},
    )


def strategy_gen_fit_fade_donchian_divergence_29b88e8c(df):
    """Generated from 'Fade the 14-day breakout divergence'. derived=True.
    Citations: Fade the 14-day breakout divergence <building_reliable_trading_systems_tradable_strategies_that_perform.txt> p"""
    return _dsl.build(
        df,
        {'args': [{'a': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'n': 14, 'name': 'donchian_high', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'gt'},
          {'a': {'src': 'close'},
           'b': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
           'op': 'lt'}],
 'op': 'and'},
        {'args': [{'a': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'n': 14, 'name': 'donchian_low', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'lt'},
          {'a': {'src': 'close'},
           'b': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
           'op': 'gt'}],
 'op': 'and'},
    )


def strategy_gen_fit_gap_fade_open_8007a22f(df):
    """Generated from 'Overnight gap fade'. derived=True.
    Citations: Overnight gap fade <building_reliable_trading_systems_tradable_strategies_that_perform.txt> p.142-144"""
    return _dsl.build(
        df,
        {'a': {'src': 'open'}, 'b': {'op': 'prev_day_low'}, 'op': 'lt'},
        {'a': {'src': 'open'}, 'b': {'op': 'prev_day_high'}, 'op': 'gt'},
    )


def strategy_gen_fit_gold_ma20_reversal_14aec798(df):
    """Generated from 'Gold 20-day MA reversal (always-in)'. derived=True.
    Citations: Gold 20-day MA reversal (always-in) <building_reliable_trading_systems_tradable_strategies_that_perform.txt> p"""
    return _dsl.build(
        df,
        {'a': {'n': 20, 'name': 'sma', 'op': 'ind'},
 'b': {'a': {'n': 20, 'name': 'sma', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
 'op': 'cross_above'},
        {'a': {'n': 20, 'name': 'sma', 'op': 'ind'},
 'b': {'a': {'n': 20, 'name': 'sma', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
 'op': 'cross_below'},
    )


def strategy_gen_fit_hourly_1sd_momentum_d3bdaf41(df):
    """Generated from 'Hourly 1-SD momentum (10-bar)'. derived=True.
    Citations: Hourly 1-SD momentum (10-bar) <building_reliable_trading_systems_tradable_strategies_that_perform.txt> p.47-48"""
    return _dsl.build(
        df,
        {'a': {'src': 'close'}, 'b': {'k': 1.0, 'n': 10, 'name': 'bb_upper', 'op': 'ind'}, 'op': 'gte'},
        {'a': {'src': 'close'}, 'b': {'k': 1.0, 'n': 10, 'name': 'bb_lower', 'op': 'ind'}, 'op': 'lte'},
    )


def strategy_gen_fit_ma50_lookback_filter_b88b147a(df):
    """Generated from '50-MA reversal with 110-bar trend filter'. derived=True.
    Citations: 50-MA reversal with 110-bar trend filter <building_reliable_trading_systems_tradable_strategies_that_perform.t"""
    return _dsl.build(
        df,
        {'args': [{'a': {'n': 50, 'name': 'sma', 'op': 'ind'},
           'b': {'a': {'n': 50, 'name': 'sma', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'cross_above'},
          {'a': {'src': 'close'},
           'b': {'a': {'src': 'close'}, 'n': 110, 'op': 'lag'},
           'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'n': 50, 'name': 'sma', 'op': 'ind'},
           'b': {'a': {'n': 50, 'name': 'sma', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'cross_below'},
          {'a': {'src': 'close'},
           'b': {'a': {'src': 'close'}, 'n': 110, 'op': 'lag'},
           'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_fit_rsi_trend_53_47_3dc17604(df):
    """Generated from 'RSI used as trend (53/47)'. derived=True.
    Citations: RSI used as trend (53/47) <building_reliable_trading_systems_tradable_strategies_that_perform.txt> p.57-63"""
    return _dsl.build(
        df,
        {'a': {'n': 80, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 53.0}, 'op': 'gte'},
        {'a': {'n': 80, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 47.0}, 'op': 'lte'},
    )


def strategy_gen_fit_stddev_breakout_2sd_79fedcf7(df):
    """Generated from '80-bar 2-SD band breakout'. derived=True.
    Citations: 80-bar 2-SD band breakout <building_reliable_trading_systems_tradable_strategies_that_perform.txt> p.59-63"""
    return _dsl.build(
        df,
        {'a': {'src': 'close'}, 'b': {'k': 2.0, 'n': 80, 'name': 'bb_upper', 'op': 'ind'}, 'op': 'gt'},
        {'a': {'src': 'close'}, 'b': {'k': 2.0, 'n': 80, 'name': 'bb_lower', 'op': 'ind'}, 'op': 'lt'},
    )


def strategy_gen_fit_stock_donchian_scalp_8d_ac5bf964(df):
    """Generated from 'Stock 8-day Donchian low-break scalp'. derived=True.
    Citations: Stock 8-day Donchian low-break scalp <building_reliable_trading_systems_tradable_strategies_that_perform.txt> """
    return _dsl.build(
        df,
        {'a': {'src': 'close'}, 'b': {'n': 8, 'name': 'donchian_low', 'op': 'ind'}, 'op': 'lt'},
        {'const': 0},
    )


def strategy_gen_ivan_bearish_short_screen_c934dc51(df):
    """Generated from 'Bearish momentum short screen'. derived=True.
    Citations: Bearish momentum short screen <the_5_secrets_to_highly_profitable_swing_trading_by_ivaylo_ivanov.txt> p.24-25"""
    return _dsl.build(
        df,
        {'const': 0},
        {'args': [{'a': {'n': 20, 'name': 'sma', 'op': 'ind'},
           'b': {'n': 50, 'name': 'sma', 'op': 'ind'},
           'op': 'lt'},
          {'a': {'n': 5, 'name': 'sma', 'op': 'ind'},
           'b': {'n': 20, 'name': 'sma', 'op': 'ind'},
           'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'n': 5, 'name': 'sma', 'op': 'ind'}, 'op': 'lt'},
          {'a': {'a': {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'sub'},
                 'b': {'src': 'open'},
                 'op': 'div'},
           'b': {'const': -0.02},
           'op': 'lt'},
          {'a': {'src': 'close'},
           'b': {'n': 5, 'name': 'donchian_low', 'op': 'ind'},
           'op': 'lt'},
          {'a': {'args': [{'a': {'src': 'close'},
                           'b': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
                           'op': 'lt'},
                          {'a': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
                           'b': {'a': {'src': 'close'}, 'n': 2, 'op': 'lag'},
                           'op': 'lt'},
                          {'a': {'a': {'src': 'close'}, 'n': 2, 'op': 'lag'},
                           'b': {'a': {'src': 'close'}, 'n': 3, 'op': 'lag'},
                           'op': 'lt'}],
                 'op': 'and'},
           'op': 'not'},
          {'a': {'n': 5, 'name': 'roc', 'op': 'ind'}, 'b': {'const': -0.1}, 'op': 'gte'}],
 'op': 'and'},
    )


def strategy_gen_ivan_perfect_breakout_long_7d65f447(df):
    """Generated from 'Perfect breakout: 2% thrust to a 10-day high'. derived=True.
    Citations: Perfect breakout: 2% thrust to a 10-day high <the_5_secrets_to_highly_profitable_swing_trading_by_ivaylo_ivano"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 5, 'name': 'sma', 'op': 'ind'}, 'op': 'gt'},
          {'a': {'n': 5, 'name': 'sma', 'op': 'ind'},
           'b': {'n': 20, 'name': 'sma', 'op': 'ind'},
           'op': 'gt'},
          {'a': {'src': 'close'},
           'b': {'n': 10, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'gt'},
          {'a': {'n': 1, 'name': 'roc', 'op': 'ind'}, 'b': {'const': 0.02}, 'op': 'gt'},
          {'a': {'a': {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'sub'},
                 'b': {'src': 'open'},
                 'op': 'div'},
           'b': {'const': 0.02},
           'op': 'gt'},
          {'mult': 1.0, 'n': 50, 'op': 'volume_confirm'}],
 'op': 'and'},
        {'const': 0},
    )


def strategy_gen_john_burford_tramline_trading_a_practica_breakou_260636c0(df):
    """Generated from 'John Burford Tramline Trading A practical guide to swing tra — breakout'. derived=True.
    Citations: John Burford Tramline Trading A practical guide to swing trading <John_Burford_Tramline_Trading_A_practical_gu; John Burford Tramline Trading A practical guide to swing trading <John_Burford_Tramline_Trading_A_practical_gu; John Burford Tramline Trading A practical guide to swing trading <John_Burford_Tramline_Trading_A_practical_gu"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'},
           'b': {'n': 55, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'gt'},
          {'mult': 1.8, 'n': 20, 'op': 'volume_confirm'}],
 'op': 'and'},
        {'a': {'src': 'close'}, 'b': {'n': 55, 'name': 'donchian_low', 'op': 'ind'}, 'op': 'lt'},
    )


def strategy_gen_john_burford_tramline_trading_a_practica_fvg_0_7c060ee5(df):
    """Generated from 'John Burford Tramline Trading A practical guide to swing tra — fvg'. derived=True.
    Citations: John Burford Tramline Trading A practical guide to swing trading <John_Burford_Tramline_Trading_A_practical_gu; John Burford Tramline Trading A practical guide to swing trading <John_Burford_Tramline_Trading_A_practical_gu; John Burford Tramline Trading A practical guide to swing trading <John_Burford_Tramline_Trading_A_practical_gu"""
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


def strategy_gen_john_burford_tramline_trading_a_practica_mean_re_e1e6f27a(df):
    """Generated from 'John Burford Tramline Trading A practical guide to swing tra — mean_reversion'. derived=True.
    Citations: John Burford Tramline Trading A practical guide to swing trading <John_Burford_Tramline_Trading_A_practical_gu; John Burford Tramline Trading A practical guide to swing trading <John_Burford_Tramline_Trading_A_practical_gu"""
    return _dsl.build(
        df,
        {'args': [{'a': {'n': 2, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 5.0}, 'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'n': 200, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'n': 2, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 95.0}, 'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'n': 200, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_john_burford_tramline_trading_a_practica_momentu_99869f35(df):
    """Generated from 'John Burford Tramline Trading A practical guide to swing tra — momentum'. derived=True.
    Citations: John Burford Tramline Trading A practical guide to swing trading <John_Burford_Tramline_Trading_A_practical_gu; John Burford Tramline Trading A practical guide to swing trading <John_Burford_Tramline_Trading_A_practical_gu; John Burford Tramline Trading A practical guide to swing trading <John_Burford_Tramline_Trading_A_practical_gu"""
    return _dsl.build(
        df,
        {'args': [{'a': {'n': 10, 'name': 'roc', 'op': 'ind'}, 'b': {'const': 0}, 'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'n': 21, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'n': 10, 'name': 'roc', 'op': 'ind'}, 'b': {'const': 0}, 'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'n': 21, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_john_burford_tramline_trading_a_practica_range_f_2e013d90(df):
    """Generated from 'John Burford Tramline Trading A practical guide to swing tra — range_fade'. derived=True.
    Citations: John Burford Tramline Trading A practical guide to swing trading <John_Burford_Tramline_Trading_A_practical_gu; John Burford Tramline Trading A practical guide to swing trading <John_Burford_Tramline_Trading_A_practical_gu; John Burford Tramline Trading A practical guide to swing trading <John_Burford_Tramline_Trading_A_practical_gu"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'},
           'b': {'k': 2.0, 'n': 20, 'name': 'bb_lower', 'op': 'ind'},
           'op': 'lt'},
          {'a': {'n': 2, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 5.0}, 'op': 'lt'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'},
           'b': {'k': 2.0, 'n': 20, 'name': 'bb_upper', 'op': 'ind'},
           'op': 'gt'},
          {'a': {'n': 2, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 95.0}, 'op': 'gt'}],
 'op': 'and'},
    )


def strategy_gen_john_burford_tramline_trading_a_practica_trend_0_6de0a30b(df):
    """Generated from 'John Burford Tramline Trading A practical guide to swing tra — trend'. derived=True.
    Citations: John Burford Tramline Trading A practical guide to swing trading <John_Burford_Tramline_Trading_A_practical_gu; John Burford Tramline Trading A practical guide to swing trading <John_Burford_Tramline_Trading_A_practical_gu; John Burford Tramline Trading A practical guide to swing trading <John_Burford_Tramline_Trading_A_practical_gu"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 21, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'n': 200, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 21, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'n': 200, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_john_burford_tramline_trading_a_practica_trend_p_abb0d98d(df):
    """Generated from 'John Burford Tramline Trading A practical guide to swing tra — trend_pullback'. derived=True.
    Citations: John Burford Tramline Trading A practical guide to swing trading <John_Burford_Tramline_Trading_A_practical_gu; John Burford Tramline Trading A practical guide to swing trading <John_Burford_Tramline_Trading_A_practical_gu; John Burford Tramline Trading A practical guide to swing trading <John_Burford_Tramline_Trading_A_practical_gu"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 200, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'},
          {'a': {'src': 'low'}, 'b': {'n': 21, 'name': 'ema', 'op': 'ind'}, 'op': 'lte'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 200, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'},
          {'a': {'src': 'high'}, 'b': {'n': 21, 'name': 'ema', 'op': 'ind'}, 'op': 'gte'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_mm_ib_breakout_2a8f80c3(df):
    """Generated from 'Initial-balance breakout'. derived=True.
    Citations: Initial-balance breakout <master_mind_of_day_trading_how_to_make_money_in_intraday_trading.txt> p.88-106"""
    return _dsl.build(
        df,
        {'args': [{'end': 23, 'op': 'session', 'start': 1},
          {'a': {'src': 'high'},
           'b': {'n': 4, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'gt'}],
 'op': 'and'},
        {'args': [{'end': 23, 'op': 'session', 'start': 1},
          {'a': {'src': 'low'},
           'b': {'n': 4, 'name': 'donchian_low', 'op': 'ind'},
           'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_mm_swing_breakout_fe4b78ff(df):
    """Generated from 'Swing-structure breakout (session)'. derived=True.
    Citations: Swing-structure breakout (session) <master_mind_of_day_trading_how_to_make_money_in_intraday_trading.txt> p.10"""
    return _dsl.build(
        df,
        {'args': [{'end': 23, 'op': 'session', 'start': 1},
          {'a': {'src': 'close'},
           'b': {'n': 4, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'gt'}],
 'op': 'and'},
        {'args': [{'end': 23, 'op': 'session', 'start': 1},
          {'a': {'src': 'close'},
           'b': {'n': 4, 'name': 'donchian_low', 'op': 'ind'},
           'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_mm_vwap_pullback_84bfe93b(df):
    """Generated from 'VWAP pullback with reversal candle'. derived=True.
    Citations: VWAP pullback with reversal candle <master_mind_of_day_trading_how_to_make_money_in_intraday_trading.txt> p.97"""
    return _dsl.build(
        df,
        {'args': [{'end': 23, 'op': 'session', 'start': 1},
          {'dir': 1, 'op': 'candle', 'pattern': 'engulfing'},
          {'a': {'src': 'low'}, 'b': {'name': 'vwap', 'op': 'ind'}, 'op': 'lte'},
          {'a': {'src': 'close'}, 'b': {'name': 'vwap', 'op': 'ind'}, 'op': 'gte'}],
 'op': 'and'},
        {'args': [{'end': 23, 'op': 'session', 'start': 1},
          {'dir': -1, 'op': 'candle', 'pattern': 'engulfing'},
          {'a': {'src': 'high'}, 'b': {'name': 'vwap', 'op': 'ind'}, 'op': 'gte'},
          {'a': {'src': 'close'}, 'b': {'name': 'vwap', 'op': 'ind'}, 'op': 'lte'}],
 'op': 'and'},
    )


def strategy_gen_mmea_50pct_first_test_long_74dfb048(df):
    """Generated from 'Measured-move 50% first-test'. derived=True.
    Citations: Measured-move 50% first-test <trading_the_measured_move_a_path_to_trading_success_in_a_world_of.txt> p.34-115"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 50, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'},
          {'a': {'src': 'low'},
           'b': {'a': {'n': 40, 'name': 'donchian_low', 'op': 'ind'},
                 'b': {'a': {'a': {'n': 40, 'name': 'donchian_high', 'op': 'ind'},
                             'b': {'n': 40, 'name': 'donchian_low', 'op': 'ind'},
                             'op': 'sub'},
                       'b': {'const': 0.5},
                       'op': 'mul'},
                 'op': 'add'},
           'op': 'lte'}],
 'op': 'and'},
        {'const': 0},
    )


def strategy_gen_mmea_618_failure_c3b01a85(df):
    """Generated from '61.8% measured-move failure reversal'. derived=True.
    Citations: 61.8% measured-move failure reversal <trading_the_measured_move_a_path_to_trading_success_in_a_world_of.txt> p"""
    return _dsl.build(
        df,
        {'a': {'src': 'close'},
 'b': {'a': {'n': 40, 'name': 'donchian_high', 'op': 'ind'},
       'b': {'a': {'a': {'n': 40, 'name': 'donchian_high', 'op': 'ind'},
                   'b': {'n': 40, 'name': 'donchian_low', 'op': 'ind'},
                   'op': 'sub'},
             'b': {'const': 0.382},
             'op': 'mul'},
       'op': 'sub'},
 'op': 'gt'},
        {'a': {'src': 'close'},
 'b': {'a': {'n': 40, 'name': 'donchian_low', 'op': 'ind'},
       'b': {'a': {'a': {'n': 40, 'name': 'donchian_high', 'op': 'ind'},
                   'b': {'n': 40, 'name': 'donchian_low', 'op': 'ind'},
                   'op': 'sub'},
             'b': {'const': 0.382},
             'op': 'mul'},
       'op': 'add'},
 'op': 'lt'},
    )


def strategy_gen_mmea_second_test_ca4baf69(df):
    """Generated from 'Measured-move second-test fade'. derived=True.
    Citations: Measured-move second-test fade <trading_the_measured_move_a_path_to_trading_success_in_a_world_of.txt> p.115-1"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'low'},
           'b': {'a': {'a': {'src': 'low'}, 'n': 1, 'op': 'lag'},
                 'b': {'a': {'n': 14, 'name': 'atr', 'op': 'ind'},
                       'b': {'const': 0.25},
                       'op': 'mul'},
                 'op': 'add'},
           'op': 'lte'},
          {'a': {'src': 'close'}, 'b': {'a': {'src': 'low'}, 'n': 1, 'op': 'lag'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'high'},
           'b': {'a': {'a': {'src': 'high'}, 'n': 1, 'op': 'lag'},
                 'b': {'a': {'n': 14, 'name': 'atr', 'op': 'ind'},
                       'b': {'const': 0.25},
                       'op': 'mul'},
                 'op': 'sub'},
           'op': 'gte'},
          {'a': {'src': 'close'},
           'b': {'a': {'src': 'high'}, 'n': 1, 'op': 'lag'},
           'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_mmea_trend_break_next_b9da3ca5(df):
    """Generated from 'Measured-move trend break, enter next MM'. derived=True.
    Citations: Measured-move trend break, enter next MM <trading_the_measured_move_a_path_to_trading_success_in_a_world_of.tx"""
    return _dsl.build(
        df,
        {'a': {'src': 'close'},
 'b': {'n': 20, 'name': 'donchian_high', 'op': 'ind'},
 'op': 'cross_above'},
        {'a': {'src': 'close'},
 'b': {'n': 20, 'name': 'donchian_low', 'op': 'ind'},
 'op': 'cross_below'},
    )


def strategy_gen_psar_ma_cross_reversal_4e21a7c3(df):
    """Generated from 'Parabolic SAR flip + 20/40 EMA cross reversal'. derived=True.
    Citations: Parabolic SAR flip + 20/40 EMA cross reversal <report_parabolic_sar_trading_strategy.txt> p.5-10"""
    return _dsl.build(
        df,
        {'args': [{'a': {'name': 'psar', 'op': 'ind'}, 'b': {'src': 'close'}, 'op': 'lt'},
          {'a': {'n': 20, 'name': 'ema', 'op': 'ind'},
           'b': {'n': 40, 'name': 'ema', 'op': 'ind'},
           'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'name': 'psar', 'op': 'ind'}, 'b': {'src': 'close'}, 'op': 'gt'},
          {'a': {'n': 20, 'name': 'ema', 'op': 'ind'},
           'b': {'n': 40, 'name': 'ema', 'op': 'ind'},
           'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_pv_3bar_orb_reversal_7a1c1f89(df):
    """Generated from 'Three-bar opening-range reversal'. derived=True.
    Citations: Three-bar opening-range reversal <pivots_patterns_and_intraday_swing_trades_derivatives_analysis.txt> p.33-35"""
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
          {'a': {'src': 'close'}, 'b': {'a': {'src': 'low'}, 'n': 2, 'op': 'lag'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_pv_ema_trampoline_89_200_7db7d162(df):
    """Generated from '89/200 EMA trampoline (no-cross pullback)'. derived=True.
    Citations: 89/200 EMA trampoline (no-cross pullback) <pivots_patterns_and_intraday_swing_trades_derivatives_analysis.txt>"""
    return _dsl.build(
        df,
        {'args': [{'a': {'n': 89, 'name': 'ema', 'op': 'ind'},
           'b': {'n': 200, 'name': 'ema', 'op': 'ind'},
           'op': 'gt'},
          {'a': {'a': {'a': {'n': 89, 'name': 'ema', 'op': 'ind'},
                       'b': {'n': 200, 'name': 'ema', 'op': 'ind'},
                       'op': 'sub'},
                 'b': {'src': 'close'},
                 'op': 'div'},
           'b': {'const': 0.01},
           'op': 'lt'},
          {'a': {'src': 'low'}, 'b': {'n': 200, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'n': 200, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'n': 89, 'name': 'ema', 'op': 'ind'},
           'b': {'n': 200, 'name': 'ema', 'op': 'ind'},
           'op': 'lt'},
          {'a': {'a': {'a': {'n': 200, 'name': 'ema', 'op': 'ind'},
                       'b': {'n': 89, 'name': 'ema', 'op': 'ind'},
                       'op': 'sub'},
                 'b': {'src': 'close'},
                 'op': 'div'},
           'b': {'const': 0.01},
           'op': 'lt'},
          {'a': {'src': 'high'}, 'b': {'n': 200, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'n': 200, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_pv_fade_prev_day_break_50fc5a47(df):
    """Generated from 'Fade the initial prior-day extreme break'. derived=True.
    Citations: Fade the initial prior-day extreme break <pivots_patterns_and_intraday_swing_trades_derivatives_analysis.txt> """
    return _dsl.build(
        df,
        {'a': {'src': 'close'}, 'b': {'op': 'prev_day_low'}, 'op': 'cross_above'},
        {'a': {'src': 'close'}, 'b': {'op': 'prev_day_high'}, 'op': 'cross_below'},
    )


def strategy_gen_pv_kilroy_orb_reclaim_eaec6382(df):
    """Generated from 'Midday ORB spike-and-reclaim (Kilroy)'. derived=True.
    Citations: Midday ORB spike-and-reclaim (Kilroy) <pivots_patterns_and_intraday_swing_trades_derivatives_analysis.txt> p.4"""
    return _dsl.build(
        df,
        {'args': [{'end': 20, 'op': 'session', 'start': 15},
          {'a': {'src': 'low'},
           'b': {'n': 12, 'name': 'donchian_low', 'op': 'ind'},
           'op': 'lt'},
          {'a': {'src': 'close'},
           'b': {'n': 12, 'name': 'donchian_low', 'op': 'ind'},
           'op': 'gt'}],
 'op': 'and'},
        {'args': [{'end': 20, 'op': 'session', 'start': 15},
          {'a': {'src': 'high'},
           'b': {'n': 12, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'gt'},
          {'a': {'src': 'close'},
           'b': {'n': 12, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_pv_midday_channel_breakout_9635eab9(df):
    """Generated from 'Midday channel-contraction breakout'. derived=True.
    Citations: Midday channel-contraction breakout <pivots_patterns_and_intraday_swing_trades_derivatives_analysis.txt> p.158"""
    return _dsl.build(
        df,
        {'args': [{'end': 19, 'op': 'session', 'start': 15},
          {'a': {'a': {'a': {'n': 20, 'name': 'donchian_high', 'op': 'ind'},
                       'b': {'n': 20, 'name': 'donchian_low', 'op': 'ind'},
                       'op': 'sub'},
                 'b': {'src': 'close'},
                 'op': 'div'},
           'b': {'const': 0.005},
           'op': 'lt'},
          {'a': {'src': 'close'},
           'b': {'n': 20, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'gt'}],
 'op': 'and'},
        {'args': [{'end': 19, 'op': 'session', 'start': 15},
          {'a': {'a': {'a': {'n': 20, 'name': 'donchian_high', 'op': 'ind'},
                       'b': {'n': 20, 'name': 'donchian_low', 'op': 'ind'},
                       'op': 'sub'},
                 'b': {'src': 'close'},
                 'op': 'div'},
           'b': {'const': 0.005},
           'op': 'lt'},
          {'a': {'src': 'close'},
           'b': {'n': 20, 'name': 'donchian_low', 'op': 'ind'},
           'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_pv_orb_matched_extremes_7dbef375(df):
    """Generated from 'Matched-extreme opening-range reversal'. derived=True.
    Citations: Matched-extreme opening-range reversal <pivots_patterns_and_intraday_swing_trades_derivatives_analysis.txt> p."""
    return _dsl.build(
        df,
        {'args': [{'end': 14, 'op': 'session', 'start': 13},
          {'a': {'a': {'src': 'low'},
                 'b': {'a': {'src': 'low'}, 'n': 1, 'op': 'lag'},
                 'op': 'sub'},
           'b': {'const': 0.1},
           'op': 'lt'},
          {'a': {'a': {'a': {'src': 'low'}, 'n': 1, 'op': 'lag'},
                 'b': {'a': {'src': 'low'}, 'n': 2, 'op': 'lag'},
                 'op': 'sub'},
           'b': {'const': 0.1},
           'op': 'lt'},
          {'a': {'src': 'close'},
           'b': {'a': {'src': 'high'}, 'n': 1, 'op': 'lag'},
           'op': 'gt'}],
 'op': 'and'},
        {'args': [{'end': 14, 'op': 'session', 'start': 13},
          {'a': {'a': {'src': 'high'},
                 'b': {'a': {'src': 'high'}, 'n': 1, 'op': 'lag'},
                 'op': 'sub'},
           'b': {'const': 0.1},
           'op': 'lt'},
          {'a': {'a': {'a': {'src': 'high'}, 'n': 1, 'op': 'lag'},
                 'b': {'a': {'src': 'high'}, 'n': 2, 'op': 'lag'},
                 'op': 'sub'},
           'b': {'const': 0.1},
           'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'a': {'src': 'low'}, 'n': 1, 'op': 'lag'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_pv_orb_pennant_breakout_e81fa773(df):
    """Generated from 'Opening pennant bracket breakout'. derived=True.
    Citations: Opening pennant bracket breakout <pivots_patterns_and_intraday_swing_trades_derivatives_analysis.txt> p.36-37"""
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


def strategy_gen_pv_pre_breakout_pause_d1a91baf(df):
    """Generated from 'Post-breakout pause bar continuation'. derived=True.
    Citations: Post-breakout pause bar continuation <pivots_patterns_and_intraday_swing_trades_derivatives_analysis.txt> p.14"""
    return _dsl.build(
        df,
        {'args': [{'a': {'a': {'src': 'close'}, 'n': 2, 'op': 'lag'},
           'b': {'a': {'src': 'close'}, 'n': 3, 'op': 'lag'},
           'op': 'gt'},
          {'a': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'src': 'open'}, 'n': 1, 'op': 'lag'},
           'op': 'lt'},
          {'a': {'src': 'close'},
           'b': {'a': {'src': 'high'}, 'n': 1, 'op': 'lag'},
           'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'a': {'src': 'close'}, 'n': 2, 'op': 'lag'},
           'b': {'a': {'src': 'close'}, 'n': 3, 'op': 'lag'},
           'op': 'lt'},
          {'a': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'src': 'open'}, 'n': 1, 'op': 'lag'},
           'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'a': {'src': 'low'}, 'n': 1, 'op': 'lag'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_pv_stoch_split_reversal_5e5850ee(df):
    """Generated from 'Stochastic split momentum reversal'. derived=True.
    Citations: Stochastic split momentum reversal <pivots_patterns_and_intraday_swing_trades_derivatives_analysis.txt> p.136-"""
    return _dsl.build(
        df,
        {'args': [{'a': {'k': 3, 'n': 14, 'name': 'stoch_k', 'op': 'ind'},
           'b': {'d': 7, 'k': 3, 'n': 14, 'name': 'stoch_d', 'op': 'ind'},
           'op': 'cross_above'},
          {'a': {'a': {'k': 3, 'n': 14, 'name': 'stoch_k', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'b': {'const': 20.0},
           'op': 'lt'}],
 'op': 'and'},
        {'args': [{'a': {'k': 3, 'n': 14, 'name': 'stoch_k', 'op': 'ind'},
           'b': {'d': 7, 'k': 3, 'n': 14, 'name': 'stoch_d', 'op': 'ind'},
           'op': 'cross_below'},
          {'a': {'a': {'k': 3, 'n': 14, 'name': 'stoch_k', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'b': {'const': 80.0},
           'op': 'gt'}],
 'op': 'and'},
    )


def strategy_gen_pw_abcd_confirmation_5108eb20(df):
    """Generated from 'AB=CD completion with confirmation bar'. derived=True.
    Citations: AB=CD completion with confirmation bar <trade_what_you_see_how_to_profit_from_pattern_recognition_by_larry.txt"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'low'},
           'b': {'n': 20, 'name': 'donchian_low', 'op': 'ind'},
           'op': 'lt'},
          {'args': [{'dir': 1, 'op': 'candle', 'pattern': 'pin'},
                    {'dir': 1, 'op': 'candle', 'pattern': 'engulfing'}],
           'op': 'or'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'high'},
           'b': {'n': 20, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'gt'},
          {'args': [{'dir': -1, 'op': 'candle', 'pattern': 'pin'},
                    {'dir': -1, 'op': 'candle', 'pattern': 'engulfing'}],
           'op': 'or'}],
 'op': 'and'},
    )


def strategy_gen_pw_double_bottom_reclaim_b0de5ff4(df):
    """Generated from 'Double bottom stop-run reclaim'. derived=True.
    Citations: Double bottom stop-run reclaim <trade_what_you_see_how_to_profit_from_pattern_recognition_by_larry.txt> p.129-"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'low'},
           'b': {'n': 20, 'name': 'donchian_low', 'op': 'ind'},
           'op': 'lte'},
          {'a': {'src': 'close'}, 'b': {'a': {'src': 'low'}, 'n': 1, 'op': 'lag'}, 'op': 'gt'},
          {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
           'b': {'a': {'n': 14, 'name': 'atr', 'op': 'ind'}, 'b': {'const': 2.0}, 'op': 'mul'},
           'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'high'},
           'b': {'n': 20, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'gte'},
          {'a': {'src': 'close'}, 'b': {'a': {'src': 'high'}, 'n': 1, 'op': 'lag'}, 'op': 'lt'},
          {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
           'b': {'a': {'n': 14, 'name': 'atr', 'op': 'ind'}, 'b': {'const': 2.0}, 'op': 'mul'},
           'op': 'gt'}],
 'op': 'and'},
    )


def strategy_gen_pw_gartley_trend_retest_363b7674(df):
    """Generated from 'Gartley 222 with-trend retest'. derived=True.
    Citations: Gartley 222 with-trend retest <trade_what_you_see_how_to_profit_from_pattern_recognition_by_larry.txt> p.71-78"""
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


def strategy_gen_pw_nr7_breakout_8ecf75bd(df):
    """Generated from 'NR7 breakout'. derived=True.
    Citations: NR7 breakout <trade_what_you_see_how_to_profit_from_pattern_recognition_by_larry.txt> p.146"""
    return _dsl.build(
        df,
        {'args': [{'a': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 1,
                 'op': 'lag'},
           'b': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 2,
                 'op': 'lag'},
           'op': 'lt'},
          {'a': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 1,
                 'op': 'lag'},
           'b': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 3,
                 'op': 'lag'},
           'op': 'lt'},
          {'a': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 1,
                 'op': 'lag'},
           'b': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 4,
                 'op': 'lag'},
           'op': 'lt'},
          {'a': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 1,
                 'op': 'lag'},
           'b': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 5,
                 'op': 'lag'},
           'op': 'lt'},
          {'a': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 1,
                 'op': 'lag'},
           'b': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 6,
                 'op': 'lag'},
           'op': 'lt'},
          {'a': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 1,
                 'op': 'lag'},
           'b': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 7,
                 'op': 'lag'},
           'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'op': 'prev_day_high'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 1,
                 'op': 'lag'},
           'b': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 2,
                 'op': 'lag'},
           'op': 'lt'},
          {'a': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 1,
                 'op': 'lag'},
           'b': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 3,
                 'op': 'lag'},
           'op': 'lt'},
          {'a': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 1,
                 'op': 'lag'},
           'b': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 4,
                 'op': 'lag'},
           'op': 'lt'},
          {'a': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 1,
                 'op': 'lag'},
           'b': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 5,
                 'op': 'lag'},
           'op': 'lt'},
          {'a': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 1,
                 'op': 'lag'},
           'b': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 6,
                 'op': 'lag'},
           'op': 'lt'},
          {'a': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 1,
                 'op': 'lag'},
           'b': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 7,
                 'op': 'lag'},
           'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'op': 'prev_day_low'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_pw_opening_price_retracement_fe8a4e37(df):
    """Generated from 'Opening-price pullback continuation'. derived=True.
    Citations: Opening-price pullback continuation <trade_what_you_see_how_to_profit_from_pattern_recognition_by_larry.txt> p"""
    return _dsl.build(
        df,
        {'args': [{'end': 12, 'op': 'session', 'start': 1},
          {'a': {'src': 'close'}, 'b': {'name': 'vwap', 'op': 'ind'}, 'op': 'gt'},
          {'args': [{'dir': 1, 'op': 'candle', 'pattern': 'pin'},
                    {'dir': 1, 'op': 'candle', 'pattern': 'engulfing'}],
           'op': 'or'}],
 'op': 'and'},
        {'args': [{'end': 12, 'op': 'session', 'start': 1},
          {'a': {'src': 'close'}, 'b': {'name': 'vwap', 'op': 'ind'}, 'op': 'lt'},
          {'args': [{'dir': -1, 'op': 'candle', 'pattern': 'pin'},
                    {'dir': -1, 'op': 'candle', 'pattern': 'engulfing'}],
           'op': 'or'}],
 'op': 'and'},
    )


def strategy_gen_pw_three_drives_fade_767af37e(df):
    """Generated from 'Three drives to a fresh extreme, fade'. derived=True.
    Citations: Three drives to a fresh extreme, fade <trade_what_you_see_how_to_profit_from_pattern_recognition_by_larry.txt>"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'},
           'b': {'n': 10, 'name': 'donchian_low', 'op': 'ind'},
           'op': 'lt'},
          {'a': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'n': 10, 'name': 'donchian_low', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'lt'},
          {'args': [{'dir': 1, 'op': 'candle', 'pattern': 'pin'},
                    {'dir': 1, 'op': 'candle', 'pattern': 'engulfing'}],
           'op': 'or'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'},
           'b': {'n': 10, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'gt'},
          {'a': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'n': 10, 'name': 'donchian_high', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'gt'},
          {'args': [{'dir': -1, 'op': 'candle', 'pattern': 'pin'},
                    {'dir': -1, 'op': 'candle', 'pattern': 'engulfing'}],
           'op': 'or'}],
 'op': 'and'},
    )


def strategy_gen_pw_trend_day_pullback_d3e69234(df):
    """Generated from 'Trend-day shallow pullback continuation'. derived=True.
    Citations: Trend-day shallow pullback continuation <trade_what_you_see_how_to_profit_from_pattern_recognition_by_larry.tx"""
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


def strategy_gen_r_schabacker_technical_analysis_and_stoc_breakou_fa84d9fb(df):
    """Generated from 'R Schabacker Technical Analysis and Stock Market Profits Har — breakout'. derived=True.
    Citations: R Schabacker Technical Analysis and Stock Market Profits Harriman <R_Schabacker_Technical_Analysis_and_Stock_M; R Schabacker Technical Analysis and Stock Market Profits Harriman <R_Schabacker_Technical_Analysis_and_Stock_M; R Schabacker Technical Analysis and Stock Market Profits Harriman <R_Schabacker_Technical_Analysis_and_Stock_M"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'},
           'b': {'n': 15, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'gt'},
          {'mult': 1.1, 'n': 20, 'op': 'volume_confirm'}],
 'op': 'and'},
        {'a': {'src': 'close'}, 'b': {'n': 15, 'name': 'donchian_low', 'op': 'ind'}, 'op': 'lt'},
    )


def strategy_gen_r_schabacker_technical_analysis_and_stoc_fvg_0_e67505e8(df):
    """Generated from 'R Schabacker Technical Analysis and Stock Market Profits Har — fvg'. derived=True.
    Citations: R Schabacker Technical Analysis and Stock Market Profits Harriman <R_Schabacker_Technical_Analysis_and_Stock_M; R Schabacker Technical Analysis and Stock Market Profits Harriman <R_Schabacker_Technical_Analysis_and_Stock_M; R Schabacker Technical Analysis and Stock Market Profits Harriman <R_Schabacker_Technical_Analysis_and_Stock_M"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'},
           'b': {'n': 15, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'gt'},
          {'dir': 1, 'op': 'fvg'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'},
           'b': {'n': 15, 'name': 'donchian_low', 'op': 'ind'},
           'op': 'lt'},
          {'dir': -1, 'op': 'fvg'}],
 'op': 'and'},
    )


def strategy_gen_r_schabacker_technical_analysis_and_stoc_mean_re_1ec7f1b5(df):
    """Generated from 'R Schabacker Technical Analysis and Stock Market Profits Har — mean_reversion'. derived=True.
    Citations: R Schabacker Technical Analysis and Stock Market Profits Harriman <R_Schabacker_Technical_Analysis_and_Stock_M; R Schabacker Technical Analysis and Stock Market Profits Harriman <R_Schabacker_Technical_Analysis_and_Stock_M; R Schabacker Technical Analysis and Stock Market Profits Harriman <R_Schabacker_Technical_Analysis_and_Stock_M"""
    return _dsl.build(
        df,
        {'args': [{'a': {'n': 4, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 20.0}, 'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'n': 250, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'n': 4, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 80.0}, 'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'n': 250, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_r_schabacker_technical_analysis_and_stoc_momentu_348a00c4(df):
    """Generated from 'R Schabacker Technical Analysis and Stock Market Profits Har — momentum'. derived=True.
    Citations: R Schabacker Technical Analysis and Stock Market Profits Harriman <R_Schabacker_Technical_Analysis_and_Stock_M; R Schabacker Technical Analysis and Stock Market Profits Harriman <R_Schabacker_Technical_Analysis_and_Stock_M; R Schabacker Technical Analysis and Stock Market Profits Harriman <R_Schabacker_Technical_Analysis_and_Stock_M"""
    return _dsl.build(
        df,
        {'args': [{'a': {'n': 10, 'name': 'roc', 'op': 'ind'}, 'b': {'const': 0}, 'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'n': 30, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'n': 10, 'name': 'roc', 'op': 'ind'}, 'b': {'const': 0}, 'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'n': 30, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_r_schabacker_technical_analysis_and_stoc_range_f_77e66909(df):
    """Generated from 'R Schabacker Technical Analysis and Stock Market Profits Har — range_fade'. derived=True.
    Citations: R Schabacker Technical Analysis and Stock Market Profits Harriman <R_Schabacker_Technical_Analysis_and_Stock_M; R Schabacker Technical Analysis and Stock Market Profits Harriman <R_Schabacker_Technical_Analysis_and_Stock_M; R Schabacker Technical Analysis and Stock Market Profits Harriman <R_Schabacker_Technical_Analysis_and_Stock_M"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'},
           'b': {'k': 2.0, 'n': 20, 'name': 'bb_lower', 'op': 'ind'},
           'op': 'lt'},
          {'a': {'n': 4, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 20.0}, 'op': 'lt'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'},
           'b': {'k': 2.0, 'n': 20, 'name': 'bb_upper', 'op': 'ind'},
           'op': 'gt'},
          {'a': {'n': 4, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 80.0}, 'op': 'gt'}],
 'op': 'and'},
    )


def strategy_gen_r_schabacker_technical_analysis_and_stoc_trend_0_00aa1e99(df):
    """Generated from 'R Schabacker Technical Analysis and Stock Market Profits Har — trend'. derived=True.
    Citations: R Schabacker Technical Analysis and Stock Market Profits Harriman <R_Schabacker_Technical_Analysis_and_Stock_M; R Schabacker Technical Analysis and Stock Market Profits Harriman <R_Schabacker_Technical_Analysis_and_Stock_M; R Schabacker Technical Analysis and Stock Market Profits Harriman <R_Schabacker_Technical_Analysis_and_Stock_M"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 30, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'n': 250, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 30, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'n': 250, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_r_schabacker_technical_analysis_and_stoc_trend_p_b4faf681(df):
    """Generated from 'R Schabacker Technical Analysis and Stock Market Profits Har — trend_pullback'. derived=True.
    Citations: R Schabacker Technical Analysis and Stock Market Profits Harriman <R_Schabacker_Technical_Analysis_and_Stock_M; R Schabacker Technical Analysis and Stock Market Profits Harriman <R_Schabacker_Technical_Analysis_and_Stock_M; R Schabacker Technical Analysis and Stock Market Profits Harriman <R_Schabacker_Technical_Analysis_and_Stock_M"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 250, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'},
          {'a': {'src': 'low'}, 'b': {'n': 30, 'name': 'ema', 'op': 'ind'}, 'op': 'lte'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 250, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'},
          {'a': {'src': 'high'}, 'b': {'n': 30, 'name': 'ema', 'op': 'ind'}, 'op': 'gte'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_scal_bb_fade_retrace_aac62d96(df):
    """Generated from 'Bollinger band touch retrace (range)'. derived=True.
    Citations: Bollinger band touch retrace (range) <scalping_trading_top_5_strategies_making_money_with_the_ultimate.txt> p."""
    return _dsl.build(
        df,
        {'args': [{'a': {'a': {'src': 'low'}, 'n': 1, 'op': 'lag'},
           'b': {'k': 2.0, 'n': 20, 'name': 'bb_lower', 'op': 'ind'},
           'op': 'lte'},
          {'a': {'src': 'close'},
           'b': {'k': 2.0, 'n': 20, 'name': 'bb_lower', 'op': 'ind'},
           'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'a': {'src': 'high'}, 'n': 1, 'op': 'lag'},
           'b': {'k': 2.0, 'n': 20, 'name': 'bb_upper', 'op': 'ind'},
           'op': 'gte'},
          {'a': {'src': 'close'},
           'b': {'k': 2.0, 'n': 20, 'name': 'bb_upper', 'op': 'ind'},
           'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_scal_ema50_100_stoch_983db43a(df):
    """Generated from '50/100 EMA trend with stochastic 20/80 reset'. derived=True.
    Citations: 50/100 EMA trend with stochastic 20/80 reset <scalping_trading_top_5_strategies_making_money_with_the_ultimate"""
    return _dsl.build(
        df,
        {'args': [{'a': {'n': 50, 'name': 'ema', 'op': 'ind'},
           'b': {'n': 100, 'name': 'ema', 'op': 'ind'},
           'op': 'gt'},
          {'a': {'k': 3, 'n': 5, 'name': 'stoch_k', 'op': 'ind'},
           'b': {'const': 20.0},
           'op': 'cross_above'}],
 'op': 'and'},
        {'args': [{'a': {'n': 50, 'name': 'ema', 'op': 'ind'},
           'b': {'n': 100, 'name': 'ema', 'op': 'ind'},
           'op': 'lt'},
          {'a': {'k': 3, 'n': 5, 'name': 'stoch_k', 'op': 'ind'},
           'b': {'const': 80.0},
           'op': 'cross_below'}],
 'op': 'and'},
    )


def strategy_gen_scal_ema8_34_momentum_0cfbf0ee(df):
    """Generated from '8/34 EMA momentum re-cross'. derived=True.
    Citations: 8/34 EMA momentum re-cross <scalping_trading_top_5_strategies_making_money_with_the_ultimate.txt> p.32-35"""
    return _dsl.build(
        df,
        {'args': [{'a': {'n': 8, 'name': 'ema', 'op': 'ind'},
           'b': {'n': 34, 'name': 'ema', 'op': 'ind'},
           'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'n': 34, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'},
          {'a': {'src': 'close'},
           'b': {'n': 8, 'name': 'ema', 'op': 'ind'},
           'op': 'cross_above'}],
 'op': 'and'},
        {'args': [{'a': {'n': 8, 'name': 'ema', 'op': 'ind'},
           'b': {'n': 34, 'name': 'ema', 'op': 'ind'},
           'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'n': 34, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'},
          {'a': {'src': 'close'},
           'b': {'n': 8, 'name': 'ema', 'op': 'ind'},
           'op': 'cross_below'}],
 'op': 'and'},
    )


def strategy_gen_scal_macd_stoch_pullback_b2b92098(df):
    """Generated from 'MACD histogram dip + stochastic reset'. derived=True.
    Citations: MACD histogram dip + stochastic reset <scalping_trading_top_5_strategies_making_money_with_the_ultimate.txt> p"""
    return _dsl.build(
        df,
        {'args': [{'a': {'a': {'fast': 12, 'name': 'macd', 'op': 'ind', 'signal': 9, 'slow': 26},
                 'b': {'fast': 12, 'name': 'macd_signal', 'op': 'ind', 'signal': 9, 'slow': 26},
                 'op': 'sub'},
           'b': {'const': 0.0},
           'op': 'gt'},
          {'a': {'a': {'fast': 12, 'name': 'macd', 'op': 'ind', 'signal': 9, 'slow': 26},
                 'b': {'fast': 12, 'name': 'macd_signal', 'op': 'ind', 'signal': 9, 'slow': 26},
                 'op': 'sub'},
           'b': {'a': {'a': {'fast': 12, 'name': 'macd', 'op': 'ind', 'signal': 9, 'slow': 26},
                       'b': {'fast': 12,
                             'name': 'macd_signal',
                             'op': 'ind',
                             'signal': 9,
                             'slow': 26},
                       'op': 'sub'},
                 'n': 1,
                 'op': 'lag'},
           'op': 'gt'},
          {'a': {'a': {'a': {'fast': 12, 'name': 'macd', 'op': 'ind', 'signal': 9, 'slow': 26},
                       'b': {'fast': 12,
                             'name': 'macd_signal',
                             'op': 'ind',
                             'signal': 9,
                             'slow': 26},
                       'op': 'sub'},
                 'n': 1,
                 'op': 'lag'},
           'b': {'a': {'a': {'fast': 12, 'name': 'macd', 'op': 'ind', 'signal': 9, 'slow': 26},
                       'b': {'fast': 12,
                             'name': 'macd_signal',
                             'op': 'ind',
                             'signal': 9,
                             'slow': 26},
                       'op': 'sub'},
                 'n': 2,
                 'op': 'lag'},
           'op': 'lt'},
          {'a': {'k': 3, 'n': 14, 'name': 'stoch_k', 'op': 'ind'},
           'b': {'d': 3, 'k': 3, 'n': 14, 'name': 'stoch_d', 'op': 'ind'},
           'op': 'cross_above'},
          {'a': {'a': {'k': 3, 'n': 14, 'name': 'stoch_k', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'b': {'const': 25.0},
           'op': 'lt'}],
 'op': 'and'},
        {'args': [{'a': {'a': {'fast': 12, 'name': 'macd', 'op': 'ind', 'signal': 9, 'slow': 26},
                 'b': {'fast': 12, 'name': 'macd_signal', 'op': 'ind', 'signal': 9, 'slow': 26},
                 'op': 'sub'},
           'b': {'const': 0.0},
           'op': 'lt'},
          {'a': {'a': {'fast': 12, 'name': 'macd', 'op': 'ind', 'signal': 9, 'slow': 26},
                 'b': {'fast': 12, 'name': 'macd_signal', 'op': 'ind', 'signal': 9, 'slow': 26},
                 'op': 'sub'},
           'b': {'a': {'a': {'fast': 12, 'name': 'macd', 'op': 'ind', 'signal': 9, 'slow': 26},
                       'b': {'fast': 12,
                             'name': 'macd_signal',
                             'op': 'ind',
                             'signal': 9,
                             'slow': 26},
                       'op': 'sub'},
                 'n': 1,
                 'op': 'lag'},
           'op': 'lt'},
          {'a': {'a': {'a': {'fast': 12, 'name': 'macd', 'op': 'ind', 'signal': 9, 'slow': 26},
                       'b': {'fast': 12,
                             'name': 'macd_signal',
                             'op': 'ind',
                             'signal': 9,
                             'slow': 26},
                       'op': 'sub'},
                 'n': 1,
                 'op': 'lag'},
           'b': {'a': {'a': {'fast': 12, 'name': 'macd', 'op': 'ind', 'signal': 9, 'slow': 26},
                       'b': {'fast': 12,
                             'name': 'macd_signal',
                             'op': 'ind',
                             'signal': 9,
                             'slow': 26},
                       'op': 'sub'},
                 'n': 2,
                 'op': 'lag'},
           'op': 'gt'},
          {'a': {'k': 3, 'n': 14, 'name': 'stoch_k', 'op': 'ind'},
           'b': {'d': 3, 'k': 3, 'n': 14, 'name': 'stoch_d', 'op': 'ind'},
           'op': 'cross_below'},
          {'a': {'a': {'k': 3, 'n': 14, 'name': 'stoch_k', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'b': {'const': 75.0},
           'op': 'gt'}],
 'op': 'and'},
    )


def strategy_gen_sd_curve_bias_thirds_225f8433(df):
    """Generated from 'Curve-position directional bias (thirds)'. derived=True.
    Citations: Curve-position directional bias (thirds) <supply_and_demand_trading_how_to_master_the_trading_zones_by_frank.t"""
    return _dsl.build(
        df,
        {'args': [{'a': {'a': {'src': 'close'},
                 'b': {'n': 40, 'name': 'donchian_low', 'op': 'ind'},
                 'op': 'sub'},
           'b': {'a': {'const': 0.333},
                 'b': {'a': {'n': 40, 'name': 'donchian_high', 'op': 'ind'},
                       'b': {'n': 40, 'name': 'donchian_low', 'op': 'ind'},
                       'op': 'sub'},
                 'op': 'mul'},
           'op': 'lt'},
          {'args': [{'dir': 1, 'op': 'candle', 'pattern': 'pin'},
                    {'dir': 1, 'op': 'candle', 'pattern': 'engulfing'}],
           'op': 'or'}],
 'op': 'and'},
        {'args': [{'a': {'a': {'src': 'close'},
                 'b': {'n': 40, 'name': 'donchian_low', 'op': 'ind'},
                 'op': 'sub'},
           'b': {'a': {'const': 0.667},
                 'b': {'a': {'n': 40, 'name': 'donchian_high', 'op': 'ind'},
                       'b': {'n': 40, 'name': 'donchian_low', 'op': 'ind'},
                       'op': 'sub'},
                 'op': 'mul'},
           'op': 'gt'},
          {'args': [{'dir': -1, 'op': 'candle', 'pattern': 'pin'},
                    {'dir': -1, 'op': 'candle', 'pattern': 'engulfing'}],
           'op': 'or'}],
 'op': 'and'},
    )


def strategy_gen_sd_ending_gap_reversal_8ebeb5b3(df):
    """Generated from 'Ending gap into opposing zone'. derived=True.
    Citations: Ending gap into opposing zone <supply_and_demand_trading_how_to_master_the_trading_zones_by_frank.txt> p.109-1"""
    return _dsl.build(
        df,
        {'args': [{'a': {'a': {'src': 'open'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'src': 'close'}, 'n': 2, 'op': 'lag'},
           'op': 'lt'},
          {'dir': 1, 'n': 50, 'op': 'trend'},
          {'a': {'src': 'low'},
           'b': {'n': 20, 'name': 'donchian_low', 'op': 'ind'},
           'op': 'lte'},
          {'args': [{'dir': 1, 'op': 'candle', 'pattern': 'pin'},
                    {'dir': 1, 'op': 'candle', 'pattern': 'engulfing'}],
           'op': 'or'}],
 'op': 'and'},
        {'args': [{'a': {'a': {'src': 'open'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'src': 'close'}, 'n': 2, 'op': 'lag'},
           'op': 'gt'},
          {'dir': -1, 'n': 50, 'op': 'trend'},
          {'a': {'src': 'high'},
           'b': {'n': 20, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'gte'},
          {'args': [{'dir': -1, 'op': 'candle', 'pattern': 'pin'},
                    {'dir': -1, 'op': 'candle', 'pattern': 'engulfing'}],
           'op': 'or'}],
 'op': 'and'},
    )


def strategy_gen_sd_flip_zone_retest_1649c442(df):
    """Generated from 'Broken zone flip retest'. derived=True.
    Citations: Broken zone flip retest <supply_and_demand_trading_how_to_master_the_trading_zones_by_frank.txt> p.89-94"""
    return _dsl.build(
        df,
        {'args': [{'a': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'n': 20, 'name': 'donchian_high', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'gt'},
          {'a': {'src': 'low'},
           'b': {'a': {'n': 20, 'name': 'donchian_high', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'lte'},
          {'a': {'src': 'close'},
           'b': {'a': {'n': 20, 'name': 'donchian_high', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'n': 20, 'name': 'donchian_low', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'lt'},
          {'a': {'src': 'high'},
           'b': {'a': {'n': 20, 'name': 'donchian_low', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'gte'},
          {'a': {'src': 'close'},
           'b': {'a': {'n': 20, 'name': 'donchian_low', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_sd_starting_gap_reversal_d97828fb(df):
    """Generated from 'Starting gap counter-trend reversal'. derived=True.
    Citations: Starting gap counter-trend reversal <supply_and_demand_trading_how_to_master_the_trading_zones_by_frank.txt> p"""
    return _dsl.build(
        df,
        {'args': [{'a': {'a': {'src': 'open'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'src': 'close'}, 'n': 2, 'op': 'lag'},
           'op': 'gt'},
          {'dir': -1, 'n': 50, 'op': 'trend'},
          {'a': {'src': 'low'}, 'b': {'a': {'src': 'low'}, 'n': 2, 'op': 'lag'}, 'op': 'lte'},
          {'a': {'src': 'close'},
           'b': {'a': {'src': 'open'}, 'n': 1, 'op': 'lag'},
           'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'a': {'src': 'open'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'src': 'close'}, 'n': 2, 'op': 'lag'},
           'op': 'lt'},
          {'dir': 1, 'n': 50, 'op': 'trend'},
          {'a': {'src': 'high'}, 'b': {'a': {'src': 'high'}, 'n': 2, 'op': 'lag'}, 'op': 'gte'},
          {'a': {'src': 'close'},
           'b': {'a': {'src': 'open'}, 'n': 1, 'op': 'lag'},
           'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_sd_trendline_break_retest_321ec9c7(df):
    """Generated from 'Trendline-break first continuation retest'. derived=True.
    Citations: Trendline-break first continuation retest <supply_and_demand_trading_how_to_master_the_trading_zones_by_frank."""
    return _dsl.build(
        df,
        {'args': [{'dir': -1, 'n': 50, 'op': 'trend'},
          {'a': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'n': 20, 'name': 'donchian_low', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'gt'},
          {'a': {'src': 'high'},
           'b': {'a': {'n': 20, 'name': 'donchian_low', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'gte'},
          {'a': {'src': 'close'},
           'b': {'a': {'n': 20, 'name': 'donchian_low', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'gt'}],
 'op': 'and'},
        {'args': [{'dir': 1, 'n': 50, 'op': 'trend'},
          {'a': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'n': 20, 'name': 'donchian_low', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'lt'},
          {'a': {'src': 'high'},
           'b': {'a': {'n': 20, 'name': 'donchian_low', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'lte'},
          {'a': {'src': 'close'},
           'b': {'a': {'n': 20, 'name': 'donchian_low', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_sd_zone_confirmation_retest_7fc3b4d9(df):
    """Generated from 'Supply/demand zone pierce-and-reject'. derived=True.
    Citations: Supply/demand zone pierce-and-reject <supply_and_demand_trading_how_to_master_the_trading_zones_by_frank.txt> """
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'low'},
           'b': {'n': 20, 'name': 'donchian_low', 'op': 'ind'},
           'op': 'lte'},
          {'a': {'src': 'close'},
           'b': {'n': 20, 'name': 'donchian_low', 'op': 'ind'},
           'op': 'gt'},
          {'args': [{'dir': 1, 'op': 'candle', 'pattern': 'engulfing'},
                    {'dir': 1, 'op': 'candle', 'pattern': 'pin'}],
           'op': 'or'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'high'},
           'b': {'n': 20, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'gte'},
          {'a': {'src': 'close'},
           'b': {'n': 20, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'lt'},
          {'args': [{'dir': -1, 'op': 'candle', 'pattern': 'engulfing'},
                    {'dir': -1, 'op': 'candle', 'pattern': 'pin'}],
           'op': 'or'}],
 'op': 'and'},
    )


def strategy_gen_sd_zone_limit_with_trend_1faaa013(df):
    """Generated from 'With-trend limit at demand/supply zone'. derived=True.
    Citations: With-trend limit at demand/supply zone <supply_and_demand_trading_how_to_master_the_trading_zones_by_frank.txt"""
    return _dsl.build(
        df,
        {'args': [{'dir': 1, 'n': 50, 'op': 'trend'},
          {'a': {'src': 'low'},
           'b': {'n': 20, 'name': 'donchian_low', 'op': 'ind'},
           'op': 'lte'},
          {'dir': 1, 'op': 'candle', 'pattern': 'pin'}],
 'op': 'and'},
        {'args': [{'dir': -1, 'n': 50, 'op': 'trend'},
          {'a': {'src': 'high'},
           'b': {'n': 20, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'gte'},
          {'dir': -1, 'op': 'candle', 'pattern': 'pin'}],
 'op': 'and'},
    )


def strategy_gen_sd_zone_pullback_stoch_b140183d(df):
    """Generated from 'Zone test with washed-out momentum'. derived=True.
    Citations: Zone test with washed-out momentum <supply_and_demand_trading_how_to_master_the_trading_zones_by_frank.txt> p."""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 20, 'name': 'sma', 'op': 'ind'}, 'op': 'gt'},
          {'a': {'k': 3, 'n': 14, 'name': 'stoch_k', 'op': 'ind'},
           'b': {'const': 20.0},
           'op': 'lt'},
          {'a': {'src': 'low'},
           'b': {'n': 20, 'name': 'donchian_low', 'op': 'ind'},
           'op': 'lte'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 20, 'name': 'sma', 'op': 'ind'}, 'op': 'lt'},
          {'a': {'k': 3, 'n': 14, 'name': 'stoch_k', 'op': 'ind'},
           'b': {'const': 80.0},
           'op': 'gt'},
          {'a': {'src': 'high'},
           'b': {'n': 20, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'gte'}],
 'op': 'and'},
    )


def strategy_gen_street_80_20_reversal_3cadc9ff(df):
    """Generated from "80-20's: opposite-extreme day reversal". derived=True.
    Citations: 80-20's: opposite-extreme day reversal <street_smarts_high_probability_short_term_trading_strategies_by.txt> p"""
    return _dsl.build(
        df,
        {'args': [{'a': {'a': {'a': {'a': {'src': 'open'}, 'n': 1, 'op': 'lag'},
                       'b': {'a': {'src': 'low'}, 'n': 1, 'op': 'lag'},
                       'op': 'sub'},
                 'b': {'a': {'a': {'src': 'high'}, 'n': 1, 'op': 'lag'},
                       'b': {'a': {'src': 'low'}, 'n': 1, 'op': 'lag'},
                       'op': 'sub'},
                 'op': 'div'},
           'b': {'const': 0.8},
           'op': 'gte'},
          {'a': {'a': {'a': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
                       'b': {'a': {'src': 'low'}, 'n': 1, 'op': 'lag'},
                       'op': 'sub'},
                 'b': {'a': {'a': {'src': 'high'}, 'n': 1, 'op': 'lag'},
                       'b': {'a': {'src': 'low'}, 'n': 1, 'op': 'lag'},
                       'op': 'sub'},
                 'op': 'div'},
           'b': {'const': 0.2},
           'op': 'lte'},
          {'a': {'src': 'low'}, 'b': {'a': {'src': 'low'}, 'n': 1, 'op': 'lag'}, 'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'a': {'src': 'low'}, 'n': 1, 'op': 'lag'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'a': {'a': {'a': {'src': 'open'}, 'n': 1, 'op': 'lag'},
                       'b': {'a': {'src': 'low'}, 'n': 1, 'op': 'lag'},
                       'op': 'sub'},
                 'b': {'a': {'a': {'src': 'high'}, 'n': 1, 'op': 'lag'},
                       'b': {'a': {'src': 'low'}, 'n': 1, 'op': 'lag'},
                       'op': 'sub'},
                 'op': 'div'},
           'b': {'const': 0.2},
           'op': 'lte'},
          {'a': {'a': {'a': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
                       'b': {'a': {'src': 'low'}, 'n': 1, 'op': 'lag'},
                       'op': 'sub'},
                 'b': {'a': {'a': {'src': 'high'}, 'n': 1, 'op': 'lag'},
                       'b': {'a': {'src': 'low'}, 'n': 1, 'op': 'lag'},
                       'op': 'sub'},
                 'op': 'div'},
           'b': {'const': 0.8},
           'op': 'gte'},
          {'a': {'src': 'high'}, 'b': {'a': {'src': 'high'}, 'n': 1, 'op': 'lag'}, 'op': 'gt'},
          {'a': {'src': 'close'},
           'b': {'a': {'src': 'high'}, 'n': 1, 'op': 'lag'},
           'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_street_adx_gapper_383468a8(df):
    """Generated from 'ADX Gapper: counter-gap with the trend'. derived=True.
    Citations: ADX Gapper: counter-gap with the trend <street_smarts_high_probability_short_term_trading_strategies_by.txt> p"""
    return _dsl.build(
        df,
        {'args': [{'a': {'n': 12, 'name': 'adx', 'op': 'ind'}, 'b': {'const': 30.0}, 'op': 'gt'},
          {'dir': 1, 'n': 28, 'op': 'trend'},
          {'a': {'src': 'open'}, 'b': {'op': 'prev_day_low'}, 'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'op': 'prev_day_low'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'n': 12, 'name': 'adx', 'op': 'ind'}, 'b': {'const': 30.0}, 'op': 'gt'},
          {'dir': -1, 'n': 28, 'op': 'trend'},
          {'a': {'src': 'open'}, 'b': {'op': 'prev_day_high'}, 'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'op': 'prev_day_high'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_street_anti_stoch_hook_a34a4134(df):
    """Generated from 'Anti: stochastic hook continuation'. derived=True.
    Citations: Anti: stochastic hook continuation <street_smarts_high_probability_short_term_trading_strategies_by.txt> p.52-"""
    return _dsl.build(
        df,
        {'args': [{'a': {'d': 10, 'k': 4, 'n': 7, 'name': 'stoch_d', 'op': 'ind'},
           'b': {'a': {'d': 10, 'k': 4, 'n': 7, 'name': 'stoch_d', 'op': 'ind'},
                 'n': 1,
                 'op': 'lag'},
           'op': 'gt'},
          {'a': {'k': 4, 'n': 7, 'name': 'stoch_k', 'op': 'ind'},
           'b': {'a': {'k': 4, 'n': 7, 'name': 'stoch_k', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'gt'},
          {'a': {'a': {'k': 4, 'n': 7, 'name': 'stoch_k', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'k': 4, 'n': 7, 'name': 'stoch_k', 'op': 'ind'}, 'n': 2, 'op': 'lag'},
           'op': 'lt'}],
 'op': 'and'},
        {'args': [{'a': {'d': 10, 'k': 4, 'n': 7, 'name': 'stoch_d', 'op': 'ind'},
           'b': {'a': {'d': 10, 'k': 4, 'n': 7, 'name': 'stoch_d', 'op': 'ind'},
                 'n': 1,
                 'op': 'lag'},
           'op': 'lt'},
          {'a': {'k': 4, 'n': 7, 'name': 'stoch_k', 'op': 'ind'},
           'b': {'a': {'k': 4, 'n': 7, 'name': 'stoch_k', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'lt'},
          {'a': {'a': {'k': 4, 'n': 7, 'name': 'stoch_k', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'k': 4, 'n': 7, 'name': 'stoch_k', 'op': 'ind'}, 'n': 2, 'op': 'lag'},
           'op': 'gt'}],
 'op': 'and'},
    )


def strategy_gen_street_holy_grail_adx_pullback_a4c1caae(df):
    """Generated from 'Holy Grail: ADX trend pullback to 20-EMA'. derived=True.
    Citations: Holy Grail: ADX trend pullback to 20-EMA <street_smarts_high_probability_short_term_trading_strategies_by.txt>"""
    return _dsl.build(
        df,
        {'args': [{'a': {'n': 14, 'name': 'adx', 'op': 'ind'}, 'b': {'const': 30.0}, 'op': 'gt'},
          {'a': {'n': 14, 'name': 'adx', 'op': 'ind'},
           'b': {'a': {'n': 14, 'name': 'adx', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'gt'},
          {'a': {'src': 'low'}, 'b': {'n': 20, 'name': 'ema', 'op': 'ind'}, 'op': 'lte'},
          {'a': {'src': 'close'},
           'b': {'a': {'src': 'high'}, 'n': 1, 'op': 'lag'},
           'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'n': 14, 'name': 'adx', 'op': 'ind'}, 'b': {'const': 30.0}, 'op': 'gt'},
          {'a': {'n': 14, 'name': 'adx', 'op': 'ind'},
           'b': {'a': {'n': 14, 'name': 'adx', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'gt'},
          {'a': {'src': 'high'}, 'b': {'n': 20, 'name': 'ema', 'op': 'ind'}, 'op': 'gte'},
          {'a': {'src': 'close'}, 'b': {'a': {'src': 'low'}, 'n': 1, 'op': 'lag'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_street_id_nr4_breakout_67c21e14(df):
    """Generated from 'ID/NR4 volatility-expansion breakout'. derived=True.
    Citations: ID/NR4 volatility-expansion breakout <street_smarts_high_probability_short_term_trading_strategies_by.txt> p.1"""
    return _dsl.build(
        df,
        {'args': [{'a': {'a': {'src': 'high'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'src': 'high'}, 'n': 2, 'op': 'lag'},
           'op': 'lt'},
          {'a': {'a': {'src': 'low'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'src': 'low'}, 'n': 2, 'op': 'lag'},
           'op': 'gt'},
          {'a': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 1,
                 'op': 'lag'},
           'b': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 2,
                 'op': 'lag'},
           'op': 'lt'},
          {'a': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 1,
                 'op': 'lag'},
           'b': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 3,
                 'op': 'lag'},
           'op': 'lt'},
          {'a': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 1,
                 'op': 'lag'},
           'b': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 4,
                 'op': 'lag'},
           'op': 'lt'},
          {'a': {'src': 'close'},
           'b': {'a': {'src': 'high'}, 'n': 1, 'op': 'lag'},
           'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'a': {'src': 'high'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'src': 'high'}, 'n': 2, 'op': 'lag'},
           'op': 'lt'},
          {'a': {'a': {'src': 'low'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'src': 'low'}, 'n': 2, 'op': 'lag'},
           'op': 'gt'},
          {'a': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 1,
                 'op': 'lag'},
           'b': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 2,
                 'op': 'lag'},
           'op': 'lt'},
          {'a': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 1,
                 'op': 'lag'},
           'b': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 3,
                 'op': 'lag'},
           'op': 'lt'},
          {'a': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 1,
                 'op': 'lag'},
           'b': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 4,
                 'op': 'lag'},
           'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'a': {'src': 'low'}, 'n': 1, 'op': 'lag'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_street_momentum_pinball_b7b5f9f0(df):
    """Generated from 'Momentum Pinball (RSI-2 + range break)'. derived=True.
    Citations: Momentum Pinball (RSI-2 + range break) <street_smarts_high_probability_short_term_trading_strategies_by.txt> p"""
    return _dsl.build(
        df,
        {'args': [{'a': {'a': {'n': 2, 'name': 'rsi', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'b': {'const': 30.0},
           'op': 'lt'},
          {'a': {'src': 'close'},
           'b': {'n': 1, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'a': {'n': 2, 'name': 'rsi', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'b': {'const': 70.0},
           'op': 'gt'},
          {'a': {'src': 'close'},
           'b': {'n': 1, 'name': 'donchian_low', 'op': 'ind'},
           'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_street_turtle_soup_20d_98b5c5eb(df):
    """Generated from 'Turtle Soup: failed 20-day breakout fade'. derived=True.
    Citations: Turtle Soup: failed 20-day breakout fade <street_smarts_high_probability_short_term_trading_strategies_by.txt>"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'low'},
           'b': {'n': 460, 'name': 'donchian_low', 'op': 'ind'},
           'op': 'lt'},
          {'a': {'src': 'close'},
           'b': {'n': 460, 'name': 'donchian_low', 'op': 'ind'},
           'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'high'},
           'b': {'n': 460, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'gt'},
          {'a': {'src': 'close'},
           'b': {'n': 460, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_street_turtle_soup_plus_one_161d5f71(df):
    """Generated from 'Turtle Soup Plus One (day-two failed breakout)'. derived=True.
    Citations: Turtle Soup Plus One (day-two failed breakout) <street_smarts_high_probability_short_term_trading_strategies_b"""
    return _dsl.build(
        df,
        {'args': [{'a': {'a': {'src': 'low'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'n': 460, 'name': 'donchian_low', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'lt'},
          {'a': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'n': 460, 'name': 'donchian_low', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'lt'},
          {'a': {'src': 'low'},
           'b': {'a': {'n': 460, 'name': 'donchian_low', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'lt'},
          {'a': {'src': 'close'},
           'b': {'a': {'n': 460, 'name': 'donchian_low', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'a': {'src': 'high'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'n': 460, 'name': 'donchian_high', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'gt'},
          {'a': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'n': 460, 'name': 'donchian_high', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'gt'},
          {'a': {'src': 'high'},
           'b': {'a': {'n': 460, 'name': 'donchian_high', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'gt'},
          {'a': {'src': 'close'},
           'b': {'a': {'n': 460, 'name': 'donchian_high', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_street_whiplash_gap_reversal_cac5cbc5(df):
    """Generated from 'Whiplash gap reversal'. derived=True.
    Citations: Whiplash gap reversal <street_smarts_high_probability_short_term_trading_strategies_by.txt> p.75"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'open'}, 'b': {'op': 'prev_day_low'}, 'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'gt'},
          {'a': {'a': {'a': {'src': 'close'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'b': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'op': 'div'},
           'b': {'const': 0.5},
           'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'open'}, 'b': {'op': 'prev_day_high'}, 'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'lt'},
          {'a': {'a': {'a': {'src': 'close'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'b': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'op': 'div'},
           'b': {'const': 0.5},
           'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_tools_and_tactics_for_daytrading_breakout_0_759842a6(df):
    """Generated from 'Tools and tactics for Daytrading — breakout'. derived=True.
    Citations: Tools and tactics for Daytrading <Tools_and_tactics_for_Daytrading.pdf> ch.Chapter 19 Conclusion 355 p.345; Tools and tactics for Daytrading <Tools_and_tactics_for_Daytrading.pdf> ch.Chapter 19 Conclusion 355 p.344; Tools and tactics for Daytrading <Tools_and_tactics_for_Daytrading.pdf> ch.Chapter 19 Conclusion 355 p.340"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'},
           'b': {'n': 12, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'gt'},
          {'mult': 1.25, 'n': 20, 'op': 'volume_confirm'}],
 'op': 'and'},
        {'a': {'src': 'close'}, 'b': {'n': 12, 'name': 'donchian_low', 'op': 'ind'}, 'op': 'lt'},
    )


def strategy_gen_tools_and_tactics_for_daytrading_fvg_0_de3e7d80(df):
    """Generated from 'Tools and tactics for Daytrading — fvg'. derived=True.
    Citations: Tools and tactics for Daytrading <Tools_and_tactics_for_Daytrading.pdf> ch.Chapter 19 Conclusion 355 p.308; Tools and tactics for Daytrading <Tools_and_tactics_for_Daytrading.pdf> ch.Chapter 19 Conclusion 355 p.302; Tools and tactics for Daytrading <Tools_and_tactics_for_Daytrading.pdf> ch.Chapter 19 Conclusion 355 p.249"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'},
           'b': {'n': 12, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'gt'},
          {'dir': 1, 'op': 'fvg'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'},
           'b': {'n': 12, 'name': 'donchian_low', 'op': 'ind'},
           'op': 'lt'},
          {'dir': -1, 'op': 'fvg'}],
 'op': 'and'},
    )


def strategy_gen_tools_and_tactics_for_daytrading_mean_reversion__d393399f(df):
    """Generated from 'Tools and tactics for Daytrading — mean_reversion'. derived=True.
    Citations: Tools and tactics for Daytrading <Tools_and_tactics_for_Daytrading.pdf> ch.Chapter 19 Conclusion 355 p.215; Tools and tactics for Daytrading <Tools_and_tactics_for_Daytrading.pdf> ch.Chapter 19 Conclusion 355 p.365; Tools and tactics for Daytrading <Tools_and_tactics_for_Daytrading.pdf> ch.Chapter 19 Conclusion 355 p.257"""
    return _dsl.build(
        df,
        {'args': [{'a': {'n': 3, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 10.0}, 'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'n': 200, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'n': 3, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 90.0}, 'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'n': 200, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_tools_and_tactics_for_daytrading_momentum_0_f3f6f11d(df):
    """Generated from 'Tools and tactics for Daytrading — momentum'. derived=True.
    Citations: Tools and tactics for Daytrading <Tools_and_tactics_for_Daytrading.pdf> ch.Chapter 19 Conclusion 355 p.159; Tools and tactics for Daytrading <Tools_and_tactics_for_Daytrading.pdf> ch.Chapter 19 Conclusion 355 p.139; Tools and tactics for Daytrading <Tools_and_tactics_for_Daytrading.pdf> ch.Chapter 19 Conclusion 355 p.100"""
    return _dsl.build(
        df,
        {'args': [{'a': {'n': 10, 'name': 'roc', 'op': 'ind'}, 'b': {'const': 0}, 'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'n': 40, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'n': 10, 'name': 'roc', 'op': 'ind'}, 'b': {'const': 0}, 'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'n': 40, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_tools_and_tactics_for_daytrading_range_fade_0_e445247a(df):
    """Generated from 'Tools and tactics for Daytrading — range_fade'. derived=True.
    Citations: Tools and tactics for Daytrading <Tools_and_tactics_for_Daytrading.pdf> ch.Chapter 19 Conclusion 355 p.159; Tools and tactics for Daytrading <Tools_and_tactics_for_Daytrading.pdf> ch.Chapter 19 Conclusion 355 p.139; Tools and tactics for Daytrading <Tools_and_tactics_for_Daytrading.pdf> ch.Chapter 19 Conclusion 355 p.100"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'},
           'b': {'k': 2.0, 'n': 20, 'name': 'bb_lower', 'op': 'ind'},
           'op': 'lt'},
          {'a': {'n': 3, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 10.0}, 'op': 'lt'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'},
           'b': {'k': 2.0, 'n': 20, 'name': 'bb_upper', 'op': 'ind'},
           'op': 'gt'},
          {'a': {'n': 3, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 90.0}, 'op': 'gt'}],
 'op': 'and'},
    )


def strategy_gen_tools_and_tactics_for_daytrading_trend_0_a5c90603(df):
    """Generated from 'Tools and tactics for Daytrading — trend'. derived=True.
    Citations: Tools and tactics for Daytrading <Tools_and_tactics_for_Daytrading.pdf> ch.Chapter 19 Conclusion 355 p.270; Tools and tactics for Daytrading <Tools_and_tactics_for_Daytrading.pdf> ch.Chapter 19 Conclusion 355 p.216; Tools and tactics for Daytrading <Tools_and_tactics_for_Daytrading.pdf> ch.Chapter 19 Conclusion 355 p.273"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 40, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'n': 200, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 40, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'n': 200, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_tools_and_tactics_for_daytrading_trend_pullback__6dd9b1b4(df):
    """Generated from 'Tools and tactics for Daytrading — trend_pullback'. derived=True.
    Citations: Tools and tactics for Daytrading <Tools_and_tactics_for_Daytrading.pdf> ch.Chapter 19 Conclusion 355 p.159; Tools and tactics for Daytrading <Tools_and_tactics_for_Daytrading.pdf> ch.Chapter 19 Conclusion 355 p.139; Tools and tactics for Daytrading <Tools_and_tactics_for_Daytrading.pdf> ch.Chapter 19 Conclusion 355 p.100"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 200, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'},
          {'a': {'src': 'low'}, 'b': {'n': 40, 'name': 'ema', 'op': 'ind'}, 'op': 'lte'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 200, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'},
          {'a': {'src': 'high'}, 'b': {'n': 40, 'name': 'ema', 'op': 'ind'}, 'op': 'gte'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_trading_price_action_trends_technical_an_breakou_2ad6ae51(df):
    """Generated from 'Trading Price Action Trends Technical Analysis of Price Char — breakout'. derived=True.
    Citations: Trading Price Action Trends Technical Analysis of Price Charts Bar <Trading_Price_Action_Trends_Technical_Anal; Trading Price Action Trends Technical Analysis of Price Charts Bar <Trading_Price_Action_Trends_Technical_Anal; Trading Price Action Trends Technical Analysis of Price Charts Bar <Trading_Price_Action_Trends_Technical_Anal"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'},
           'b': {'n': 25, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'gt'},
          {'mult': 1.6, 'n': 20, 'op': 'volume_confirm'}],
 'op': 'and'},
        {'a': {'src': 'close'}, 'b': {'n': 25, 'name': 'donchian_low', 'op': 'ind'}, 'op': 'lt'},
    )


def strategy_gen_trading_price_action_trends_technical_an_fvg_0_61279787(df):
    """Generated from 'Trading Price Action Trends Technical Analysis of Price Char — fvg'. derived=True.
    Citations: Trading Price Action Trends Technical Analysis of Price Charts Bar <Trading_Price_Action_Trends_Technical_Anal; Trading Price Action Trends Technical Analysis of Price Charts Bar <Trading_Price_Action_Trends_Technical_Anal; Trading Price Action Trends Technical Analysis of Price Charts Bar <Trading_Price_Action_Trends_Technical_Anal"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'},
           'b': {'n': 25, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'gt'},
          {'dir': 1, 'op': 'fvg'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'},
           'b': {'n': 25, 'name': 'donchian_low', 'op': 'ind'},
           'op': 'lt'},
          {'dir': -1, 'op': 'fvg'}],
 'op': 'and'},
    )


def strategy_gen_trading_price_action_trends_technical_an_mean_re_b4f33a69(df):
    """Generated from 'Trading Price Action Trends Technical Analysis of Price Char — mean_reversion'. derived=True.
    Citations: Trading Price Action Trends Technical Analysis of Price Charts Bar <Trading_Price_Action_Trends_Technical_Anal; Trading Price Action Trends Technical Analysis of Price Charts Bar <Trading_Price_Action_Trends_Technical_Anal; Trading Price Action Trends Technical Analysis of Price Charts Bar <Trading_Price_Action_Trends_Technical_Anal"""
    return _dsl.build(
        df,
        {'args': [{'a': {'n': 2, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 10.0}, 'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'n': 100, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'n': 2, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 90.0}, 'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'n': 100, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_trading_price_action_trends_technical_an_momentu_f4dbeae2(df):
    """Generated from 'Trading Price Action Trends Technical Analysis of Price Char — momentum'. derived=True.
    Citations: Trading Price Action Trends Technical Analysis of Price Charts Bar <Trading_Price_Action_Trends_Technical_Anal; Trading Price Action Trends Technical Analysis of Price Charts Bar <Trading_Price_Action_Trends_Technical_Anal; Trading Price Action Trends Technical Analysis of Price Charts Bar <Trading_Price_Action_Trends_Technical_Anal"""
    return _dsl.build(
        df,
        {'args': [{'a': {'n': 10, 'name': 'roc', 'op': 'ind'}, 'b': {'const': 0}, 'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'n': 10, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'n': 10, 'name': 'roc', 'op': 'ind'}, 'b': {'const': 0}, 'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'n': 10, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_trading_price_action_trends_technical_an_trend_0_d7108538(df):
    """Generated from 'Trading Price Action Trends Technical Analysis of Price Char — trend'. derived=True.
    Citations: Trading Price Action Trends Technical Analysis of Price Charts Bar <Trading_Price_Action_Trends_Technical_Anal; Trading Price Action Trends Technical Analysis of Price Charts Bar <Trading_Price_Action_Trends_Technical_Anal; Trading Price Action Trends Technical Analysis of Price Charts Bar <Trading_Price_Action_Trends_Technical_Anal"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 10, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'n': 100, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 10, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'n': 100, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_trading_price_action_trends_technical_an_trend_p_06a57b9c(df):
    """Generated from 'Trading Price Action Trends Technical Analysis of Price Char — trend_pullback'. derived=True.
    Citations: Trading Price Action Trends Technical Analysis of Price Charts Bar <Trading_Price_Action_Trends_Technical_Anal; Trading Price Action Trends Technical Analysis of Price Charts Bar <Trading_Price_Action_Trends_Technical_Anal; Trading Price Action Trends Technical Analysis of Price Charts Bar <Trading_Price_Action_Trends_Technical_Anal"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 100, 'name': 'ema', 'op': 'ind'}, 'op': 'gt'},
          {'a': {'src': 'low'}, 'b': {'n': 10, 'name': 'ema', 'op': 'ind'}, 'op': 'lte'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 100, 'name': 'ema', 'op': 'ind'}, 'op': 'lt'},
          {'a': {'src': 'high'}, 'b': {'n': 10, 'name': 'ema', 'op': 'ind'}, 'op': 'gte'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_wy_buec_pullback_long_327104cb(df):
    """Generated from 'Wyckoff BUEC (back-up to edge of creek)'. derived=True.
    Citations: Wyckoff BUEC (back-up to edge of creek) <the_wyckoff_methodology_in_depth_how_to_trade_financial_markets.txt> """
    return _dsl.build(
        df,
        {'args': [{'a': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'n': 20, 'name': 'donchian_high', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'gt'},
          {'a': {'src': 'low'}, 'b': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'}, 'op': 'lt'},
          {'a': {'src': 'low'},
           'b': {'n': 20, 'name': 'donchian_low', 'op': 'ind'},
           'op': 'gt'},
          {'a': {'src': 'volume'},
           'b': {'a': {'src': 'volume'}, 'n': 1, 'op': 'lag'},
           'op': 'lt'},
          {'a': {'src': 'volume'},
           'b': {'a': {'src': 'volume'}, 'n': 2, 'op': 'lag'},
           'op': 'lt'}],
 'op': 'and'},
        {'const': 0},
    )


def strategy_gen_wy_control_flip_934ee237(df):
    """Generated from 'Wyckoff reversal-of-movement (control flip)'. derived=True.
    Citations: Wyckoff reversal-of-movement (control flip) <the_wyckoff_methodology_in_depth_how_to_trade_financial_markets.t"""
    return _dsl.build(
        df,
        {'args': [{'a': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'src': 'open'}, 'n': 1, 'op': 'lag'},
           'op': 'lt'},
          {'a': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 1,
                 'op': 'lag'},
           'b': {'a': {'n': 14, 'name': 'atr', 'op': 'ind'}, 'b': {'const': 1.5}, 'op': 'mul'},
           'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'a': {'src': 'high'}, 'n': 1, 'op': 'lag'}, 'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'src': 'open'}, 'n': 1, 'op': 'lag'},
           'op': 'gt'},
          {'a': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
                 'n': 1,
                 'op': 'lag'},
           'b': {'a': {'n': 14, 'name': 'atr', 'op': 'ind'}, 'b': {'const': 1.5}, 'op': 'mul'},
           'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'a': {'src': 'low'}, 'n': 1, 'op': 'lag'}, 'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_wy_sos_bar_long_f5c1317a(df):
    """Generated from 'Wyckoff sign-of-strength bar'. derived=True.
    Citations: Wyckoff sign-of-strength bar <the_wyckoff_methodology_in_depth_how_to_trade_financial_markets.txt> p.162-209"""
    return _dsl.build(
        df,
        {'args': [{'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
           'b': {'a': {'n': 14, 'name': 'atr', 'op': 'ind'}, 'b': {'const': 1.5}, 'op': 'mul'},
           'op': 'gt'},
          {'mult': 1.5, 'n': 20, 'op': 'volume_confirm'},
          {'a': {'src': 'close'},
           'b': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'add'},
                 'b': {'const': 2.0},
                 'op': 'div'},
           'op': 'gt'},
          {'a': {'src': 'close'},
           'b': {'n': 20, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'gt'}],
 'op': 'and'},
        {'const': 0},
    )


def strategy_gen_wy_sow_bar_short_26abff30(df):
    """Generated from 'Wyckoff sign-of-weakness bar'. derived=True.
    Citations: Wyckoff sign-of-weakness bar <the_wyckoff_methodology_in_depth_how_to_trade_financial_markets.txt> p.164-220"""
    return _dsl.build(
        df,
        {'const': 0},
        {'args': [{'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'sub'},
           'b': {'a': {'n': 14, 'name': 'atr', 'op': 'ind'}, 'b': {'const': 1.5}, 'op': 'mul'},
           'op': 'gt'},
          {'mult': 1.5, 'n': 20, 'op': 'volume_confirm'},
          {'a': {'src': 'close'},
           'b': {'a': {'a': {'src': 'high'}, 'b': {'src': 'low'}, 'op': 'add'},
                 'b': {'const': 2.0},
                 'op': 'div'},
           'op': 'lt'},
          {'a': {'src': 'close'},
           'b': {'n': 20, 'name': 'donchian_low', 'op': 'ind'},
           'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_wy_spring_shakeout_long_de03b6dc(df):
    """Generated from 'Wyckoff spring / terminal shakeout'. derived=True.
    Citations: Wyckoff spring / terminal shakeout <the_wyckoff_methodology_in_depth_how_to_trade_financial_markets.txt> p.137"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'low'},
           'b': {'n': 20, 'name': 'donchian_low', 'op': 'ind'},
           'op': 'lt'},
          {'a': {'src': 'close'},
           'b': {'n': 20, 'name': 'donchian_low', 'op': 'ind'},
           'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'gt'}],
 'op': 'and'},
        {'const': 0},
    )


def strategy_gen_wy_spring_test_long_8a2ba54f(df):
    """Generated from 'Wyckoff spring test (no-supply)'. derived=True.
    Citations: Wyckoff spring test (no-supply) <the_wyckoff_methodology_in_depth_how_to_trade_financial_markets.txt> p.130-14"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'low'},
           'b': {'n': 20, 'name': 'donchian_low', 'op': 'ind'},
           'op': 'gt'},
          {'a': {'a': {'src': 'low'},
                 'b': {'n': 20, 'name': 'donchian_low', 'op': 'ind'},
                 'op': 'sub'},
           'b': {'a': {'n': 14, 'name': 'atr', 'op': 'ind'}, 'b': {'const': 0.5}, 'op': 'mul'},
           'op': 'lt'},
          {'a': {'src': 'volume'},
           'b': {'a': {'src': 'volume'}, 'n': 1, 'op': 'lag'},
           'op': 'lt'},
          {'a': {'src': 'volume'},
           'b': {'a': {'src': 'volume'}, 'n': 2, 'op': 'lag'},
           'op': 'lt'}],
 'op': 'and'},
        {'const': 0},
    )


def strategy_gen_wy_utad_short_29f8b69b(df):
    """Generated from 'Wyckoff UTAD (upthrust after distribution)'. derived=True.
    Citations: Wyckoff UTAD (upthrust after distribution) <the_wyckoff_methodology_in_depth_how_to_trade_financial_markets.tx"""
    return _dsl.build(
        df,
        {'const': 0},
        {'args': [{'a': {'src': 'high'},
           'b': {'n': 20, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'gt'},
          {'a': {'src': 'close'},
           'b': {'n': 20, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_wy_utad_test_short_017b5573(df):
    """Generated from 'Wyckoff UTAD test (no-demand)'. derived=True.
    Citations: Wyckoff UTAD test (no-demand) <the_wyckoff_methodology_in_depth_how_to_trade_financial_markets.txt> p.132-200"""
    return _dsl.build(
        df,
        {'const': 0},
        {'args': [{'a': {'src': 'high'},
           'b': {'n': 20, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'lt'},
          {'a': {'a': {'n': 20, 'name': 'donchian_high', 'op': 'ind'},
                 'b': {'src': 'high'},
                 'op': 'sub'},
           'b': {'a': {'n': 14, 'name': 'atr', 'op': 'ind'}, 'b': {'const': 0.5}, 'op': 'mul'},
           'op': 'lt'},
          {'a': {'src': 'volume'},
           'b': {'a': {'src': 'volume'}, 'n': 1, 'op': 'lag'},
           'op': 'lt'},
          {'a': {'src': 'volume'},
           'b': {'a': {'src': 'volume'}, 'n': 2, 'op': 'lag'},
           'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_zl_bb9ema_gap_fade_4cc547db(df):
    """Generated from 'Bollinger 9-EMA gap stop-hunt reversal'. derived=True.
    Citations: Bollinger 9-EMA gap stop-hunt reversal <51_trading_strategies_by_zebra_learn.txt> p.14-29"""
    return _dsl.build(
        df,
        {'args': [{'a': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
           'b': {'n': 9, 'name': 'ema', 'op': 'ind'},
           'op': 'gt'},
          {'a': {'src': 'open'}, 'b': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'}, 'op': 'lt'},
          {'a': {'src': 'low'},
           'b': {'k': 2.0, 'n': 20, 'name': 'bb_lower', 'op': 'ind'},
           'op': 'lte'},
          {'a': {'a': {'n': 9, 'name': 'ema', 'op': 'ind'},
                 'b': {'k': 2.0, 'n': 20, 'name': 'bb_lower', 'op': 'ind'},
                 'op': 'sub'},
           'b': {'a': {'k': 2.0, 'n': 20, 'name': 'bb_upper', 'op': 'ind'},
                 'b': {'n': 9, 'name': 'ema', 'op': 'ind'},
                 'op': 'sub'},
           'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
           'b': {'n': 9, 'name': 'ema', 'op': 'ind'},
           'op': 'lt'},
          {'a': {'src': 'open'}, 'b': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'}, 'op': 'gt'},
          {'a': {'src': 'high'},
           'b': {'k': 2.0, 'n': 20, 'name': 'bb_upper', 'op': 'ind'},
           'op': 'gte'},
          {'a': {'a': {'k': 2.0, 'n': 20, 'name': 'bb_upper', 'op': 'ind'},
                 'b': {'n': 9, 'name': 'ema', 'op': 'ind'},
                 'op': 'sub'},
           'b': {'a': {'n': 9, 'name': 'ema', 'op': 'ind'},
                 'b': {'k': 2.0, 'n': 20, 'name': 'bb_lower', 'op': 'ind'},
                 'op': 'sub'},
           'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_zl_bb_squeeze_breakout_cf9cf555(df):
    """Generated from 'Bollinger squeeze then band breakout'. derived=True.
    Citations: Bollinger squeeze then band breakout <51_trading_strategies_by_zebra_learn.txt> p.64-71"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'},
           'b': {'k': 2.0, 'n': 20, 'name': 'bb_upper', 'op': 'ind'},
           'op': 'gt'},
          {'a': {'a': {'a': {'k': 2.0, 'n': 20, 'name': 'bb_upper', 'op': 'ind'},
                       'b': {'k': 2.0, 'n': 20, 'name': 'bb_lower', 'op': 'ind'},
                       'op': 'sub'},
                 'b': {'src': 'close'},
                 'op': 'div'},
           'b': {'a': {'a': {'a': {'k': 2.0, 'n': 20, 'name': 'bb_upper', 'op': 'ind'},
                             'b': {'k': 2.0, 'n': 20, 'name': 'bb_lower', 'op': 'ind'},
                             'op': 'sub'},
                       'b': {'src': 'close'},
                       'op': 'div'},
                 'n': 1,
                 'op': 'lag'},
           'op': 'gt'},
          {'a': {'a': {'a': {'a': {'k': 2.0, 'n': 20, 'name': 'bb_upper', 'op': 'ind'},
                             'b': {'k': 2.0, 'n': 20, 'name': 'bb_lower', 'op': 'ind'},
                             'op': 'sub'},
                       'b': {'src': 'close'},
                       'op': 'div'},
                 'n': 3,
                 'op': 'lag'},
           'b': {'const': 0.04},
           'op': 'lt'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'},
           'b': {'k': 2.0, 'n': 20, 'name': 'bb_lower', 'op': 'ind'},
           'op': 'lt'},
          {'a': {'a': {'a': {'k': 2.0, 'n': 20, 'name': 'bb_upper', 'op': 'ind'},
                       'b': {'k': 2.0, 'n': 20, 'name': 'bb_lower', 'op': 'ind'},
                       'op': 'sub'},
                 'b': {'src': 'close'},
                 'op': 'div'},
           'b': {'a': {'a': {'a': {'k': 2.0, 'n': 20, 'name': 'bb_upper', 'op': 'ind'},
                             'b': {'k': 2.0, 'n': 20, 'name': 'bb_lower', 'op': 'ind'},
                             'op': 'sub'},
                       'b': {'src': 'close'},
                       'op': 'div'},
                 'n': 1,
                 'op': 'lag'},
           'op': 'gt'},
          {'a': {'a': {'a': {'a': {'k': 2.0, 'n': 20, 'name': 'bb_upper', 'op': 'ind'},
                             'b': {'k': 2.0, 'n': 20, 'name': 'bb_lower', 'op': 'ind'},
                             'op': 'sub'},
                       'b': {'src': 'close'},
                       'op': 'div'},
                 'n': 3,
                 'op': 'lag'},
           'b': {'const': 0.04},
           'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_zl_donchian_pullback_retouch_957e98fe(df):
    """Generated from 'Donchian touch, pullback, re-break'. derived=True.
    Citations: Donchian touch, pullback, re-break <51_trading_strategies_by_zebra_learn.txt> p.204-211"""
    return _dsl.build(
        df,
        {'args': [{'a': {'a': {'src': 'high'}, 'n': 3, 'op': 'lag'},
           'b': {'a': {'n': 20, 'name': 'donchian_high', 'op': 'ind'}, 'n': 3, 'op': 'lag'},
           'op': 'gte'},
          {'a': {'a': {'src': 'low'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'n': 20, 'name': 'donchian_high', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'lt'},
          {'a': {'src': 'close'},
           'b': {'n': 20, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'a': {'src': 'low'}, 'n': 3, 'op': 'lag'},
           'b': {'a': {'n': 20, 'name': 'donchian_low', 'op': 'ind'}, 'n': 3, 'op': 'lag'},
           'op': 'lte'},
          {'a': {'a': {'src': 'high'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'n': 20, 'name': 'donchian_low', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'gt'},
          {'a': {'src': 'close'},
           'b': {'n': 20, 'name': 'donchian_low', 'op': 'ind'},
           'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_zl_double_rsi_htf_0ec3c8bf(df):
    """Generated from 'Dual-timeframe RSI (fast oversold inside slow bullish)'. derived=True.
    Citations: Dual-timeframe RSI (fast oversold inside slow bullish) <51_trading_strategies_by_zebra_learn.txt> p.126-133"""
    return _dsl.build(
        df,
        {'args': [{'a': {'n': 14, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 30.0}, 'op': 'lt'},
          {'a': {'n': 168, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 50.0}, 'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'n': 14, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 70.0}, 'op': 'gt'},
          {'a': {'n': 168, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 50.0}, 'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_zl_ema9_21_consolidation_break_485ea01d(df):
    """Generated from '9/21 EMA cross out of consolidation'. derived=True.
    Citations: 9/21 EMA cross out of consolidation <51_trading_strategies_by_zebra_learn.txt> p.384-390"""
    return _dsl.build(
        df,
        {'args': [{'a': {'n': 9, 'name': 'ema', 'op': 'ind'},
           'b': {'n': 21, 'name': 'ema', 'op': 'ind'},
           'op': 'cross_above'},
          {'a': {'a': {'a': {'k': 2.0, 'n': 20, 'name': 'bb_upper', 'op': 'ind'},
                       'b': {'k': 2.0, 'n': 20, 'name': 'bb_lower', 'op': 'ind'},
                       'op': 'sub'},
                 'b': {'src': 'close'},
                 'op': 'div'},
           'b': {'const': 0.03},
           'op': 'lt'},
          {'a': {'src': 'close'},
           'b': {'a': {'n': 20, 'name': 'donchian_high', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'n': 9, 'name': 'ema', 'op': 'ind'},
           'b': {'n': 21, 'name': 'ema', 'op': 'ind'},
           'op': 'cross_below'},
          {'a': {'a': {'a': {'k': 2.0, 'n': 20, 'name': 'bb_upper', 'op': 'ind'},
                       'b': {'k': 2.0, 'n': 20, 'name': 'bb_lower', 'op': 'ind'},
                       'op': 'sub'},
                 'b': {'src': 'close'},
                 'op': 'div'},
           'b': {'const': 0.03},
           'op': 'lt'},
          {'a': {'src': 'close'},
           'b': {'a': {'n': 20, 'name': 'donchian_low', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_zl_ema_scalp_first_hour_2a352d30(df):
    """Generated from 'First-hour EMA extension fade'. derived=True.
    Citations: First-hour EMA extension fade <51_trading_strategies_by_zebra_learn.txt> p.287-291"""
    return _dsl.build(
        df,
        {'args': [{'end': 1, 'op': 'session', 'start': 0},
          {'a': {'a': {'src': 'high'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'n': 5, 'name': 'ema', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'lt'},
          {'a': {'src': 'high'}, 'b': {'a': {'src': 'high'}, 'n': 1, 'op': 'lag'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'end': 1, 'op': 'session', 'start': 0},
          {'a': {'a': {'src': 'low'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'n': 5, 'name': 'ema', 'op': 'ind'}, 'n': 1, 'op': 'lag'},
           'op': 'gt'},
          {'a': {'src': 'low'}, 'b': {'a': {'src': 'low'}, 'n': 1, 'op': 'lag'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_zl_ichimoku_cloud_df20725f(df):
    """Generated from 'Ichimoku tenkan/kijun + cloud breakout'. derived=True.
    Citations: Ichimoku tenkan/kijun + cloud breakout <51_trading_strategies_by_zebra_learn.txt> p.73-78"""
    return _dsl.build(
        df,
        {'args': [{'a': {'a': {'a': {'n': 9, 'name': 'donchian_high', 'op': 'ind'},
                       'b': {'n': 9, 'name': 'donchian_low', 'op': 'ind'},
                       'op': 'add'},
                 'b': {'const': 2.0},
                 'op': 'div'},
           'b': {'a': {'a': {'n': 26, 'name': 'donchian_high', 'op': 'ind'},
                       'b': {'n': 26, 'name': 'donchian_low', 'op': 'ind'},
                       'op': 'add'},
                 'b': {'const': 2.0},
                 'op': 'div'},
           'op': 'gt'},
          {'a': {'src': 'close'},
           'b': {'a': {'a': {'a': {'a': {'n': 9, 'name': 'donchian_high', 'op': 'ind'},
                                   'b': {'n': 9, 'name': 'donchian_low', 'op': 'ind'},
                                   'op': 'add'},
                             'b': {'const': 2.0},
                             'op': 'div'},
                       'b': {'a': {'a': {'n': 26, 'name': 'donchian_high', 'op': 'ind'},
                                   'b': {'n': 26, 'name': 'donchian_low', 'op': 'ind'},
                                   'op': 'add'},
                             'b': {'const': 2.0},
                             'op': 'div'},
                       'op': 'add'},
                 'b': {'const': 2.0},
                 'op': 'div'},
           'op': 'gt'},
          {'a': {'src': 'close'},
           'b': {'a': {'a': {'n': 52, 'name': 'donchian_high', 'op': 'ind'},
                       'b': {'n': 52, 'name': 'donchian_low', 'op': 'ind'},
                       'op': 'add'},
                 'b': {'const': 2.0},
                 'op': 'div'},
           'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'a': {'a': {'n': 9, 'name': 'donchian_high', 'op': 'ind'},
                       'b': {'n': 9, 'name': 'donchian_low', 'op': 'ind'},
                       'op': 'add'},
                 'b': {'const': 2.0},
                 'op': 'div'},
           'b': {'a': {'a': {'n': 26, 'name': 'donchian_high', 'op': 'ind'},
                       'b': {'n': 26, 'name': 'donchian_low', 'op': 'ind'},
                       'op': 'add'},
                 'b': {'const': 2.0},
                 'op': 'div'},
           'op': 'lt'},
          {'a': {'src': 'close'},
           'b': {'a': {'a': {'a': {'a': {'n': 9, 'name': 'donchian_high', 'op': 'ind'},
                                   'b': {'n': 9, 'name': 'donchian_low', 'op': 'ind'},
                                   'op': 'add'},
                             'b': {'const': 2.0},
                             'op': 'div'},
                       'b': {'a': {'a': {'n': 26, 'name': 'donchian_high', 'op': 'ind'},
                                   'b': {'n': 26, 'name': 'donchian_low', 'op': 'ind'},
                                   'op': 'add'},
                             'b': {'const': 2.0},
                             'op': 'div'},
                       'op': 'add'},
                 'b': {'const': 2.0},
                 'op': 'div'},
           'op': 'lt'},
          {'a': {'src': 'close'},
           'b': {'a': {'a': {'n': 52, 'name': 'donchian_high', 'op': 'ind'},
                       'b': {'n': 52, 'name': 'donchian_low', 'op': 'ind'},
                       'op': 'add'},
                 'b': {'const': 2.0},
                 'op': 'div'},
           'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_zl_pinbar_range_reversal_3e53907c(df):
    """Generated from 'Pin bar at range extreme, with-trend'. derived=True.
    Citations: Pin bar at range extreme, with-trend <51_trading_strategies_by_zebra_learn.txt> p.399-404"""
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


def strategy_gen_zl_psar_rsi_scalp_e77c5502(df):
    """Generated from 'Parabolic SAR + RSI50 + candle colour scalp'. derived=True.
    Citations: Parabolic SAR + RSI50 + candle colour scalp <51_trading_strategies_by_zebra_learn.txt> p.254-261"""
    return _dsl.build(
        df,
        {'args': [{'a': {'name': 'psar', 'op': 'ind'}, 'b': {'src': 'close'}, 'op': 'lt'},
          {'a': {'n': 14, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 50.0}, 'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'name': 'psar', 'op': 'ind'}, 'b': {'src': 'close'}, 'op': 'gt'},
          {'a': {'n': 14, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 50.0}, 'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_zl_rsi_volume_osc_dip_575c7553(df):
    """Generated from 'RSI 30/70 with volume-oscillator tandem'. derived=True.
    Citations: RSI 30/70 with volume-oscillator tandem <51_trading_strategies_by_zebra_learn.txt> p.108-115"""
    return _dsl.build(
        df,
        {'args': [{'a': {'n': 14, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 30.0}, 'op': 'lt'},
          {'a': {'a': {'a': {'n': 5, 'name': 'sma', 'op': 'ind', 'src': 'volume'},
                       'b': {'n': 10, 'name': 'sma', 'op': 'ind', 'src': 'volume'},
                       'op': 'sub'},
                 'b': {'n': 10, 'name': 'sma', 'op': 'ind', 'src': 'volume'},
                 'op': 'div'},
           'b': {'const': -0.3},
           'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'n': 14, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 70.0}, 'op': 'gt'},
          {'a': {'a': {'a': {'n': 5, 'name': 'sma', 'op': 'ind', 'src': 'volume'},
                       'b': {'n': 10, 'name': 'sma', 'op': 'ind', 'src': 'volume'},
                       'op': 'sub'},
                 'b': {'n': 10, 'name': 'sma', 'op': 'ind', 'src': 'volume'},
                 'op': 'div'},
           'b': {'const': 0.3},
           'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_zl_rsi_vwap_scalp_06d50232(df):
    """Generated from 'RSI extreme at session-VWAP snap-back'. derived=True.
    Citations: RSI extreme at session-VWAP snap-back <51_trading_strategies_by_zebra_learn.txt> p.272-279"""
    return _dsl.build(
        df,
        {'args': [{'a': {'n': 14, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 30.0}, 'op': 'lt'},
          {'a': {'src': 'low'}, 'b': {'name': 'vwap', 'op': 'ind'}, 'op': 'lte'},
          {'a': {'src': 'close'}, 'b': {'name': 'vwap', 'op': 'ind'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'n': 14, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 70.0}, 'op': 'gt'},
          {'a': {'src': 'high'}, 'b': {'name': 'vwap', 'op': 'ind'}, 'op': 'gte'},
          {'a': {'src': 'close'}, 'b': {'name': 'vwap', 'op': 'ind'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_zl_supertrend_pivot_breakout_dc35a98a(df):
    """Generated from 'Supertrend + prior-day breakout'. derived=True.
    Citations: Supertrend + prior-day breakout <51_trading_strategies_by_zebra_learn.txt> p.90-97"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'}, 'b': {'op': 'prev_day_high'}, 'op': 'gt'},
          {'a': {'src': 'close'},
           'b': {'mult': 3.0, 'n': 7, 'name': 'supertrend', 'op': 'ind'},
           'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'}, 'b': {'op': 'prev_day_low'}, 'op': 'lt'},
          {'a': {'src': 'close'},
           'b': {'mult': 3.0, 'n': 7, 'name': 'supertrend', 'op': 'ind'},
           'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_zl_supertrend_rsi_positional_6c30444a(df):
    """Generated from 'Supertrend flip + RSI 60/40 positional'. derived=True.
    Citations: Supertrend flip + RSI 60/40 positional <51_trading_strategies_by_zebra_learn.txt> p.230-237"""
    return _dsl.build(
        df,
        {'args': [{'a': {'n': 14, 'name': 'rsi', 'op': 'ind'},
           'b': {'const': 60.0},
           'op': 'cross_above'},
          {'a': {'src': 'close'},
           'b': {'mult': 3.0, 'n': 10, 'name': 'supertrend', 'op': 'ind'},
           'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'n': 14, 'name': 'rsi', 'op': 'ind'},
           'b': {'const': 40.0},
           'op': 'cross_below'},
          {'a': {'src': 'close'},
           'b': {'mult': 3.0, 'n': 10, 'name': 'supertrend', 'op': 'ind'},
           'op': 'lt'}],
 'op': 'and'},
    )


def strategy_gen_zl_triangle_volume_breakout_1b506fec(df):
    """Generated from 'Triangle/range contraction breakout on volume'. derived=True.
    Citations: Triangle/range contraction breakout on volume <51_trading_strategies_by_zebra_learn.txt> p.42-50"""
    return _dsl.build(
        df,
        {'args': [{'dir': 1, 'n': 50, 'op': 'trend'},
          {'a': {'a': {'a': {'k': 2.0, 'n': 20, 'name': 'bb_upper', 'op': 'ind'},
                       'b': {'k': 2.0, 'n': 20, 'name': 'bb_lower', 'op': 'ind'},
                       'op': 'sub'},
                 'b': {'src': 'close'},
                 'op': 'div'},
           'b': {'const': 0.05},
           'op': 'lt'},
          {'a': {'src': 'close'},
           'b': {'n': 20, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'gt'},
          {'mult': 1.5, 'n': 20, 'op': 'volume_confirm'}],
 'op': 'and'},
        {'const': 0},
    )


def strategy_gen_zl_willr_sma14_pullback_9fa5a92b(df):
    """Generated from 'Williams %R 14 pullback to -50 with SMA14'. derived=True.
    Citations: Williams %R 14 pullback to -50 with SMA14 <51_trading_strategies_by_zebra_learn.txt> p.30-34"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 14, 'name': 'sma', 'op': 'ind'}, 'op': 'gt'},
          {'a': {'n': 14, 'name': 'willr', 'op': 'ind'},
           'b': {'const': -50.0},
           'op': 'cross_above'},
          {'a': {'a': {'n': 14, 'name': 'willr', 'op': 'ind'}, 'n': 3, 'op': 'lag'},
           'b': {'const': -20.0},
           'op': 'gte'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'}, 'b': {'n': 14, 'name': 'sma', 'op': 'ind'}, 'op': 'lt'},
          {'a': {'n': 14, 'name': 'willr', 'op': 'ind'},
           'b': {'const': -50.0},
           'op': 'cross_above'},
          {'a': {'a': {'n': 14, 'name': 'willr', 'op': 'ind'}, 'n': 3, 'op': 'lag'},
           'b': {'const': -80.0},
           'op': 'lte'}],
 'op': 'and'},
    )


def strategy_gen_zlm_bb_fade_rsi_51da4547(df):
    """Generated from 'Bollinger band fade with RSI confirmation'. derived=True.
    Citations: Bollinger band fade with RSI confirmation <trading_mastermind_become_a_trading_expert_from_scratch_by_zebralea"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'},
           'b': {'k': 2.0, 'n': 20, 'name': 'bb_lower', 'op': 'ind'},
           'op': 'lt'},
          {'a': {'n': 14, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 30.0}, 'op': 'lt'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'},
           'b': {'k': 2.0, 'n': 20, 'name': 'bb_upper', 'op': 'ind'},
           'op': 'gt'},
          {'a': {'n': 14, 'name': 'rsi', 'op': 'ind'}, 'b': {'const': 70.0}, 'op': 'gt'}],
 'op': 'and'},
    )


def strategy_gen_zlm_dark_cloud_piercing_b164df4d(df):
    """Generated from 'Dark-cloud / piercing reversal'. derived=True.
    Citations: Dark-cloud / piercing reversal <trading_mastermind_become_a_trading_expert_from_scratch_by_zebralearn.txt> p.8"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'open'}, 'b': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'}, 'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'a': {'src': 'open'}, 'n': 1, 'op': 'lag'}, 'op': 'gt'},
          {'a': {'src': 'close'},
           'b': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
           'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'gt'},
          {'dir': -1, 'n': 10, 'op': 'trend'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'open'}, 'b': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'}, 'op': 'gt'},
          {'a': {'src': 'close'},
           'b': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
           'op': 'lt'},
          {'a': {'src': 'close'}, 'b': {'a': {'src': 'open'}, 'n': 1, 'op': 'lag'}, 'op': 'gt'},
          {'a': {'src': 'close'}, 'b': {'src': 'open'}, 'op': 'lt'},
          {'dir': 1, 'n': 10, 'op': 'trend'}],
 'op': 'and'},
    )


def strategy_gen_zlm_doji_reversal_e5b69f0a(df):
    """Generated from 'Doji reversal after directional move'. derived=True.
    Citations: Doji reversal after directional move <trading_mastermind_become_a_trading_expert_from_scratch_by_zebralearn.tx"""
    return _dsl.build(
        df,
        {'args': [{'dir': 1, 'op': 'candle', 'pattern': 'doji'}, {'dir': -1, 'n': 10, 'op': 'trend'}],
 'op': 'and'},
        {'args': [{'dir': -1, 'op': 'candle', 'pattern': 'doji'}, {'dir': 1, 'n': 10, 'op': 'trend'}],
 'op': 'and'},
    )


def strategy_gen_zlm_ema_cross_adx_3173d799(df):
    """Generated from '9/18 EMA cross with ADX>25 filter'. derived=True.
    Citations: 9/18 EMA cross with ADX>25 filter <trading_mastermind_become_a_trading_expert_from_scratch_by_zebralearn.txt> """
    return _dsl.build(
        df,
        {'args': [{'a': {'n': 9, 'name': 'ema', 'op': 'ind'},
           'b': {'n': 18, 'name': 'ema', 'op': 'ind'},
           'op': 'cross_above'},
          {'a': {'n': 14, 'name': 'adx', 'op': 'ind'}, 'b': {'const': 25.0}, 'op': 'gt'}],
 'op': 'and'},
        {'args': [{'a': {'n': 9, 'name': 'ema', 'op': 'ind'},
           'b': {'n': 18, 'name': 'ema', 'op': 'ind'},
           'op': 'cross_below'},
          {'a': {'n': 14, 'name': 'adx', 'op': 'ind'}, 'b': {'const': 25.0}, 'op': 'gt'}],
 'op': 'and'},
    )


def strategy_gen_zlm_engulfing_reversal_71d9c3ad(df):
    """Generated from 'Engulfing reversal in counter-trend'. derived=True.
    Citations: Engulfing reversal in counter-trend <trading_mastermind_become_a_trading_expert_from_scratch_by_zebralearn.txt"""
    return _dsl.build(
        df,
        {'args': [{'dir': 1, 'op': 'candle', 'pattern': 'engulfing'},
          {'dir': -1, 'n': 10, 'op': 'trend'}],
 'op': 'and'},
        {'args': [{'dir': -1, 'op': 'candle', 'pattern': 'engulfing'},
          {'dir': 1, 'n': 10, 'op': 'trend'}],
 'op': 'and'},
    )


def strategy_gen_zlm_harami_reversal_ddc0d0ab(df):
    """Generated from 'Harami (inside) reversal'. derived=True.
    Citations: Harami (inside) reversal <trading_mastermind_become_a_trading_expert_from_scratch_by_zebralearn.txt> p.79-81"""
    return _dsl.build(
        df,
        {'args': [{'dir': 1, 'op': 'candle', 'pattern': 'inside'},
          {'a': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'src': 'open'}, 'n': 1, 'op': 'lag'},
           'op': 'lt'},
          {'dir': -1, 'n': 10, 'op': 'trend'}],
 'op': 'and'},
        {'args': [{'dir': -1, 'op': 'candle', 'pattern': 'inside'},
          {'a': {'a': {'src': 'close'}, 'n': 1, 'op': 'lag'},
           'b': {'a': {'src': 'open'}, 'n': 1, 'op': 'lag'},
           'op': 'gt'},
          {'dir': 1, 'n': 10, 'op': 'trend'}],
 'op': 'and'},
    )


def strategy_gen_zlm_macd_signal_cross_ca899b5a(df):
    """Generated from 'MACD signal-line cross'. derived=True.
    Citations: MACD signal-line cross <trading_mastermind_become_a_trading_expert_from_scratch_by_zebralearn.txt> p.204-208"""
    return _dsl.build(
        df,
        {'a': {'fast': 12, 'name': 'macd', 'op': 'ind', 'signal': 9, 'slow': 26},
 'b': {'fast': 12, 'name': 'macd_signal', 'op': 'ind', 'signal': 9, 'slow': 26},
 'op': 'cross_above'},
        {'a': {'fast': 12, 'name': 'macd', 'op': 'ind', 'signal': 9, 'slow': 26},
 'b': {'fast': 12, 'name': 'macd_signal', 'op': 'ind', 'signal': 9, 'slow': 26},
 'op': 'cross_below'},
    )


def strategy_gen_zlm_pattern_breakout_volume_19c7852f(df):
    """Generated from 'Chart-pattern breakout with volume'. derived=True.
    Citations: Chart-pattern breakout with volume <trading_mastermind_become_a_trading_expert_from_scratch_by_zebralearn.txt>"""
    return _dsl.build(
        df,
        {'args': [{'a': {'src': 'close'},
           'b': {'n': 20, 'name': 'donchian_high', 'op': 'ind'},
           'op': 'cross_above'},
          {'mult': 1.5, 'n': 20, 'op': 'volume_confirm'}],
 'op': 'and'},
        {'args': [{'a': {'src': 'close'},
           'b': {'n': 20, 'name': 'donchian_low', 'op': 'ind'},
           'op': 'cross_below'},
          {'mult': 1.5, 'n': 20, 'op': 'volume_confirm'}],
 'op': 'and'},
    )


GENERATED_REGISTRY = {
    "strategy_gen_5_6172245617876665752_breakout_0_396b9c32": strategy_gen_5_6172245617876665752_breakout_0_396b9c32,
    "strategy_gen_5_6172245617876665752_candlestick_0_5ff58076": strategy_gen_5_6172245617876665752_candlestick_0_5ff58076,
    "strategy_gen_5_6172245617876665752_fvg_0_37e605f9": strategy_gen_5_6172245617876665752_fvg_0_37e605f9,
    "strategy_gen_5_6172245617876665752_gap_continuation_0_cd0d7be6": strategy_gen_5_6172245617876665752_gap_continuation_0_cd0d7be6,
    "strategy_gen_5_6172245617876665752_inside_bar_breakout_0_91b1f6f7": strategy_gen_5_6172245617876665752_inside_bar_breakout_0_91b1f6f7,
    "strategy_gen_5_6172245617876665752_mean_reversion_0_02040ed4": strategy_gen_5_6172245617876665752_mean_reversion_0_02040ed4,
    "strategy_gen_5_6172245617876665752_momentum_0_a336d0ab": strategy_gen_5_6172245617876665752_momentum_0_a336d0ab,
    "strategy_gen_5_6172245617876665752_prev_day_breakout_0_bd166b01": strategy_gen_5_6172245617876665752_prev_day_breakout_0_bd166b01,
    "strategy_gen_5_6172245617876665752_range_fade_0_140d6d73": strategy_gen_5_6172245617876665752_range_fade_0_140d6d73,
    "strategy_gen_5_6172245617876665752_trend_0_0ed63098": strategy_gen_5_6172245617876665752_trend_0_0ed63098,
    "strategy_gen_5_6172245617876665752_trend_pullback_0_30fbfbdc": strategy_gen_5_6172245617876665752_trend_pullback_0_30fbfbdc,
    "strategy_gen_5_6228802820972216862_breakout_0_f05bab93": strategy_gen_5_6228802820972216862_breakout_0_f05bab93,
    "strategy_gen_5_6228802820972216862_fvg_0_a68ba9b6": strategy_gen_5_6228802820972216862_fvg_0_a68ba9b6,
    "strategy_gen_5_6228802820972216862_mean_reversion_0_020b8c25": strategy_gen_5_6228802820972216862_mean_reversion_0_020b8c25,
    "strategy_gen_5_6228802820972216862_momentum_0_1567c2e1": strategy_gen_5_6228802820972216862_momentum_0_1567c2e1,
    "strategy_gen_5_6228802820972216862_range_fade_0_710a341c": strategy_gen_5_6228802820972216862_range_fade_0_710a341c,
    "strategy_gen_5_6228802820972216862_trend_0_e48ec38f": strategy_gen_5_6228802820972216862_trend_0_e48ec38f,
    "strategy_gen_5_6228802820972216862_trend_pullback_0_29c821a6": strategy_gen_5_6228802820972216862_trend_pullback_0_29c821a6,
    "strategy_gen_5_6334429699007053934_breakout_0_e900f8ef": strategy_gen_5_6334429699007053934_breakout_0_e900f8ef,
    "strategy_gen_5_6334429699007053934_fvg_0_ce6317c0": strategy_gen_5_6334429699007053934_fvg_0_ce6317c0,
    "strategy_gen_5_6334429699007053934_mean_reversion_0_961c940b": strategy_gen_5_6334429699007053934_mean_reversion_0_961c940b,
    "strategy_gen_5_6334429699007053934_momentum_0_8aee1bf6": strategy_gen_5_6334429699007053934_momentum_0_8aee1bf6,
    "strategy_gen_5_6334429699007053934_range_fade_0_0297e662": strategy_gen_5_6334429699007053934_range_fade_0_0297e662,
    "strategy_gen_5_6334429699007053934_trend_0_f464aeb3": strategy_gen_5_6334429699007053934_trend_0_f464aeb3,
    "strategy_gen_5_6334429699007053934_trend_pullback_0_a093675c": strategy_gen_5_6334429699007053934_trend_pullback_0_a093675c,
    "strategy_gen_al_brooks_trading_price_action_reversa_breakout__ea1482ae": strategy_gen_al_brooks_trading_price_action_reversa_breakout__ea1482ae,
    "strategy_gen_al_brooks_trading_price_action_reversa_fvg_0_ba865750": strategy_gen_al_brooks_trading_price_action_reversa_fvg_0_ba865750,
    "strategy_gen_al_brooks_trading_price_action_reversa_momentum__ffe94360": strategy_gen_al_brooks_trading_price_action_reversa_momentum__ffe94360,
    "strategy_gen_al_brooks_trading_price_action_reversa_trend_0_bd8ae9ba": strategy_gen_al_brooks_trading_price_action_reversa_trend_0_bd8ae9ba,
    "strategy_gen_al_brooks_trading_price_action_reversa_trend_pul_0e13bf8e": strategy_gen_al_brooks_trading_price_action_reversa_trend_pul_0e13bf8e,
    "strategy_gen_carter_brick_reversal_facebbba": strategy_gen_carter_brick_reversal_facebbba,
    "strategy_gen_carter_gap_fade_53568383": strategy_gen_carter_gap_fade_53568383,
    "strategy_gen_carter_lohp_reversal_84447662": strategy_gen_carter_lohp_reversal_84447662,
    "strategy_gen_carter_pivot_pullback_087f7ed6": strategy_gen_carter_pivot_pullback_087f7ed6,
    "strategy_gen_carter_propulsion_ema_pullback_d7aa1001": strategy_gen_carter_propulsion_ema_pullback_d7aa1001,
    "strategy_gen_carter_rtm_atr_meanrev_d7729cd4": strategy_gen_carter_rtm_atr_meanrev_d7729cd4,
    "strategy_gen_carter_squeeze_sneak_40c97766": strategy_gen_carter_squeeze_sneak_40c97766,
    "strategy_gen_carter_three_closes_b2304b44": strategy_gen_carter_three_closes_b2304b44,
    "strategy_gen_carter_ttm_squeeze_a81bddc4": strategy_gen_carter_ttm_squeeze_a81bddc4,
    "strategy_gen_csg_golden_cross_50_200_86d499b9": strategy_gen_csg_golden_cross_50_200_86d499b9,
    "strategy_gen_csg_pivot_breakout_volume_20a6888e": strategy_gen_csg_pivot_breakout_volume_20a6888e,
    "strategy_gen_csg_weekly_ma_alignment_cd8db8b0": strategy_gen_csg_weekly_ma_alignment_cd8db8b0,
    "strategy_gen_fit_donchian_filtered_c7b347ee": strategy_gen_fit_donchian_filtered_c7b347ee,
    "strategy_gen_fit_donchian_reversal_20_b8988749": strategy_gen_fit_donchian_reversal_20_b8988749,
    "strategy_gen_fit_dual_ma_40_80_11cf5e6c": strategy_gen_fit_dual_ma_40_80_11cf5e6c,
    "strategy_gen_fit_fade_donchian_divergence_29b88e8c": strategy_gen_fit_fade_donchian_divergence_29b88e8c,
    "strategy_gen_fit_gap_fade_open_8007a22f": strategy_gen_fit_gap_fade_open_8007a22f,
    "strategy_gen_fit_gold_ma20_reversal_14aec798": strategy_gen_fit_gold_ma20_reversal_14aec798,
    "strategy_gen_fit_hourly_1sd_momentum_d3bdaf41": strategy_gen_fit_hourly_1sd_momentum_d3bdaf41,
    "strategy_gen_fit_ma50_lookback_filter_b88b147a": strategy_gen_fit_ma50_lookback_filter_b88b147a,
    "strategy_gen_fit_rsi_trend_53_47_3dc17604": strategy_gen_fit_rsi_trend_53_47_3dc17604,
    "strategy_gen_fit_stddev_breakout_2sd_79fedcf7": strategy_gen_fit_stddev_breakout_2sd_79fedcf7,
    "strategy_gen_fit_stock_donchian_scalp_8d_ac5bf964": strategy_gen_fit_stock_donchian_scalp_8d_ac5bf964,
    "strategy_gen_ivan_bearish_short_screen_c934dc51": strategy_gen_ivan_bearish_short_screen_c934dc51,
    "strategy_gen_ivan_perfect_breakout_long_7d65f447": strategy_gen_ivan_perfect_breakout_long_7d65f447,
    "strategy_gen_john_burford_tramline_trading_a_practica_breakou_260636c0": strategy_gen_john_burford_tramline_trading_a_practica_breakou_260636c0,
    "strategy_gen_john_burford_tramline_trading_a_practica_fvg_0_7c060ee5": strategy_gen_john_burford_tramline_trading_a_practica_fvg_0_7c060ee5,
    "strategy_gen_john_burford_tramline_trading_a_practica_mean_re_e1e6f27a": strategy_gen_john_burford_tramline_trading_a_practica_mean_re_e1e6f27a,
    "strategy_gen_john_burford_tramline_trading_a_practica_momentu_99869f35": strategy_gen_john_burford_tramline_trading_a_practica_momentu_99869f35,
    "strategy_gen_john_burford_tramline_trading_a_practica_range_f_2e013d90": strategy_gen_john_burford_tramline_trading_a_practica_range_f_2e013d90,
    "strategy_gen_john_burford_tramline_trading_a_practica_trend_0_6de0a30b": strategy_gen_john_burford_tramline_trading_a_practica_trend_0_6de0a30b,
    "strategy_gen_john_burford_tramline_trading_a_practica_trend_p_abb0d98d": strategy_gen_john_burford_tramline_trading_a_practica_trend_p_abb0d98d,
    "strategy_gen_mm_ib_breakout_2a8f80c3": strategy_gen_mm_ib_breakout_2a8f80c3,
    "strategy_gen_mm_swing_breakout_fe4b78ff": strategy_gen_mm_swing_breakout_fe4b78ff,
    "strategy_gen_mm_vwap_pullback_84bfe93b": strategy_gen_mm_vwap_pullback_84bfe93b,
    "strategy_gen_mmea_50pct_first_test_long_74dfb048": strategy_gen_mmea_50pct_first_test_long_74dfb048,
    "strategy_gen_mmea_618_failure_c3b01a85": strategy_gen_mmea_618_failure_c3b01a85,
    "strategy_gen_mmea_second_test_ca4baf69": strategy_gen_mmea_second_test_ca4baf69,
    "strategy_gen_mmea_trend_break_next_b9da3ca5": strategy_gen_mmea_trend_break_next_b9da3ca5,
    "strategy_gen_psar_ma_cross_reversal_4e21a7c3": strategy_gen_psar_ma_cross_reversal_4e21a7c3,
    "strategy_gen_pv_3bar_orb_reversal_7a1c1f89": strategy_gen_pv_3bar_orb_reversal_7a1c1f89,
    "strategy_gen_pv_ema_trampoline_89_200_7db7d162": strategy_gen_pv_ema_trampoline_89_200_7db7d162,
    "strategy_gen_pv_fade_prev_day_break_50fc5a47": strategy_gen_pv_fade_prev_day_break_50fc5a47,
    "strategy_gen_pv_kilroy_orb_reclaim_eaec6382": strategy_gen_pv_kilroy_orb_reclaim_eaec6382,
    "strategy_gen_pv_midday_channel_breakout_9635eab9": strategy_gen_pv_midday_channel_breakout_9635eab9,
    "strategy_gen_pv_orb_matched_extremes_7dbef375": strategy_gen_pv_orb_matched_extremes_7dbef375,
    "strategy_gen_pv_orb_pennant_breakout_e81fa773": strategy_gen_pv_orb_pennant_breakout_e81fa773,
    "strategy_gen_pv_pre_breakout_pause_d1a91baf": strategy_gen_pv_pre_breakout_pause_d1a91baf,
    "strategy_gen_pv_stoch_split_reversal_5e5850ee": strategy_gen_pv_stoch_split_reversal_5e5850ee,
    "strategy_gen_pw_abcd_confirmation_5108eb20": strategy_gen_pw_abcd_confirmation_5108eb20,
    "strategy_gen_pw_double_bottom_reclaim_b0de5ff4": strategy_gen_pw_double_bottom_reclaim_b0de5ff4,
    "strategy_gen_pw_gartley_trend_retest_363b7674": strategy_gen_pw_gartley_trend_retest_363b7674,
    "strategy_gen_pw_nr7_breakout_8ecf75bd": strategy_gen_pw_nr7_breakout_8ecf75bd,
    "strategy_gen_pw_opening_price_retracement_fe8a4e37": strategy_gen_pw_opening_price_retracement_fe8a4e37,
    "strategy_gen_pw_three_drives_fade_767af37e": strategy_gen_pw_three_drives_fade_767af37e,
    "strategy_gen_pw_trend_day_pullback_d3e69234": strategy_gen_pw_trend_day_pullback_d3e69234,
    "strategy_gen_r_schabacker_technical_analysis_and_stoc_breakou_fa84d9fb": strategy_gen_r_schabacker_technical_analysis_and_stoc_breakou_fa84d9fb,
    "strategy_gen_r_schabacker_technical_analysis_and_stoc_fvg_0_e67505e8": strategy_gen_r_schabacker_technical_analysis_and_stoc_fvg_0_e67505e8,
    "strategy_gen_r_schabacker_technical_analysis_and_stoc_mean_re_1ec7f1b5": strategy_gen_r_schabacker_technical_analysis_and_stoc_mean_re_1ec7f1b5,
    "strategy_gen_r_schabacker_technical_analysis_and_stoc_momentu_348a00c4": strategy_gen_r_schabacker_technical_analysis_and_stoc_momentu_348a00c4,
    "strategy_gen_r_schabacker_technical_analysis_and_stoc_range_f_77e66909": strategy_gen_r_schabacker_technical_analysis_and_stoc_range_f_77e66909,
    "strategy_gen_r_schabacker_technical_analysis_and_stoc_trend_0_00aa1e99": strategy_gen_r_schabacker_technical_analysis_and_stoc_trend_0_00aa1e99,
    "strategy_gen_r_schabacker_technical_analysis_and_stoc_trend_p_b4faf681": strategy_gen_r_schabacker_technical_analysis_and_stoc_trend_p_b4faf681,
    "strategy_gen_scal_bb_fade_retrace_aac62d96": strategy_gen_scal_bb_fade_retrace_aac62d96,
    "strategy_gen_scal_ema50_100_stoch_983db43a": strategy_gen_scal_ema50_100_stoch_983db43a,
    "strategy_gen_scal_ema8_34_momentum_0cfbf0ee": strategy_gen_scal_ema8_34_momentum_0cfbf0ee,
    "strategy_gen_scal_macd_stoch_pullback_b2b92098": strategy_gen_scal_macd_stoch_pullback_b2b92098,
    "strategy_gen_sd_curve_bias_thirds_225f8433": strategy_gen_sd_curve_bias_thirds_225f8433,
    "strategy_gen_sd_ending_gap_reversal_8ebeb5b3": strategy_gen_sd_ending_gap_reversal_8ebeb5b3,
    "strategy_gen_sd_flip_zone_retest_1649c442": strategy_gen_sd_flip_zone_retest_1649c442,
    "strategy_gen_sd_starting_gap_reversal_d97828fb": strategy_gen_sd_starting_gap_reversal_d97828fb,
    "strategy_gen_sd_trendline_break_retest_321ec9c7": strategy_gen_sd_trendline_break_retest_321ec9c7,
    "strategy_gen_sd_zone_confirmation_retest_7fc3b4d9": strategy_gen_sd_zone_confirmation_retest_7fc3b4d9,
    "strategy_gen_sd_zone_limit_with_trend_1faaa013": strategy_gen_sd_zone_limit_with_trend_1faaa013,
    "strategy_gen_sd_zone_pullback_stoch_b140183d": strategy_gen_sd_zone_pullback_stoch_b140183d,
    "strategy_gen_street_80_20_reversal_3cadc9ff": strategy_gen_street_80_20_reversal_3cadc9ff,
    "strategy_gen_street_adx_gapper_383468a8": strategy_gen_street_adx_gapper_383468a8,
    "strategy_gen_street_anti_stoch_hook_a34a4134": strategy_gen_street_anti_stoch_hook_a34a4134,
    "strategy_gen_street_holy_grail_adx_pullback_a4c1caae": strategy_gen_street_holy_grail_adx_pullback_a4c1caae,
    "strategy_gen_street_id_nr4_breakout_67c21e14": strategy_gen_street_id_nr4_breakout_67c21e14,
    "strategy_gen_street_momentum_pinball_b7b5f9f0": strategy_gen_street_momentum_pinball_b7b5f9f0,
    "strategy_gen_street_turtle_soup_20d_98b5c5eb": strategy_gen_street_turtle_soup_20d_98b5c5eb,
    "strategy_gen_street_turtle_soup_plus_one_161d5f71": strategy_gen_street_turtle_soup_plus_one_161d5f71,
    "strategy_gen_street_whiplash_gap_reversal_cac5cbc5": strategy_gen_street_whiplash_gap_reversal_cac5cbc5,
    "strategy_gen_tools_and_tactics_for_daytrading_breakout_0_759842a6": strategy_gen_tools_and_tactics_for_daytrading_breakout_0_759842a6,
    "strategy_gen_tools_and_tactics_for_daytrading_fvg_0_de3e7d80": strategy_gen_tools_and_tactics_for_daytrading_fvg_0_de3e7d80,
    "strategy_gen_tools_and_tactics_for_daytrading_mean_reversion__d393399f": strategy_gen_tools_and_tactics_for_daytrading_mean_reversion__d393399f,
    "strategy_gen_tools_and_tactics_for_daytrading_momentum_0_f3f6f11d": strategy_gen_tools_and_tactics_for_daytrading_momentum_0_f3f6f11d,
    "strategy_gen_tools_and_tactics_for_daytrading_range_fade_0_e445247a": strategy_gen_tools_and_tactics_for_daytrading_range_fade_0_e445247a,
    "strategy_gen_tools_and_tactics_for_daytrading_trend_0_a5c90603": strategy_gen_tools_and_tactics_for_daytrading_trend_0_a5c90603,
    "strategy_gen_tools_and_tactics_for_daytrading_trend_pullback__6dd9b1b4": strategy_gen_tools_and_tactics_for_daytrading_trend_pullback__6dd9b1b4,
    "strategy_gen_trading_price_action_trends_technical_an_breakou_2ad6ae51": strategy_gen_trading_price_action_trends_technical_an_breakou_2ad6ae51,
    "strategy_gen_trading_price_action_trends_technical_an_fvg_0_61279787": strategy_gen_trading_price_action_trends_technical_an_fvg_0_61279787,
    "strategy_gen_trading_price_action_trends_technical_an_mean_re_b4f33a69": strategy_gen_trading_price_action_trends_technical_an_mean_re_b4f33a69,
    "strategy_gen_trading_price_action_trends_technical_an_momentu_f4dbeae2": strategy_gen_trading_price_action_trends_technical_an_momentu_f4dbeae2,
    "strategy_gen_trading_price_action_trends_technical_an_trend_0_d7108538": strategy_gen_trading_price_action_trends_technical_an_trend_0_d7108538,
    "strategy_gen_trading_price_action_trends_technical_an_trend_p_06a57b9c": strategy_gen_trading_price_action_trends_technical_an_trend_p_06a57b9c,
    "strategy_gen_wy_buec_pullback_long_327104cb": strategy_gen_wy_buec_pullback_long_327104cb,
    "strategy_gen_wy_control_flip_934ee237": strategy_gen_wy_control_flip_934ee237,
    "strategy_gen_wy_sos_bar_long_f5c1317a": strategy_gen_wy_sos_bar_long_f5c1317a,
    "strategy_gen_wy_sow_bar_short_26abff30": strategy_gen_wy_sow_bar_short_26abff30,
    "strategy_gen_wy_spring_shakeout_long_de03b6dc": strategy_gen_wy_spring_shakeout_long_de03b6dc,
    "strategy_gen_wy_spring_test_long_8a2ba54f": strategy_gen_wy_spring_test_long_8a2ba54f,
    "strategy_gen_wy_utad_short_29f8b69b": strategy_gen_wy_utad_short_29f8b69b,
    "strategy_gen_wy_utad_test_short_017b5573": strategy_gen_wy_utad_test_short_017b5573,
    "strategy_gen_zl_bb9ema_gap_fade_4cc547db": strategy_gen_zl_bb9ema_gap_fade_4cc547db,
    "strategy_gen_zl_bb_squeeze_breakout_cf9cf555": strategy_gen_zl_bb_squeeze_breakout_cf9cf555,
    "strategy_gen_zl_donchian_pullback_retouch_957e98fe": strategy_gen_zl_donchian_pullback_retouch_957e98fe,
    "strategy_gen_zl_double_rsi_htf_0ec3c8bf": strategy_gen_zl_double_rsi_htf_0ec3c8bf,
    "strategy_gen_zl_ema9_21_consolidation_break_485ea01d": strategy_gen_zl_ema9_21_consolidation_break_485ea01d,
    "strategy_gen_zl_ema_scalp_first_hour_2a352d30": strategy_gen_zl_ema_scalp_first_hour_2a352d30,
    "strategy_gen_zl_ichimoku_cloud_df20725f": strategy_gen_zl_ichimoku_cloud_df20725f,
    "strategy_gen_zl_pinbar_range_reversal_3e53907c": strategy_gen_zl_pinbar_range_reversal_3e53907c,
    "strategy_gen_zl_psar_rsi_scalp_e77c5502": strategy_gen_zl_psar_rsi_scalp_e77c5502,
    "strategy_gen_zl_rsi_volume_osc_dip_575c7553": strategy_gen_zl_rsi_volume_osc_dip_575c7553,
    "strategy_gen_zl_rsi_vwap_scalp_06d50232": strategy_gen_zl_rsi_vwap_scalp_06d50232,
    "strategy_gen_zl_supertrend_pivot_breakout_dc35a98a": strategy_gen_zl_supertrend_pivot_breakout_dc35a98a,
    "strategy_gen_zl_supertrend_rsi_positional_6c30444a": strategy_gen_zl_supertrend_rsi_positional_6c30444a,
    "strategy_gen_zl_triangle_volume_breakout_1b506fec": strategy_gen_zl_triangle_volume_breakout_1b506fec,
    "strategy_gen_zl_willr_sma14_pullback_9fa5a92b": strategy_gen_zl_willr_sma14_pullback_9fa5a92b,
    "strategy_gen_zlm_bb_fade_rsi_51da4547": strategy_gen_zlm_bb_fade_rsi_51da4547,
    "strategy_gen_zlm_dark_cloud_piercing_b164df4d": strategy_gen_zlm_dark_cloud_piercing_b164df4d,
    "strategy_gen_zlm_doji_reversal_e5b69f0a": strategy_gen_zlm_doji_reversal_e5b69f0a,
    "strategy_gen_zlm_ema_cross_adx_3173d799": strategy_gen_zlm_ema_cross_adx_3173d799,
    "strategy_gen_zlm_engulfing_reversal_71d9c3ad": strategy_gen_zlm_engulfing_reversal_71d9c3ad,
    "strategy_gen_zlm_harami_reversal_ddc0d0ab": strategy_gen_zlm_harami_reversal_ddc0d0ab,
    "strategy_gen_zlm_macd_signal_cross_ca899b5a": strategy_gen_zlm_macd_signal_cross_ca899b5a,
    "strategy_gen_zlm_pattern_breakout_volume_19c7852f": strategy_gen_zlm_pattern_breakout_volume_19c7852f,
}
