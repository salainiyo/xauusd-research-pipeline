# Strategy registry

Every entry below is a compiled, causally-validated strategy generated from a book-derived `StrategyBrief`. Names are stable: `strategy_gen_<brief-slug>_<fingerprint8>`, where the fingerprint hashes the entry + exit + direction tree.

**Causality.** Rules are evaluated on information at or before bar close; the engine shifts signals one bar and fills at the next open. Every strategy passes the truncation audit in `tests/test_strategy_causality.py` (identical signals on a truncated prefix). See `AGENTS.md` §1, §4.

**Exit handling.** The entry rule is the book's edge; stop-loss mode, stop distance, trailing, breakeven and reward:risk are swept around it during the walk-forward (AGENTS.md §7), not fixed here.

- Unique rule trees: **158**
- Source books: **23**
- Books from the new `books_2` set contributing strategies: **15**

## Per-book contribution

| Strategies | Book | New (books_2) |
|---:|---|:---:|
| 15 | `51_trading_strategies_by_zebra_learn` | yes |
| 11 | `5_6172245617876665752.pdf` |  |
| 11 | `building_reliable_trading_systems_tradable_strategies_that_perform` | yes |
| 9 | `mastering_the_trade_proven_techniques_for_profiting_from_intraday` | yes |
| 9 | `pivots_patterns_and_intraday_swing_trades_derivatives_analysis` | yes |
| 9 | `street_smarts_high_probability_short_term_trading_strategies_by` | yes |
| 8 | `supply_and_demand_trading_how_to_master_the_trading_zones_by_frank` | yes |
| 8 | `the_wyckoff_methodology_in_depth_how_to_trade_financial_markets` | yes |
| 8 | `trading_mastermind_become_a_trading_expert_from_scratch_by_zebralearn` | yes |
| 7 | `5_6228802820972216862.pdf` |  |
| 7 | `5_6334429699007053934.pdf` |  |
| 7 | `John_Burford_Tramline_Trading_A_practical_guide_to_swing_trading.pdf` |  |
| 7 | `R_Schabacker_Technical_Analysis_and_Stock_Market_Profits_Harriman.pdf` |  |
| 7 | `Tools_and_tactics_for_Daytrading.pdf` |  |
| 7 | `trade_what_you_see_how_to_profit_from_pattern_recognition_by_larry` | yes |
| 6 | `Trading_Price_Action_Trends_Technical_Analysis_of_Price_Charts_Bar.pdf` |  |
| 5 | `Al Brooks - Trading Price Action Reversals.pdf` |  |
| 4 | `scalping_trading_top_5_strategies_making_money_with_the_ultimate` | yes |
| 4 | `trading_the_measured_move_a_path_to_trading_success_in_a_world_of` | yes |
| 3 | `master_mind_of_day_trading_how_to_make_money_in_intraday_trading` | yes |
| 3 | `the_complete_strategy_guide_to_day_trading_for_a_living_in_2019` | yes |
| 2 | `the_5_secrets_to_highly_profitable_swing_trading_by_ivaylo_ivanov` | yes |
| 1 | `report_parabolic_sar_trading_strategy` | yes |

## Strategies by book

### `51_trading_strategies_by_zebra_learn` (new, books_2)

- **`strategy_gen_zl_ema9_21_consolidation_break_485ea01d`** — 9/21 EMA cross out of consolidation
  - Direction: `both`
  - Premise: An EMA 9/21 cross that emerges from a tight range is followed by a directional range break.
  - Citation: 9/21 EMA cross out of consolidation <51_trading_strategies_by_zebra_learn.txt> p.384-390
  - Notes: 'Consolidation' quantified as BB width < 3% of close.
- **`strategy_gen_zl_bb9ema_gap_fade_4cc547db`** — Bollinger 9-EMA gap stop-hunt reversal
  - Direction: `both`
  - Premise: In an established trend a counter-gap onto the opposite Bollinger band (asymmetric band-to-9EMA distance) is a stop-hunt that resumes trend.
  - Citation: Bollinger 9-EMA gap stop-hunt reversal <51_trading_strategies_by_zebra_learn.txt> p.14-29
  - Notes: BB period not stated (20/2 assumed). 30-minute chart in book.
- **`strategy_gen_zl_bb_squeeze_breakout_cf9cf555`** — Bollinger squeeze then band breakout
  - Direction: `both`
  - Premise: A flat Bollinger-band squeeze precedes a volatility expansion: break of the band with rising band width starts the move.
  - Citation: Bollinger squeeze then band breakout <51_trading_strategies_by_zebra_learn.txt> p.64-71
  - Notes: BB Width not a primitive; (upper-lower)/mid rising vs prior bar. Squeeze threshold 4% is a declared constant.
- **`strategy_gen_zl_donchian_pullback_retouch_957e98fe`** — Donchian touch, pullback, re-break
  - Direction: `both`
  - Premise: After touching the Donchian band, a 3-4 bar pullback that holds and a re-break of the band resumes the move.
  - Citation: Donchian touch, pullback, re-break <51_trading_strategies_by_zebra_learn.txt> p.204-211
  - Notes: Channel length not stated (20 assumed).
- **`strategy_gen_zl_double_rsi_htf_0ec3c8bf`** — Dual-timeframe RSI (fast oversold inside slow bullish)
  - Direction: `both`
  - Premise: A fast-frame RSI oversold pivot that agrees with a slow-frame RSI above 50 filters whipsaws.
  - Citation: Dual-timeframe RSI (fast oversold inside slow bullish) <51_trading_strategies_by_zebra_learn.txt> p.126-133
  - Notes: HTF RSI(168) approximates the 1-hour RSI on 5-min bars; rescale per frame (M15->56).
- **`strategy_gen_zl_ema_scalp_first_hour_2a352d30`** — First-hour EMA extension fade
  - Direction: `both`
  - Premise: In the first hour, a candle that closes beyond a fast EMA without touching it over-extends; fade the break of its extreme.
  - Citation: First-hour EMA extension fade <51_trading_strategies_by_zebra_learn.txt> p.287-291
  - Notes: 'First hour' anchored to UTC 00-01; alternatives (07-08, 12-13) sweepable.
- **`strategy_gen_zl_ichimoku_cloud_df20725f`** — Ichimoku tenkan/kijun + cloud breakout
  - Direction: `both`
  - Premise: Conversion above Base and price above the cloud is a bullish regime; enter the cloud breakout, stop at the cloud.
  - Citation: Ichimoku tenkan/kijun + cloud breakout <51_trading_strategies_by_zebra_learn.txt> p.73-78
  - Notes: Ichimoku rebuilt from midpoints via donchian; spans evaluated undisplaced (approximation). Chikou unused.
- **`strategy_gen_zl_psar_rsi_scalp_e77c5502`** — Parabolic SAR + RSI50 + candle colour scalp
  - Direction: `both`
  - Premise: SAR side of price, RSI side of 50 and candle colour all agree on a fast chart.
  - Citation: Parabolic SAR + RSI50 + candle colour scalp <51_trading_strategies_by_zebra_learn.txt> p.254-261
  - Notes: Heiken-Ashi colour proxied by plain candle colour.
- **`strategy_gen_zl_pinbar_range_reversal_3e53907c`** — Pin bar at range extreme, with-trend
  - Direction: `both`
  - Premise: In a trending range, a pin bar at the range extreme marks a failed breakout; fade it back into the range.
  - Citation: Pin bar at range extreme, with-trend <51_trading_strategies_by_zebra_learn.txt> p.399-404
  - Notes: Range extremes proxied by donchian(20); proximity 0.25 ATR.
- **`strategy_gen_zl_rsi_volume_osc_dip_575c7553`** — RSI 30/70 with volume-oscillator tandem
  - Direction: `both`
  - Premise: At a pivot, RSI and a volume oscillator reach their extremes together; enter on the reversal candle.
  - Citation: RSI 30/70 with volume-oscillator tandem <51_trading_strategies_by_zebra_learn.txt> p.108-115
  - Notes: Volume-oscillator periods not stated (5/10 assumed); Dukascopy tick volume is a proxy.
- **`strategy_gen_zl_rsi_vwap_scalp_06d50232`** — RSI extreme at session-VWAP snap-back
  - Direction: `both`
  - Premise: Session VWAP as fair-value magnet: RSI extreme while price holds/rejects VWAP gives a quick snap-back.
  - Citation: RSI extreme at session-VWAP snap-back <51_trading_strategies_by_zebra_learn.txt> p.272-279
  - Notes: Session VWAP (reset 00:00 UTC); the book's NSE anchor differs.
- **`strategy_gen_zl_supertrend_pivot_breakout_dc35a98a`** — Supertrend + prior-day breakout
  - Direction: `both`
  - Premise: Price beyond the prior day's extreme while on the trend side of the Supertrend continues intraday; Supertrend trails.
  - Citation: Supertrend + prior-day breakout <51_trading_strategies_by_zebra_learn.txt> p.90-97
  - Notes: R1/S1 pivot break proxied by prior-day high/low; Supertrend mult not stated (3.0 assumed).
- **`strategy_gen_zl_supertrend_rsi_positional_6c30444a`** — Supertrend flip + RSI 60/40 positional
  - Direction: `both`
  - Premise: RSI leaving the 40-60 zone with a Supertrend flip confirms a positional trend entry.
  - Citation: Supertrend flip + RSI 60/40 positional <51_trading_strategies_by_zebra_learn.txt> p.230-237
  - Notes: Supertrend/RSI periods not stated (10,3 / 14 assumed).
- **`strategy_gen_zl_triangle_volume_breakout_1b506fec`** — Triangle/range contraction breakout on volume
  - Direction: `long`
  - Premise: After a contraction (range < 5% of price) a high-volume bullish breakout continues the trend.
  - Citation: Triangle/range contraction breakout on volume <51_trading_strategies_by_zebra_learn.txt> p.42-50
  - Notes: Triangle trendlines not expressible; contraction+breakout is the declared proxy. Long-only cash-market strategy.
- **`strategy_gen_zl_willr_sma14_pullback_9fa5a92b`** — Williams %R 14 pullback to -50 with SMA14
  - Direction: `both`
  - Premise: In a trend, after Williams %R reached its extreme, a -50 midline recross resumes the trend with a minimal stop.
  - Citation: Williams %R 14 pullback to -50 with SMA14 <51_trading_strategies_by_zebra_learn.txt> p.30-34
  - Notes: Recent-extreme condition approximated with lag(3).

### `5_6172245617876665752.pdf`

- **`strategy_gen_5_6172245617876665752_breakout_0_396b9c32`** — 5_6172245617876665752 — breakout
  - Direction: `both`
  - Premise: Range/level breakout with volume expansion and failed-breakout avoidance.
  - Citation: 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.300
  - Notes: auto variant {'n_dc': 40, 'n_fast': 15, 'n_slow': 150, 'rsi_n': 2, 'lo': 12.0, 'hi': 88.0, 'vol_mult': 1.4, 'sl_value': 3.0, 'rr': 4.0}
- **`strategy_gen_5_6172245617876665752_candlestick_0_5ff58076`** — 5_6172245617876665752 — candlestick
  - Direction: `both`
  - Premise: Candlestick reversal/continuation signal filtered by trend.
  - Citation: 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.294
  - Notes: auto variant {'n_dc': 40, 'n_fast': 15, 'n_slow': 150, 'rsi_n': 2, 'lo': 12.0, 'hi': 88.0, 'vol_mult': 1.4, 'sl_value': 3.0, 'rr': 4.0}
- **`strategy_gen_5_6172245617876665752_fvg_0_37e605f9`** — 5_6172245617876665752 — fvg
  - Direction: `both`
  - Premise: Breakout aligned with an unmitigated fair-value gap / imbalance.
  - Citation: 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.254
  - Notes: auto variant {'n_dc': 40, 'n_fast': 15, 'n_slow': 150, 'rsi_n': 2, 'lo': 12.0, 'hi': 88.0, 'vol_mult': 1.4, 'sl_value': 3.0, 'rr': 4.0}
- **`strategy_gen_5_6172245617876665752_gap_continuation_0_cd0d7be6`** — 5_6172245617876665752 — gap_continuation
  - Direction: `both`
  - Premise: Trade in the direction of a gap that continues.
  - Citation: 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.325
  - Notes: auto variant {'n_dc': 40, 'n_fast': 15, 'n_slow': 150, 'rsi_n': 2, 'lo': 12.0, 'hi': 88.0, 'vol_mult': 1.4, 'sl_value': 3.0, 'rr': 4.0}
- **`strategy_gen_5_6172245617876665752_inside_bar_breakout_0_91b1f6f7`** — 5_6172245617876665752 — inside_bar_breakout
  - Direction: `both`
  - Premise: Enter when a prior inside bar breaks (compression -> expansion).
  - Citation: 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.325
  - Notes: auto variant {'n_dc': 40, 'n_fast': 15, 'n_slow': 150, 'rsi_n': 2, 'lo': 12.0, 'hi': 88.0, 'vol_mult': 1.4, 'sl_value': 3.0, 'rr': 4.0}
- **`strategy_gen_5_6172245617876665752_mean_reversion_0_02040ed4`** — 5_6172245617876665752 — mean_reversion
  - Direction: `both`
  - Premise: Fade short-term extremes only in the direction of the larger trend.
  - Citation: 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.320
  - Notes: auto variant {'n_dc': 40, 'n_fast': 15, 'n_slow': 150, 'rsi_n': 2, 'lo': 12.0, 'hi': 88.0, 'vol_mult': 1.4, 'sl_value': 3.0, 'rr': 4.0}
- **`strategy_gen_5_6172245617876665752_momentum_0_a336d0ab`** — 5_6172245617876665752 — momentum
  - Direction: `both`
  - Premise: Follow positive/negative rate-of-change with trend alignment.
  - Citation: 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.325
  - Notes: auto variant {'n_dc': 40, 'n_fast': 15, 'n_slow': 150, 'rsi_n': 2, 'lo': 12.0, 'hi': 88.0, 'vol_mult': 1.4, 'sl_value': 3.0, 'rr': 4.0}
- **`strategy_gen_5_6172245617876665752_prev_day_breakout_0_bd166b01`** — 5_6172245617876665752 — prev_day_breakout
  - Direction: `both`
  - Premise: Break of the prior session high/low.
  - Citation: 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.325
  - Notes: auto variant {'n_dc': 40, 'n_fast': 15, 'n_slow': 150, 'rsi_n': 2, 'lo': 12.0, 'hi': 88.0, 'vol_mult': 1.4, 'sl_value': 3.0, 'rr': 4.0}
- **`strategy_gen_5_6172245617876665752_range_fade_0_140d6d73`** — 5_6172245617876665752 — range_fade
  - Direction: `both`
  - Premise: Fade band extremes when short-term RSI is stretched.
  - Citation: 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.325
  - Notes: auto variant {'n_dc': 40, 'n_fast': 15, 'n_slow': 150, 'rsi_n': 2, 'lo': 12.0, 'hi': 88.0, 'vol_mult': 1.4, 'sl_value': 3.0, 'rr': 4.0}
- **`strategy_gen_5_6172245617876665752_trend_0_0ed63098`** — 5_6172245617876665752 — trend
  - Direction: `both`
  - Premise: Trade with the dominant trend using moving-average structure.
  - Citation: 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.214
  - Notes: auto variant {'n_dc': 40, 'n_fast': 15, 'n_slow': 150, 'rsi_n': 2, 'lo': 12.0, 'hi': 88.0, 'vol_mult': 1.4, 'sl_value': 3.0, 'rr': 4.0}
- **`strategy_gen_5_6172245617876665752_trend_pullback_0_30fbfbdc`** — 5_6172245617876665752 — trend_pullback
  - Direction: `both`
  - Premise: Buy pullbacks to a fast average inside a larger uptrend.
  - Citation: 5_6172245617876665752 <5_6172245617876665752.pdf> ch.? p.325
  - Notes: auto variant {'n_dc': 40, 'n_fast': 15, 'n_slow': 150, 'rsi_n': 2, 'lo': 12.0, 'hi': 88.0, 'vol_mult': 1.4, 'sl_value': 3.0, 'rr': 4.0}

### `building_reliable_trading_systems_tradable_strategies_that_perform` (new, books_2)

- **`strategy_gen_fit_donchian_reversal_20_b8988749`** — 20-day Donchian stop-and-reverse
  - Direction: `both`
  - Premise: Classic Donchian breakout reversal: go long on a new 20-day high, short on a new 20-day low (always-in).
  - Citation: 20-day Donchian stop-and-reverse <building_reliable_trading_systems_tradable_strategies_that_perform.txt> p.60-86
  - Notes: Book measures on closes; DSL donchian uses highs/lows (slight variant). 3-SD catastrophic stop not expressible (ATR proxy).
- **`strategy_gen_fit_dual_ma_40_80_11cf5e6c`** — 40/80 dual-MA crossover
  - Direction: `both`
  - Premise: A 40/80 MA pair confirmed the trend best on commodities; cross is the entry.
  - Citation: 40/80 dual-MA crossover <building_reliable_trading_systems_tradable_strategies_that_perform.txt> p.54-55
  - Notes: MA type not stated (SMA assumed).
- **`strategy_gen_fit_ma50_lookback_filter_b88b147a`** — 50-MA reversal with 110-bar trend filter
  - Direction: `both`
  - Premise: A 50-period MA reversal restricted to the 110-bar look-back trend direction (book's curve-fitting cautionary template).
  - Citation: 50-MA reversal with 110-bar trend filter <building_reliable_trading_systems_tradable_strategies_that_perform.txt> p.17-19
  - Notes: Treated as a template, not validated parameters (book's own caveat).
- **`strategy_gen_fit_stddev_breakout_2sd_79fedcf7`** — 80-bar 2-SD band breakout
  - Direction: `both`
  - Premise: Breaking a 2-standard-deviation band around the 80-bar average captures volatility expansion.
  - Citation: 80-bar 2-SD band breakout <building_reliable_trading_systems_tradable_strategies_that_perform.txt> p.59-63
  - Notes: BB k=2.0 encodes mean+/-2SD of closes.
- **`strategy_gen_fit_donchian_filtered_c7b347ee`** — Donchian with pullback + 70-day trend filter
  - Direction: `both`
  - Premise: Wait for a one-bar pullback after the 20-day breakout and trade only with the 70-day trend to cut whipsaws.
  - Citation: Donchian with pullback + 70-day trend filter <building_reliable_trading_systems_tradable_strategies_that_perform.txt> p.104-118
  - Notes: Setup-then-pullback encoded as yesterday-breakout + today-pullback. Absolute dollar vol cutoffs dropped (not transferable).
- **`strategy_gen_fit_fade_donchian_divergence_29b88e8c`** — Fade the 14-day breakout divergence
  - Direction: `both`
  - Premise: A new 14-day extreme that closes back against it had negative momentum follow-through on commodities; fade it.
  - Citation: Fade the 14-day breakout divergence <building_reliable_trading_systems_tradable_strategies_that_perform.txt> p.139-141
  - Notes: Momentum leg (14-bar ROC divergence) dropped; price setup only.
- **`strategy_gen_fit_gold_ma20_reversal_14aec798`** — Gold 20-day MA reversal (always-in)
  - Direction: `both`
  - Premise: A 20-period MA reversal on gold: long when the average turns up, short when it turns down (always in the market).
  - Citation: Gold 20-day MA reversal (always-in) <building_reliable_trading_systems_tradable_strategies_that_perform.txt> p.24-25
  - Notes: Book tested daily gold 1975-2011; reversal exits are the opposite signal. Applied on the trading timeframe.
- **`strategy_gen_fit_hourly_1sd_momentum_d3bdaf41`** — Hourly 1-SD momentum (10-bar)
  - Direction: `both`
  - Premise: On hourly bars commodities trend: buy closes >=1 SD above the 10-bar average, sell closes <=1 SD below.
  - Citation: Hourly 1-SD momentum (10-bar) <building_reliable_trading_systems_tradable_strategies_that_perform.txt> p.47-48
  - Notes: BB k=1.0 encodes mean+/-1SD; book exits at next day's close (time exit not expressible in the rule tree).
- **`strategy_gen_fit_gap_fade_open_8007a22f`** — Overnight gap fade
  - Direction: `both`
  - Premise: Commodity overnight gaps mean-revert; fade a gap beyond the prior day's extreme.
  - Citation: Overnight gap fade <building_reliable_trading_systems_tradable_strategies_that_perform.txt> p.142-144
  - Notes: Book exits next open (time exit not expressible); gold gaps are mainly weekend boundaries.
- **`strategy_gen_fit_rsi_trend_53_47_3dc17604`** — RSI used as trend (53/47)
  - Direction: `both`
  - Premise: RSI above a bullish threshold marks upward velocity; long >=53, short <=47 on the 80-bar RSI.
  - Citation: RSI used as trend (53/47) <building_reliable_trading_systems_tradable_strategies_that_perform.txt> p.57-63
  - Notes: Thresholds 53/47 exact; length swept 10-80, 80 used (top-3 entry).
- **`strategy_gen_fit_stock_donchian_scalp_8d_ac5bf964`** — Stock 8-day Donchian low-break scalp
  - Direction: `long`
  - Premise: Stocks mean-revert: buy weakness at an 8-day low, long-only.
  - Citation: Stock 8-day Donchian low-break scalp <building_reliable_trading_systems_tradable_strategies_that_perform.txt> p.73-80
  - Notes: Stock-specific mean-reversion (one-sided, excluded by the direction gate); time/profit exits not expressible.

### `mastering_the_trade_proven_techniques_for_profiting_from_intraday` (new, books_2)

- **`strategy_gen_carter_propulsion_ema_pullback_d7aa1001`** — 8/21 EMA propulsion pullback
  - Direction: `both`
  - Premise: After the 8 EMA crosses the 21 EMA, pullbacks to the 8 EMA with the trend offer entries on a fixed percent grid.
  - Citation: 8/21 EMA propulsion pullback <mastering_the_trade_proven_techniques_for_profiting_from_intraday.txt> p.373-376
  - Notes: Percent stop/target (0.5%/1%) engine-level; pullback = EMA8 touch with close on trend side of EMA21.
- **`strategy_gen_carter_brick_reversal_facebbba`** — Brick reversal breakout
  - Direction: `both`
  - Premise: After a three-close down brick, a break back above the earlier swing high joins the mid-day reversal.
  - Citation: Brick reversal breakout <mastering_the_trade_proven_techniques_for_profiting_from_intraday.txt> p.321-323
  - Notes: Brick line proxied by donchian(11) of the pre-decline swing.
- **`strategy_gen_carter_pivot_pullback_087f7ed6`** — Floor-pivot first-retracement
  - Direction: `both`
  - Premise: After price penetrates the prior-day midpoint pivot, the first retracement to it continues in the direction of the break.
  - Citation: Floor-pivot first-retracement <mastering_the_trade_proven_techniques_for_profiting_from_intraday.txt> p.185-194
  - Notes: Prior session close unavailable; prior-day H/L midpoint is the book's own traded level. Session 13-20 UTC ~ US hours.
- **`strategy_gen_carter_lohp_reversal_84447662`** — HOLP/LOHP reversal off the extreme bar
  - Direction: `both`
  - Premise: In an uptrend making new highs, a close below the recent low (near the high bar) shortens; the LOHP buys the mirror.
  - Citation: HOLP/LOHP reversal off the extreme bar <mastering_the_trade_proven_techniques_for_profiting_from_intraday.txt> p.349-353
  - Notes: Low-of-high-bar needs argmax state; proxied by recent-new-extreme context + 2-bar close break.
- **`strategy_gen_carter_gap_fade_53568383`** — Opening gap fade to prior extreme
  - Direction: `both`
  - Premise: Opening gaps in index futures fill the same day; fade a gap beyond the prior day's extreme.
  - Citation: Opening gap fade to prior extreme <mastering_the_trade_proven_techniques_for_profiting_from_intraday.txt> p.172-176
  - Notes: Prior-session close not a primitive; gap-beyond-prior-extreme is a stronger condition than the book's 1-pt minimum.
- **`strategy_gen_carter_rtm_atr_meanrev_d7729cd4`** — RTM mean-reversion to 13/21 EMA zone
  - Direction: `both`
  - Premise: Price reverts to the 13/21 EMA mean in the direction of the band slope; enter the pullback to the mean.
  - Citation: RTM mean-reversion to 13/21 EMA zone <mastering_the_trade_proven_techniques_for_profiting_from_intraday.txt> p.235-238
  - Notes: Author takes ~1 ATR of movement (tight target).
- **`strategy_gen_carter_squeeze_sneak_40c97766`** — Squeeze-wave sneak (B and C waves agree)
  - Direction: `both`
  - Premise: When a squeeze begins with the medium and long momentum waves above zero and rising, scale into longs before the fire-off.
  - Citation: Squeeze-wave sneak (B and C waves agree) <mastering_the_trade_proven_techniques_for_profiting_from_intraday.txt> p.285-294
  - Notes: TTM waves are proprietary; roc(15)/roc(30) sign+slope proxy (weakest mapping in the set). Scaling-in simplified to first bar.
- **`strategy_gen_carter_three_closes_b2304b44`** — Three consecutive closes momentum
  - Direction: `both`
  - Premise: Three consecutive higher closes flip long; three lower closes flip short (fully mechanical, any timeframe).
  - Citation: Three consecutive closes momentum <mastering_the_trade_proven_techniques_for_profiting_from_intraday.txt> p.302-305
  - Notes: Exit is the opposite three-close signal; no stop in the book.
- **`strategy_gen_carter_ttm_squeeze_a81bddc4`** — TTM squeeze fire-off
  - Direction: `both`
  - Premise: Bollinger bands contracting inside a volatility channel precede an expansion; the first close beyond the band in the momentum direction fires.
  - Citation: TTM squeeze fire-off <mastering_the_trade_proven_techniques_for_profiting_from_intraday.txt> p.247-251
  - Notes: Keltner channels not a primitive; squeeze proxied by BB width<2% of close (declared), momentum by roc(12) sign/slope.

### `pivots_patterns_and_intraday_swing_trades_derivatives_analysis` (new, books_2)

- **`strategy_gen_pv_ema_trampoline_89_200_7db7d162`** — 89/200 EMA trampoline (no-cross pullback)
  - Direction: `both`
  - Premise: On a trend day, a spike through the 200-EMA that closes back on the trend side resumes, provided the 89/200 have not crossed.
  - Citation: 89/200 EMA trampoline (no-cross pullback) <pivots_patterns_and_intraday_swing_trades_derivatives_analysis.txt> p.112-168
  - Notes: Pinch width 1% of close is a declared constant; 1-min book bars.
- **`strategy_gen_pv_fade_prev_day_break_50fc5a47`** — Fade the initial prior-day extreme break
  - Direction: `both`
  - Premise: Stops cluster beyond yesterday's extreme; the initial break that reclaims the level fades the stopped-out crowd.
  - Citation: Fade the initial prior-day extreme break <pivots_patterns_and_intraday_swing_trades_derivatives_analysis.txt> p.52-54
  - Notes: Reclaim-after-break encoding; floor-pivot numbers not expressible.
- **`strategy_gen_pv_orb_matched_extremes_7dbef375`** — Matched-extreme opening-range reversal
  - Direction: `both`
  - Premise: Two bars printing matching extremes at the opening range signal a failed breakout; enter the opposite end.
  - Citation: Matched-extreme opening-range reversal <pivots_patterns_and_intraday_swing_trades_derivatives_analysis.txt> p.38-39
  - Notes: Exact-price equality approximated by a $0.10 tolerance.
- **`strategy_gen_pv_midday_channel_breakout_9635eab9`** — Midday channel-contraction breakout
  - Direction: `both`
  - Premise: Midday congestion (tight range) resolving with a directional break continues toward the measured move.
  - Citation: Midday channel-contraction breakout <pivots_patterns_and_intraday_swing_trades_derivatives_analysis.txt> p.158-161
  - Notes: Channel width threshold 0.5% is a declared constant.
- **`strategy_gen_pv_kilroy_orb_reclaim_eaec6382`** — Midday ORB spike-and-reclaim (Kilroy)
  - Direction: `both`
  - Premise: A midday spike through the far side of the range that closes back inside is an in-trend re-entry signal.
  - Citation: Midday ORB spike-and-reclaim (Kilroy) <pivots_patterns_and_intraday_swing_trades_derivatives_analysis.txt> p.43-45
  - Notes: Opening range not a primitive; donchian(12) far-side proxy.
- **`strategy_gen_pv_orb_pennant_breakout_e81fa773`** — Opening pennant bracket breakout
  - Direction: `both`
  - Premise: Early-session compression (inside bar) bracketed by stop orders catches the opening breakout either way.
  - Citation: Opening pennant bracket breakout <pivots_patterns_and_intraday_swing_trades_derivatives_analysis.txt> p.36-37
  - Notes: Pennant geometry approximated by an inside-bar compression bar; breakout is taken on the bar after the compression.
- **`strategy_gen_pv_pre_breakout_pause_d1a91baf`** — Post-breakout pause bar continuation
  - Direction: `both`
  - Premise: After a thrust, a single opposite-colour pause bar; entering beyond it in the thrust direction reduces whipsaw.
  - Citation: Post-breakout pause bar continuation <pivots_patterns_and_intraday_swing_trades_derivatives_analysis.txt> p.142-145
  - Notes: Single-bar pause variant only; multi-bar pause not expressible.
- **`strategy_gen_pv_stoch_split_reversal_5e5850ee`** — Stochastic split momentum reversal
  - Direction: `both`
  - Premise: A stochastic hook back up after a deep oversold trip while %K recrosses %D signals the extreme will hold.
  - Citation: Stochastic split momentum reversal <pivots_patterns_and_intraday_swing_trades_derivatives_analysis.txt> p.136-140
  - Notes: Two-timeframe split construction dropped; single-frame K14/D7 hook.
- **`strategy_gen_pv_3bar_orb_reversal_7a1c1f89`** — Three-bar opening-range reversal
  - Direction: `both`
  - Premise: First three bars in a tight mini-trend, then a break the other way beyond the middle bar.
  - Citation: Three-bar opening-range reversal <pivots_patterns_and_intraday_swing_trades_derivatives_analysis.txt> p.33-35
  - Notes: 1-min book bars; session 13-15 UTC ~ US open (DST-dependent).

### `street_smarts_high_probability_short_term_trading_strategies_by` (new, books_2)

- **`strategy_gen_street_80_20_reversal_3cadc9ff`** — 80-20's: opposite-extreme day reversal
  - Direction: `both`
  - Premise: Yesterday opened near one extreme and closed near the other; today's penetration of yesterday's extreme that closes back inside reverses.
  - Citation: 80-20's: opposite-extreme day reversal <street_smarts_high_probability_short_term_trading_strategies_by.txt> p.35-36
  - Notes: Book is a day-trade scalp; daily-bar notions encoded on the bar series. Penetration depth (5-15 ticks) discretionary.
- **`strategy_gen_street_adx_gapper_383468a8`** — ADX Gapper: counter-gap with the trend
  - Direction: `both`
  - Premise: In a strong ADX trend, an open gapped against the trend that closes back through the prior extreme is a correction to buy/sell.
  - Citation: ADX Gapper: counter-gap with the trend <street_smarts_high_probability_short_term_trading_strategies_by.txt> p.67-70
  - Notes: +DI/-DI unavailable; trend(28) is the DI proxy. Gold gaps mainly at the UTC day boundary / weekend.
- **`strategy_gen_street_anti_stoch_hook_a34a4134`** — Anti: stochastic hook continuation
  - Direction: `both`
  - Premise: With the slow stochastic trending, a fast-stochastic hook back in the trend direction marks explosive continuation.
  - Citation: Anti: stochastic hook continuation <street_smarts_high_probability_short_term_trading_strategies_by.txt> p.52-53
  - Notes: 7-%K smoothed-4 / 10-%D mapped to stoch_k(n=7,k=4)/stoch_d(n=7,k=4,d=10).
- **`strategy_gen_street_holy_grail_adx_pullback_a4c1caae`** — Holy Grail: ADX trend pullback to 20-EMA
  - Direction: `both`
  - Premise: In a strong trend (ADX>30 rising), the first pullback to the 20-period EMA resumes the trend; enter on the prior-bar break.
  - Citation: Holy Grail: ADX trend pullback to 20-EMA <street_smarts_high_probability_short_term_trading_strategies_by.txt> p.62-63
  - Notes: Touch + prior-bar breakout collapsed into one bar-close rule.
- **`strategy_gen_street_id_nr4_breakout_67c21e14`** — ID/NR4 volatility-expansion breakout
  - Direction: `both`
  - Premise: An inside day that is also the narrowest range of the last four days precedes a trend day; bracket the break of its range.
  - Citation: ID/NR4 volatility-expansion breakout <street_smarts_high_probability_short_term_trading_strategies_by.txt> p.113-119
  - Notes: Daily-bar construction; on H1 lag(1)=prior hour. Brackets use prior-bar high/low as the NR4 bar extreme proxy.
- **`strategy_gen_street_momentum_pinball_b7b5f9f0`** — Momentum Pinball (RSI-2 + range break)
  - Direction: `both`
  - Premise: Short-term RSI exhaustion on day one plus a first-range breakout on day two captures a one-to-two day swing.
  - Citation: Momentum Pinball (RSI-2 + range break) <street_smarts_high_probability_short_term_trading_strategies_by.txt> p.40-41
  - Notes: LBR/RSI(3 of ROC1) proxied by rsi(2) on close; 'first hour range' proxied by donchian_high(1) (prior bar high).
- **`strategy_gen_street_turtle_soup_plus_one_161d5f71`** — Turtle Soup Plus One (day-two failed breakout)
  - Direction: `both`
  - Premise: Day one closes beyond the 20-day extreme; day two pierces it again but closes back inside. The day-two reversal is often larger.
  - Citation: Turtle Soup Plus One (day-two failed breakout) <street_smarts_high_probability_short_term_trading_strategies_by.txt> p.26-31
  - Notes: Day-one/day-two encoded as consecutive bars; n=460 is the H1 20-day proxy.
- **`strategy_gen_street_turtle_soup_20d_98b5c5eb`** — Turtle Soup: failed 20-day breakout fade
  - Direction: `both`
  - Premise: A new 20-day extreme that closes back inside the range traps breakout traders; fade the failed break.
  - Citation: Turtle Soup: failed 20-day breakout fade <street_smarts_high_probability_short_term_trading_strategies_by.txt> p.16-17
  - Notes: donchian n=460 ~20 trading days on H1 (~1840 on M15). 'prior extreme >=4 sessions old' qualifier not expressible; dropped.
- **`strategy_gen_street_whiplash_gap_reversal_cac5cbc5`** — Whiplash gap reversal
  - Direction: `both`
  - Premise: A morning gap against the prior day that closes back in the gap direction (top/bottom half of range) follows through overnight.
  - Citation: Whiplash gap reversal <street_smarts_high_probability_short_term_trading_strategies_by.txt> p.75
  - Notes: MOC entry approximated by next-open fill; day-range position kept.

### `supply_and_demand_trading_how_to_master_the_trading_zones_by_frank` (new, books_2)

- **`strategy_gen_sd_flip_zone_retest_1649c442`** — Broken zone flip retest
  - Direction: `both`
  - Premise: A decisively broken zone flips role; the first retest of the flipped level continues the new trend.
  - Citation: Broken zone flip retest <supply_and_demand_trading_how_to_master_the_trading_zones_by_frank.txt> p.89-94
  - Notes: Flip level = broken donchian extreme; retest = dip back to it with a close holding beyond.
- **`strategy_gen_sd_curve_bias_thirds_225f8433`** — Curve-position directional bias (thirds)
  - Direction: `both`
  - Premise: Price in the low/high third of its range only allows buys/sells; enter on a reversal candle in that third.
  - Citation: Curve-position directional bias (thirds) <supply_and_demand_trading_how_to_master_the_trading_zones_by_frank.txt> p.129-141
  - Notes: Single-timeframe donchian(40) band replaces HTF zone nesting.
- **`strategy_gen_sd_ending_gap_reversal_8ebeb5b3`** — Ending gap into opposing zone
  - Direction: `both`
  - Premise: A gap with the trend that runs into an opposing zone exhausts the move; the rejection at the zone reverses.
  - Citation: Ending gap into opposing zone <supply_and_demand_trading_how_to_master_the_trading_zones_by_frank.txt> p.109-112
  - Notes: Opposing-zone location proxied by donchian extremes.
- **`strategy_gen_sd_starting_gap_reversal_d97828fb`** — Starting gap counter-trend reversal
  - Direction: `both`
  - Premise: A gap against the prevailing trend signals a new imbalance; return into the pre-gap candle's zone that holds is the reversal entry.
  - Citation: Starting gap counter-trend reversal <supply_and_demand_trading_how_to_master_the_trading_zones_by_frank.txt> p.109-115
  - Notes: Pre-gap candle zone approximated by its high/low; gold gaps are mostly weekend boundaries.
- **`strategy_gen_sd_zone_confirmation_retest_7fc3b4d9`** — Supply/demand zone pierce-and-reject
  - Direction: `both`
  - Premise: Price pierces a fresh zone and a momentum candle closes back out of it; enter with the zone edge defining risk.
  - Citation: Supply/demand zone pierce-and-reject <supply_and_demand_trading_how_to_master_the_trading_zones_by_frank.txt> p.33-87
  - Notes: Zone detection proxied by donchian(20); base-count/ERC/freshness scoring not expressible.
- **`strategy_gen_sd_trendline_break_retest_321ec9c7`** — Trendline-break first continuation retest
  - Direction: `both`
  - Premise: After an over-extended trend breaks its line, the retest of the first continuation structure is the reversal entry.
  - Citation: Trendline-break first continuation retest <supply_and_demand_trading_how_to_master_the_trading_zones_by_frank.txt> p.97-107
  - Notes: >=3 continuation-structure counter and trendline drawing not expressible; swing-level break+retest encodes the principle.
- **`strategy_gen_sd_zone_limit_with_trend_1faaa013`** — With-trend limit at demand/supply zone
  - Direction: `both`
  - Premise: In a trend, a pin bar at a fresh zone (proximal line) is a passive zone entry with a tight distal stop.
  - Citation: With-trend limit at demand/supply zone <supply_and_demand_trading_how_to_master_the_trading_zones_by_frank.txt> p.44-77
  - Notes: Limit-at-zone mechanics approximated by next-open fill on the zone-touch bar.
- **`strategy_gen_sd_zone_pullback_stoch_b140183d`** — Zone test with washed-out momentum
  - Direction: `both`
  - Premise: In an uptrend, buy a demand-zone test only when momentum is washed out; CCI proxy via stochastic extremum.
  - Citation: Zone test with washed-out momentum <supply_and_demand_trading_how_to_master_the_trading_zones_by_frank.txt> p.117-124
  - Notes: CCI(-100) not a primitive; stochastic 20/80 is the declared proxy; 20-day MA kept as SMA20.

### `the_wyckoff_methodology_in_depth_how_to_trade_financial_markets` (new, books_2)

- **`strategy_gen_wy_buec_pullback_long_327104cb`** — Wyckoff BUEC (back-up to edge of creek)
  - Direction: `long`
  - Premise: After a decisive break of the range high, a narrow, low-volume pullback that holds above the range is the favourite low-risk entry.
  - Citation: Wyckoff BUEC (back-up to edge of creek) <the_wyckoff_methodology_in_depth_how_to_trade_financial_markets.txt> p.167-220
  - Notes: Breakout-state memory approximated by 'yesterday closed above the prior range high'.
- **`strategy_gen_wy_control_flip_934ee237`** — Wyckoff reversal-of-movement (control flip)
  - Direction: `both`
  - Premise: When the last significant bar's extreme is reclaimed by an opposite bar, control has flipped and the movement reverses.
  - Citation: Wyckoff reversal-of-movement (control flip) <the_wyckoff_methodology_in_depth_how_to_trade_financial_markets.txt> p.210-215
  - Notes: Last-significant-bar state approximated by previous bar; 1.5xATR significance declared.
- **`strategy_gen_wy_sos_bar_long_f5c1317a`** — Wyckoff sign-of-strength bar
  - Direction: `long`
  - Premise: A wide-range, high-volume bar closing at its highs and above prior resistance evidences institutional buying.
  - Citation: Wyckoff sign-of-strength bar <the_wyckoff_methodology_in_depth_how_to_trade_financial_markets.txt> p.162-209
  - Notes: Quantified per book's suggestion: 1.5xATR range, 1.5x volume, close above N-bar high.
- **`strategy_gen_wy_sow_bar_short_26abff30`** — Wyckoff sign-of-weakness bar
  - Direction: `short`
  - Premise: A wide-range, high-volume bearish bar closing at its lows and below prior support signals aggressive institutional selling.
  - Citation: Wyckoff sign-of-weakness bar <the_wyckoff_methodology_in_depth_how_to_trade_financial_markets.txt> p.164-220
  - Notes: Mirror of the SOS bar; same quantifications.
- **`strategy_gen_wy_spring_shakeout_long_de03b6dc`** — Wyckoff spring / terminal shakeout
  - Direction: `long`
  - Premise: A false breakdown below a developed range low that closes back inside transfers stock to strong hands and precedes markup.
  - Citation: Wyckoff spring / terminal shakeout <the_wyckoff_methodology_in_depth_how_to_trade_financial_markets.txt> p.137-147
  - Notes: Range definition judgmental; donchian(20) proxy. Low-volume spring directly tradable; high-volume waits for the test.
- **`strategy_gen_wy_spring_test_long_8a2ba54f`** — Wyckoff spring test (no-supply)
  - Direction: `long`
  - Premise: After a spring, a low-volume, narrow test that holds above the spring low confirms the offer is exhausted.
  - Citation: Wyckoff spring test (no-supply) <the_wyckoff_methodology_in_depth_how_to_trade_financial_markets.txt> p.130-149
  - Notes: Spring-occurred state not expressible; 'test holds near range low on falling volume' is the proxy. 0.5xATR proximity is declared.
- **`strategy_gen_wy_utad_short_29f8b69b`** — Wyckoff UTAD (upthrust after distribution)
  - Direction: `short`
  - Premise: A false breakout above a developed range high that closes back inside traps breakout buyers and precedes markdown.
  - Citation: Wyckoff UTAD (upthrust after distribution) <the_wyckoff_methodology_in_depth_how_to_trade_financial_markets.txt> p.150-153
  - Notes: Mirror of the spring; range/donchian(20) proxy.
- **`strategy_gen_wy_utad_test_short_017b5573`** — Wyckoff UTAD test (no-demand)
  - Direction: `short`
  - Premise: After a UTAD, a rally that halts below the UTAD high on reduced range and volume is the professional short entry.
  - Citation: Wyckoff UTAD test (no-demand) <the_wyckoff_methodology_in_depth_how_to_trade_financial_markets.txt> p.132-200
  - Notes: UTAD-state tracking judgmental; proximity 0.5xATR declared.

### `trading_mastermind_become_a_trading_expert_from_scratch_by_zebralearn` (new, books_2)

- **`strategy_gen_zlm_ema_cross_adx_3173d799`** — 9/18 EMA cross with ADX>25 filter
  - Direction: `both`
  - Premise: Short/long EMA crossovers in trendy markets; ADX>25 removes the sideways whipsaw.
  - Citation: 9/18 EMA cross with ADX>25 filter <trading_mastermind_become_a_trading_expert_from_scratch_by_zebralearn.txt> p.121-175
  - Notes: 9/18 EMA and ADX>25 literal; ADX period 14 assumed.
- **`strategy_gen_zlm_bb_fade_rsi_51da4547`** — Bollinger band fade with RSI confirmation
  - Direction: `both`
  - Premise: Price closing outside a Bollinger band reverts to the mean; RSI oversold/overbought confirms the fade.
  - Citation: Bollinger band fade with RSI confirmation <trading_mastermind_become_a_trading_expert_from_scratch_by_zebralearn.txt> p.170-184
  - Notes: Band parameters 20/2.0 assumed (book never fixes them).
- **`strategy_gen_zlm_pattern_breakout_volume_19c7852f`** — Chart-pattern breakout with volume
  - Direction: `both`
  - Premise: All chart patterns trade the same: wait for the boundary breakout, heavy volume strengthens conviction.
  - Citation: Chart-pattern breakout with volume <trading_mastermind_become_a_trading_expert_from_scratch_by_zebralearn.txt> p.216-249
  - Notes: Pattern detection is chart-reading; N-bar range breakout + volume is the expressible core.
- **`strategy_gen_zlm_dark_cloud_piercing_b164df4d`** — Dark-cloud / piercing reversal
  - Direction: `both`
  - Premise: A candle opening beyond the prior body but closing back inside it reverses the trend (dark cloud / piercing).
  - Citation: Dark-cloud / piercing reversal <trading_mastermind_become_a_trading_expert_from_scratch_by_zebralearn.txt> p.84-85
  - Notes: Prior-body containment rebuilt from open/close arithmetic.
- **`strategy_gen_zlm_doji_reversal_e5b69f0a`** — Doji reversal after directional move
  - Direction: `both`
  - Premise: A doji after a directional move signals the controlling side losing grip; the next bar confirms the reversal.
  - Citation: Doji reversal after directional move <trading_mastermind_become_a_trading_expert_from_scratch_by_zebralearn.txt> p.63-66
  - Notes: Open-vs-doji-close confirmation happens at fill time; dropped in the bar-close engine (next-open entry after doji).
- **`strategy_gen_zlm_engulfing_reversal_71d9c3ad`** — Engulfing reversal in counter-trend
  - Direction: `both`
  - Premise: A candle body that engulfs the prior opposite body in a counter-trend marks control transfer and reverses.
  - Citation: Engulfing reversal in counter-trend <trading_mastermind_become_a_trading_expert_from_scratch_by_zebralearn.txt> p.72-74
  - Notes: Prior-trend length (10) is our proxy; engulfing is the literal event.
- **`strategy_gen_zlm_harami_reversal_ddc0d0ab`** — Harami (inside) reversal
  - Direction: `both`
  - Premise: A small opposite candle contained in a large candle's body shows stalling; a reversal follows.
  - Citation: Harami (inside) reversal <trading_mastermind_become_a_trading_expert_from_scratch_by_zebralearn.txt> p.79-81
  - Notes: DSL inside = range containment (book uses body containment).
- **`strategy_gen_zlm_macd_signal_cross_ca899b5a`** — MACD signal-line cross
  - Direction: `both`
  - Premise: The MACD line crossing its 9-period signal line generates buy/sell signals.
  - Citation: MACD signal-line cross <trading_mastermind_become_a_trading_expert_from_scratch_by_zebralearn.txt> p.204-208
  - Notes: 12/26/9 literal; book notes many false crosses (pair with a gate).

### `5_6228802820972216862.pdf`

- **`strategy_gen_5_6228802820972216862_breakout_0_f05bab93`** — 5_6228802820972216862 — breakout
  - Direction: `both`
  - Premise: Range/level breakout with volume expansion and failed-breakout avoidance.
  - Citation: 5_6228802820972216862 <5_6228802820972216862.pdf> ch.? p.410
  - Notes: auto variant {'n_dc': 10, 'n_fast': 20, 'n_slow': 200, 'rsi_n': 2, 'lo': 10.0, 'hi': 90.0, 'vol_mult': 1.2, 'sl_value': 1.5, 'rr': 2.0}
- **`strategy_gen_5_6228802820972216862_fvg_0_a68ba9b6`** — 5_6228802820972216862 — fvg
  - Direction: `both`
  - Premise: Breakout aligned with an unmitigated fair-value gap / imbalance.
  - Citation: 5_6228802820972216862 <5_6228802820972216862.pdf> ch.? p.411
  - Notes: auto variant {'n_dc': 10, 'n_fast': 20, 'n_slow': 200, 'rsi_n': 2, 'lo': 10.0, 'hi': 90.0, 'vol_mult': 1.2, 'sl_value': 1.5, 'rr': 2.0}
- **`strategy_gen_5_6228802820972216862_mean_reversion_0_020b8c25`** — 5_6228802820972216862 — mean_reversion
  - Direction: `both`
  - Premise: Fade short-term extremes only in the direction of the larger trend.
  - Citation: 5_6228802820972216862 <5_6228802820972216862.pdf> ch.? p.342
  - Notes: auto variant {'n_dc': 10, 'n_fast': 20, 'n_slow': 200, 'rsi_n': 2, 'lo': 10.0, 'hi': 90.0, 'vol_mult': 1.2, 'sl_value': 1.5, 'rr': 2.0}
- **`strategy_gen_5_6228802820972216862_momentum_0_1567c2e1`** — 5_6228802820972216862 — momentum
  - Direction: `both`
  - Premise: Follow positive/negative rate-of-change with trend alignment.
  - Citation: 5_6228802820972216862 <5_6228802820972216862.pdf> ch.? p.373
  - Notes: auto variant {'n_dc': 10, 'n_fast': 20, 'n_slow': 200, 'rsi_n': 2, 'lo': 10.0, 'hi': 90.0, 'vol_mult': 1.2, 'sl_value': 1.5, 'rr': 2.0}
- **`strategy_gen_5_6228802820972216862_range_fade_0_710a341c`** — 5_6228802820972216862 — range_fade
  - Direction: `both`
  - Premise: Fade band extremes when short-term RSI is stretched.
  - Citation: 5_6228802820972216862 <5_6228802820972216862.pdf> ch.? p.373
  - Notes: auto variant {'n_dc': 10, 'n_fast': 20, 'n_slow': 200, 'rsi_n': 2, 'lo': 10.0, 'hi': 90.0, 'vol_mult': 1.2, 'sl_value': 1.5, 'rr': 2.0}
- **`strategy_gen_5_6228802820972216862_trend_0_e48ec38f`** — 5_6228802820972216862 — trend
  - Direction: `both`
  - Premise: Trade with the dominant trend using moving-average structure.
  - Citation: 5_6228802820972216862 <5_6228802820972216862.pdf> ch.? p.368
  - Notes: auto variant {'n_dc': 10, 'n_fast': 20, 'n_slow': 200, 'rsi_n': 2, 'lo': 10.0, 'hi': 90.0, 'vol_mult': 1.2, 'sl_value': 1.5, 'rr': 2.0}
- **`strategy_gen_5_6228802820972216862_trend_pullback_0_29c821a6`** — 5_6228802820972216862 — trend_pullback
  - Direction: `both`
  - Premise: Buy pullbacks to a fast average inside a larger uptrend.
  - Citation: 5_6228802820972216862 <5_6228802820972216862.pdf> ch.? p.373
  - Notes: auto variant {'n_dc': 10, 'n_fast': 20, 'n_slow': 200, 'rsi_n': 2, 'lo': 10.0, 'hi': 90.0, 'vol_mult': 1.2, 'sl_value': 1.5, 'rr': 2.0}

### `5_6334429699007053934.pdf`

- **`strategy_gen_5_6334429699007053934_breakout_0_e900f8ef`** — 5_6334429699007053934 — breakout
  - Direction: `both`
  - Premise: Range/level breakout with volume expansion and failed-breakout avoidance.
  - Citation: 5_6334429699007053934 <5_6334429699007053934.pdf> ch.PART ONE Chart Patterns 9 p.163
  - Notes: auto variant {'n_dc': 30, 'n_fast': 34, 'n_slow': 100, 'rsi_n': 3, 'lo': 15.0, 'hi': 85.0, 'vol_mult': 1.3, 'sl_value': 2.5, 'rr': 3.0}
- **`strategy_gen_5_6334429699007053934_fvg_0_ce6317c0`** — 5_6334429699007053934 — fvg
  - Direction: `both`
  - Premise: Breakout aligned with an unmitigated fair-value gap / imbalance.
  - Citation: 5_6334429699007053934 <5_6334429699007053934.pdf> ch.PART ONE Chart Patterns 9 p.271
  - Notes: auto variant {'n_dc': 30, 'n_fast': 34, 'n_slow': 100, 'rsi_n': 3, 'lo': 15.0, 'hi': 85.0, 'vol_mult': 1.3, 'sl_value': 2.5, 'rr': 3.0}
- **`strategy_gen_5_6334429699007053934_mean_reversion_0_961c940b`** — 5_6334429699007053934 — mean_reversion
  - Direction: `both`
  - Premise: Fade short-term extremes only in the direction of the larger trend.
  - Citation: 5_6334429699007053934 <5_6334429699007053934.pdf> ch.PART ONE Chart Patterns 9 p.61
  - Notes: auto variant {'n_dc': 30, 'n_fast': 34, 'n_slow': 100, 'rsi_n': 3, 'lo': 15.0, 'hi': 85.0, 'vol_mult': 1.3, 'sl_value': 2.5, 'rr': 3.0}
- **`strategy_gen_5_6334429699007053934_momentum_0_8aee1bf6`** — 5_6334429699007053934 — momentum
  - Direction: `both`
  - Premise: Follow positive/negative rate-of-change with trend alignment.
  - Citation: 5_6334429699007053934 <5_6334429699007053934.pdf> ch.PART ONE Chart Patterns 9 p.365
  - Notes: auto variant {'n_dc': 30, 'n_fast': 34, 'n_slow': 100, 'rsi_n': 3, 'lo': 15.0, 'hi': 85.0, 'vol_mult': 1.3, 'sl_value': 2.5, 'rr': 3.0}
- **`strategy_gen_5_6334429699007053934_range_fade_0_0297e662`** — 5_6334429699007053934 — range_fade
  - Direction: `both`
  - Premise: Fade band extremes when short-term RSI is stretched.
  - Citation: 5_6334429699007053934 <5_6334429699007053934.pdf> ch.PART ONE Chart Patterns 9 p.365
  - Notes: auto variant {'n_dc': 30, 'n_fast': 34, 'n_slow': 100, 'rsi_n': 3, 'lo': 15.0, 'hi': 85.0, 'vol_mult': 1.3, 'sl_value': 2.5, 'rr': 3.0}
- **`strategy_gen_5_6334429699007053934_trend_0_f464aeb3`** — 5_6334429699007053934 — trend
  - Direction: `both`
  - Premise: Trade with the dominant trend using moving-average structure.
  - Citation: 5_6334429699007053934 <5_6334429699007053934.pdf> ch.PART ONE Chart Patterns 9 p.365
  - Notes: auto variant {'n_dc': 30, 'n_fast': 34, 'n_slow': 100, 'rsi_n': 3, 'lo': 15.0, 'hi': 85.0, 'vol_mult': 1.3, 'sl_value': 2.5, 'rr': 3.0}
- **`strategy_gen_5_6334429699007053934_trend_pullback_0_a093675c`** — 5_6334429699007053934 — trend_pullback
  - Direction: `both`
  - Premise: Buy pullbacks to a fast average inside a larger uptrend.
  - Citation: 5_6334429699007053934 <5_6334429699007053934.pdf> ch.PART ONE Chart Patterns 9 p.365
  - Notes: auto variant {'n_dc': 30, 'n_fast': 34, 'n_slow': 100, 'rsi_n': 3, 'lo': 15.0, 'hi': 85.0, 'vol_mult': 1.3, 'sl_value': 2.5, 'rr': 3.0}

### `John_Burford_Tramline_Trading_A_practical_guide_to_swing_trading.pdf`

- **`strategy_gen_john_burford_tramline_trading_a_practica_breakou_260636c0`** — John Burford Tramline Trading A practical guide to swing tra — breakout
  - Direction: `both`
  - Premise: Range/level breakout with volume expansion and failed-breakout avoidance.
  - Citation: John Burford Tramline Trading A practical guide to swing trading <John_Burford_Tramline_Trading_A_practical_guide_to_swing_trading.pdf> ch.Part 1: The Tramline Trading Method p.27
  - Notes: auto variant {'n_dc': 55, 'n_fast': 21, 'n_slow': 200, 'rsi_n': 2, 'lo': 5.0, 'hi': 95.0, 'vol_mult': 1.8, 'sl_value': 2.0, 'rr': 1.5}
- **`strategy_gen_john_burford_tramline_trading_a_practica_fvg_0_7c060ee5`** — John Burford Tramline Trading A practical guide to swing tra — fvg
  - Direction: `both`
  - Premise: Breakout aligned with an unmitigated fair-value gap / imbalance.
  - Citation: John Burford Tramline Trading A practical guide to swing trading <John_Burford_Tramline_Trading_A_practical_guide_to_swing_trading.pdf> ch.Part 3: My Trading Diary p.168
  - Notes: auto variant {'n_dc': 55, 'n_fast': 21, 'n_slow': 200, 'rsi_n': 2, 'lo': 5.0, 'hi': 95.0, 'vol_mult': 1.8, 'sl_value': 2.0, 'rr': 1.5}
- **`strategy_gen_john_burford_tramline_trading_a_practica_mean_re_e1e6f27a`** — John Burford Tramline Trading A practical guide to swing tra — mean_reversion
  - Direction: `both`
  - Premise: Fade short-term extremes only in the direction of the larger trend.
  - Citation: John Burford Tramline Trading A practical guide to swing trading <John_Burford_Tramline_Trading_A_practical_guide_to_swing_trading.pdf> ch.Part 2: How To Trade The Tramline Method p.118
  - Notes: auto variant {'n_dc': 55, 'n_fast': 21, 'n_slow': 200, 'rsi_n': 2, 'lo': 5.0, 'hi': 95.0, 'vol_mult': 1.8, 'sl_value': 2.0, 'rr': 1.5}
- **`strategy_gen_john_burford_tramline_trading_a_practica_momentu_99869f35`** — John Burford Tramline Trading A practical guide to swing tra — momentum
  - Direction: `both`
  - Premise: Follow positive/negative rate-of-change with trend alignment.
  - Citation: John Burford Tramline Trading A practical guide to swing trading <John_Burford_Tramline_Trading_A_practical_guide_to_swing_trading.pdf> ch.Part 3: My Trading Diary p.228
  - Notes: auto variant {'n_dc': 55, 'n_fast': 21, 'n_slow': 200, 'rsi_n': 2, 'lo': 5.0, 'hi': 95.0, 'vol_mult': 1.8, 'sl_value': 2.0, 'rr': 1.5}
- **`strategy_gen_john_burford_tramline_trading_a_practica_range_f_2e013d90`** — John Burford Tramline Trading A practical guide to swing tra — range_fade
  - Direction: `both`
  - Premise: Fade band extremes when short-term RSI is stretched.
  - Citation: John Burford Tramline Trading A practical guide to swing trading <John_Burford_Tramline_Trading_A_practical_guide_to_swing_trading.pdf> ch.Part 3: My Trading Diary p.228
  - Notes: auto variant {'n_dc': 55, 'n_fast': 21, 'n_slow': 200, 'rsi_n': 2, 'lo': 5.0, 'hi': 95.0, 'vol_mult': 1.8, 'sl_value': 2.0, 'rr': 1.5}
- **`strategy_gen_john_burford_tramline_trading_a_practica_trend_0_6de0a30b`** — John Burford Tramline Trading A practical guide to swing tra — trend
  - Direction: `both`
  - Premise: Trade with the dominant trend using moving-average structure.
  - Citation: John Burford Tramline Trading A practical guide to swing trading <John_Burford_Tramline_Trading_A_practical_guide_to_swing_trading.pdf> ch.Part 2: How To Trade The Tramline Method p.116
  - Notes: auto variant {'n_dc': 55, 'n_fast': 21, 'n_slow': 200, 'rsi_n': 2, 'lo': 5.0, 'hi': 95.0, 'vol_mult': 1.8, 'sl_value': 2.0, 'rr': 1.5}
- **`strategy_gen_john_burford_tramline_trading_a_practica_trend_p_abb0d98d`** — John Burford Tramline Trading A practical guide to swing tra — trend_pullback
  - Direction: `both`
  - Premise: Buy pullbacks to a fast average inside a larger uptrend.
  - Citation: John Burford Tramline Trading A practical guide to swing trading <John_Burford_Tramline_Trading_A_practical_guide_to_swing_trading.pdf> ch.Part 3: My Trading Diary p.228
  - Notes: auto variant {'n_dc': 55, 'n_fast': 21, 'n_slow': 200, 'rsi_n': 2, 'lo': 5.0, 'hi': 95.0, 'vol_mult': 1.8, 'sl_value': 2.0, 'rr': 1.5}

### `R_Schabacker_Technical_Analysis_and_Stock_Market_Profits_Harriman.pdf`

- **`strategy_gen_r_schabacker_technical_analysis_and_stoc_breakou_fa84d9fb`** — R Schabacker Technical Analysis and Stock Market Profits Har — breakout
  - Direction: `both`
  - Premise: Range/level breakout with volume expansion and failed-breakout avoidance.
  - Citation: R Schabacker Technical Analysis and Stock Market Profits Harriman <R_Schabacker_Technical_Analysis_and_Stock_Market_Profits_Harriman.pdf> ch.? p.381
  - Notes: auto variant {'n_dc': 15, 'n_fast': 30, 'n_slow': 250, 'rsi_n': 4, 'lo': 20.0, 'hi': 80.0, 'vol_mult': 1.1, 'sl_value': 1.5, 'rr': 1.5}
- **`strategy_gen_r_schabacker_technical_analysis_and_stoc_fvg_0_e67505e8`** — R Schabacker Technical Analysis and Stock Market Profits Har — fvg
  - Direction: `both`
  - Premise: Breakout aligned with an unmitigated fair-value gap / imbalance.
  - Citation: R Schabacker Technical Analysis and Stock Market Profits Harriman <R_Schabacker_Technical_Analysis_and_Stock_Market_Profits_Harriman.pdf> ch.? p.270
  - Notes: auto variant {'n_dc': 15, 'n_fast': 30, 'n_slow': 250, 'rsi_n': 4, 'lo': 20.0, 'hi': 80.0, 'vol_mult': 1.1, 'sl_value': 1.5, 'rr': 1.5}
- **`strategy_gen_r_schabacker_technical_analysis_and_stoc_mean_re_1ec7f1b5`** — R Schabacker Technical Analysis and Stock Market Profits Har — mean_reversion
  - Direction: `both`
  - Premise: Fade short-term extremes only in the direction of the larger trend.
  - Citation: R Schabacker Technical Analysis and Stock Market Profits Harriman <R_Schabacker_Technical_Analysis_and_Stock_Market_Profits_Harriman.pdf> ch.? p.242
  - Notes: auto variant {'n_dc': 15, 'n_fast': 30, 'n_slow': 250, 'rsi_n': 4, 'lo': 20.0, 'hi': 80.0, 'vol_mult': 1.1, 'sl_value': 1.5, 'rr': 1.5}
- **`strategy_gen_r_schabacker_technical_analysis_and_stoc_momentu_348a00c4`** — R Schabacker Technical Analysis and Stock Market Profits Har — momentum
  - Direction: `both`
  - Premise: Follow positive/negative rate-of-change with trend alignment.
  - Citation: R Schabacker Technical Analysis and Stock Market Profits Harriman <R_Schabacker_Technical_Analysis_and_Stock_Market_Profits_Harriman.pdf> ch.? p.286
  - Notes: auto variant {'n_dc': 15, 'n_fast': 30, 'n_slow': 250, 'rsi_n': 4, 'lo': 20.0, 'hi': 80.0, 'vol_mult': 1.1, 'sl_value': 1.5, 'rr': 1.5}
- **`strategy_gen_r_schabacker_technical_analysis_and_stoc_range_f_77e66909`** — R Schabacker Technical Analysis and Stock Market Profits Har — range_fade
  - Direction: `both`
  - Premise: Fade band extremes when short-term RSI is stretched.
  - Citation: R Schabacker Technical Analysis and Stock Market Profits Harriman <R_Schabacker_Technical_Analysis_and_Stock_Market_Profits_Harriman.pdf> ch.? p.286
  - Notes: auto variant {'n_dc': 15, 'n_fast': 30, 'n_slow': 250, 'rsi_n': 4, 'lo': 20.0, 'hi': 80.0, 'vol_mult': 1.1, 'sl_value': 1.5, 'rr': 1.5}
- **`strategy_gen_r_schabacker_technical_analysis_and_stoc_trend_0_00aa1e99`** — R Schabacker Technical Analysis and Stock Market Profits Har — trend
  - Direction: `both`
  - Premise: Trade with the dominant trend using moving-average structure.
  - Citation: R Schabacker Technical Analysis and Stock Market Profits Harriman <R_Schabacker_Technical_Analysis_and_Stock_Market_Profits_Harriman.pdf> ch.? p.286
  - Notes: auto variant {'n_dc': 15, 'n_fast': 30, 'n_slow': 250, 'rsi_n': 4, 'lo': 20.0, 'hi': 80.0, 'vol_mult': 1.1, 'sl_value': 1.5, 'rr': 1.5}
- **`strategy_gen_r_schabacker_technical_analysis_and_stoc_trend_p_b4faf681`** — R Schabacker Technical Analysis and Stock Market Profits Har — trend_pullback
  - Direction: `both`
  - Premise: Buy pullbacks to a fast average inside a larger uptrend.
  - Citation: R Schabacker Technical Analysis and Stock Market Profits Harriman <R_Schabacker_Technical_Analysis_and_Stock_Market_Profits_Harriman.pdf> ch.? p.286
  - Notes: auto variant {'n_dc': 15, 'n_fast': 30, 'n_slow': 250, 'rsi_n': 4, 'lo': 20.0, 'hi': 80.0, 'vol_mult': 1.1, 'sl_value': 1.5, 'rr': 1.5}

### `Tools_and_tactics_for_Daytrading.pdf`

- **`strategy_gen_tools_and_tactics_for_daytrading_breakout_0_759842a6`** — Tools and tactics for Daytrading — breakout
  - Direction: `both`
  - Premise: Range/level breakout with volume expansion and failed-breakout avoidance.
  - Citation: Tools and tactics for Daytrading <Tools_and_tactics_for_Daytrading.pdf> ch.Chapter 19 Conclusion 355 p.345
  - Notes: auto variant {'n_dc': 12, 'n_fast': 40, 'n_slow': 200, 'rsi_n': 3, 'lo': 10.0, 'hi': 90.0, 'vol_mult': 1.25, 'sl_value': 2.0, 'rr': 6.0}
- **`strategy_gen_tools_and_tactics_for_daytrading_fvg_0_de3e7d80`** — Tools and tactics for Daytrading — fvg
  - Direction: `both`
  - Premise: Breakout aligned with an unmitigated fair-value gap / imbalance.
  - Citation: Tools and tactics for Daytrading <Tools_and_tactics_for_Daytrading.pdf> ch.Chapter 19 Conclusion 355 p.308
  - Notes: auto variant {'n_dc': 12, 'n_fast': 40, 'n_slow': 200, 'rsi_n': 3, 'lo': 10.0, 'hi': 90.0, 'vol_mult': 1.25, 'sl_value': 2.0, 'rr': 6.0}
- **`strategy_gen_tools_and_tactics_for_daytrading_mean_reversion__d393399f`** — Tools and tactics for Daytrading — mean_reversion
  - Direction: `both`
  - Premise: Fade short-term extremes only in the direction of the larger trend.
  - Citation: Tools and tactics for Daytrading <Tools_and_tactics_for_Daytrading.pdf> ch.Chapter 19 Conclusion 355 p.215
  - Notes: auto variant {'n_dc': 12, 'n_fast': 40, 'n_slow': 200, 'rsi_n': 3, 'lo': 10.0, 'hi': 90.0, 'vol_mult': 1.25, 'sl_value': 2.0, 'rr': 6.0}
- **`strategy_gen_tools_and_tactics_for_daytrading_momentum_0_f3f6f11d`** — Tools and tactics for Daytrading — momentum
  - Direction: `both`
  - Premise: Follow positive/negative rate-of-change with trend alignment.
  - Citation: Tools and tactics for Daytrading <Tools_and_tactics_for_Daytrading.pdf> ch.Chapter 19 Conclusion 355 p.159
  - Notes: auto variant {'n_dc': 12, 'n_fast': 40, 'n_slow': 200, 'rsi_n': 3, 'lo': 10.0, 'hi': 90.0, 'vol_mult': 1.25, 'sl_value': 2.0, 'rr': 6.0}
- **`strategy_gen_tools_and_tactics_for_daytrading_range_fade_0_e445247a`** — Tools and tactics for Daytrading — range_fade
  - Direction: `both`
  - Premise: Fade band extremes when short-term RSI is stretched.
  - Citation: Tools and tactics for Daytrading <Tools_and_tactics_for_Daytrading.pdf> ch.Chapter 19 Conclusion 355 p.159
  - Notes: auto variant {'n_dc': 12, 'n_fast': 40, 'n_slow': 200, 'rsi_n': 3, 'lo': 10.0, 'hi': 90.0, 'vol_mult': 1.25, 'sl_value': 2.0, 'rr': 6.0}
- **`strategy_gen_tools_and_tactics_for_daytrading_trend_0_a5c90603`** — Tools and tactics for Daytrading — trend
  - Direction: `both`
  - Premise: Trade with the dominant trend using moving-average structure.
  - Citation: Tools and tactics for Daytrading <Tools_and_tactics_for_Daytrading.pdf> ch.Chapter 19 Conclusion 355 p.270
  - Notes: auto variant {'n_dc': 12, 'n_fast': 40, 'n_slow': 200, 'rsi_n': 3, 'lo': 10.0, 'hi': 90.0, 'vol_mult': 1.25, 'sl_value': 2.0, 'rr': 6.0}
- **`strategy_gen_tools_and_tactics_for_daytrading_trend_pullback__6dd9b1b4`** — Tools and tactics for Daytrading — trend_pullback
  - Direction: `both`
  - Premise: Buy pullbacks to a fast average inside a larger uptrend.
  - Citation: Tools and tactics for Daytrading <Tools_and_tactics_for_Daytrading.pdf> ch.Chapter 19 Conclusion 355 p.159
  - Notes: auto variant {'n_dc': 12, 'n_fast': 40, 'n_slow': 200, 'rsi_n': 3, 'lo': 10.0, 'hi': 90.0, 'vol_mult': 1.25, 'sl_value': 2.0, 'rr': 6.0}

### `trade_what_you_see_how_to_profit_from_pattern_recognition_by_larry` (new, books_2)

- **`strategy_gen_pw_abcd_confirmation_5108eb20`** — AB=CD completion with confirmation bar
  - Direction: `both`
  - Premise: Price at a fresh swing extreme completing a measured move, confirmed by a reversal candle, marks the D reversal.
  - Citation: AB=CD completion with confirmation bar <trade_what_you_see_how_to_profit_from_pattern_recognition_by_larry.txt> p.52-64
  - Notes: AB=CD projection & Fib ratios not expressible; fresh extreme + reversal candle is the declared proxy.
- **`strategy_gen_pw_double_bottom_reclaim_b0de5ff4`** — Double bottom stop-run reclaim
  - Direction: `both`
  - Premise: A second low that barely ticks through the first then reverses on a wide-range bar is a momentum-shift long.
  - Citation: Double bottom stop-run reclaim <trade_what_you_see_how_to_profit_from_pattern_recognition_by_larry.txt> p.129-132
  - Notes: Two-swing structure dropped; wide range = 2x ATR(14).
- **`strategy_gen_pw_gartley_trend_retest_363b7674`** — Gartley 222 with-trend retest
  - Direction: `both`
  - Premise: A deep with-trend retracement (higher low in an uptrend) completes the 222 and resumes the trend.
  - Citation: Gartley 222 with-trend retest <trade_what_you_see_how_to_profit_from_pattern_recognition_by_larry.txt> p.71-78
  - Notes: XA/AB/BC/CD geometry dropped; trend=EMA50, deep pullback=EMA20.
- **`strategy_gen_pw_nr7_breakout_8ecf75bd`** — NR7 breakout
  - Direction: `both`
  - Premise: The narrowest range of the last seven bars precedes expansion; break of the prior day's extreme runs.
  - Citation: NR7 breakout <trade_what_you_see_how_to_profit_from_pattern_recognition_by_larry.txt> p.146
  - Notes: NR7 fully expressible; exit inherited from trend-day chapter.
- **`strategy_gen_pw_opening_price_retracement_fe8a4e37`** — Opening-price pullback continuation
  - Direction: `both`
  - Premise: 30-60 minutes in, price holding above (below) the session anchor and printing a reversal candle continues away from the open.
  - Citation: Opening-price pullback continuation <trade_what_you_see_how_to_profit_from_pattern_recognition_by_larry.txt> p.112-116
  - Notes: Day-open price not a primitive; session VWAP (reset 00:00 UTC) is the declared anchor proxy.
- **`strategy_gen_pw_three_drives_fade_767af37e`** — Three drives to a fresh extreme, fade
  - Direction: `both`
  - Premise: Three consecutive drives into a fresh extreme mark exhaustion; a reversal candle at the third drive fades it.
  - Citation: Three drives to a fresh extreme, fade <trade_what_you_see_how_to_profit_from_pattern_recognition_by_larry.txt> p.96-102
  - Notes: Drive numbering / 1.272-1.618 extensions dropped; 2-bar fresh extremes + reversal candle is the proxy.
- **`strategy_gen_pw_trend_day_pullback_d3e69234`** — Trend-day shallow pullback continuation
  - Direction: `both`
  - Premise: On an expansion (trend) day, shallow with-trend pullbacks that turn continue to new extremes.
  - Citation: Trend-day shallow pullback continuation <trade_what_you_see_how_to_profit_from_pattern_recognition_by_larry.txt> p.144-157
  - Notes: Absolute ES-point pullback limit replaced by vol_ratio>1.3 expansion proxy.

### `Trading_Price_Action_Trends_Technical_Analysis_of_Price_Charts_Bar.pdf`

- **`strategy_gen_trading_price_action_trends_technical_an_breakou_2ad6ae51`** — Trading Price Action Trends Technical Analysis of Price Char — breakout
  - Direction: `both`
  - Premise: Range/level breakout with volume expansion and failed-breakout avoidance.
  - Citation: Trading Price Action Trends Technical Analysis of Price Charts Bar <Trading_Price_Action_Trends_Technical_Analysis_of_Price_Charts_Bar.pdf> ch.? p.286
  - Notes: auto variant {'n_dc': 25, 'n_fast': 10, 'n_slow': 100, 'rsi_n': 2, 'lo': 10.0, 'hi': 90.0, 'vol_mult': 1.6, 'sl_value': 2.5, 'rr': 5.0}
- **`strategy_gen_trading_price_action_trends_technical_an_fvg_0_61279787`** — Trading Price Action Trends Technical Analysis of Price Char — fvg
  - Direction: `both`
  - Premise: Breakout aligned with an unmitigated fair-value gap / imbalance.
  - Citation: Trading Price Action Trends Technical Analysis of Price Charts Bar <Trading_Price_Action_Trends_Technical_Analysis_of_Price_Charts_Bar.pdf> ch.? p.475
  - Notes: auto variant {'n_dc': 25, 'n_fast': 10, 'n_slow': 100, 'rsi_n': 2, 'lo': 10.0, 'hi': 90.0, 'vol_mult': 1.6, 'sl_value': 2.5, 'rr': 5.0}
- **`strategy_gen_trading_price_action_trends_technical_an_mean_re_b4f33a69`** — Trading Price Action Trends Technical Analysis of Price Char — mean_reversion
  - Direction: `both`
  - Premise: Fade short-term extremes only in the direction of the larger trend.
  - Citation: Trading Price Action Trends Technical Analysis of Price Charts Bar <Trading_Price_Action_Trends_Technical_Analysis_of_Price_Charts_Bar.pdf> ch.? p.18
  - Notes: auto variant {'n_dc': 25, 'n_fast': 10, 'n_slow': 100, 'rsi_n': 2, 'lo': 10.0, 'hi': 90.0, 'vol_mult': 1.6, 'sl_value': 2.5, 'rr': 5.0}
- **`strategy_gen_trading_price_action_trends_technical_an_momentu_f4dbeae2`** — Trading Price Action Trends Technical Analysis of Price Char — momentum
  - Direction: `both`
  - Premise: Follow positive/negative rate-of-change with trend alignment.
  - Citation: Trading Price Action Trends Technical Analysis of Price Charts Bar <Trading_Price_Action_Trends_Technical_Analysis_of_Price_Charts_Bar.pdf> ch.? p.229
  - Notes: auto variant {'n_dc': 25, 'n_fast': 10, 'n_slow': 100, 'rsi_n': 2, 'lo': 10.0, 'hi': 90.0, 'vol_mult': 1.6, 'sl_value': 2.5, 'rr': 5.0}
- **`strategy_gen_trading_price_action_trends_technical_an_trend_0_d7108538`** — Trading Price Action Trends Technical Analysis of Price Char — trend
  - Direction: `both`
  - Premise: Trade with the dominant trend using moving-average structure.
  - Citation: Trading Price Action Trends Technical Analysis of Price Charts Bar <Trading_Price_Action_Trends_Technical_Analysis_of_Price_Charts_Bar.pdf> ch.? p.229
  - Notes: auto variant {'n_dc': 25, 'n_fast': 10, 'n_slow': 100, 'rsi_n': 2, 'lo': 10.0, 'hi': 90.0, 'vol_mult': 1.6, 'sl_value': 2.5, 'rr': 5.0}
- **`strategy_gen_trading_price_action_trends_technical_an_trend_p_06a57b9c`** — Trading Price Action Trends Technical Analysis of Price Char — trend_pullback
  - Direction: `both`
  - Premise: Buy pullbacks to a fast average inside a larger uptrend.
  - Citation: Trading Price Action Trends Technical Analysis of Price Charts Bar <Trading_Price_Action_Trends_Technical_Analysis_of_Price_Charts_Bar.pdf> ch.? p.229
  - Notes: auto variant {'n_dc': 25, 'n_fast': 10, 'n_slow': 100, 'rsi_n': 2, 'lo': 10.0, 'hi': 90.0, 'vol_mult': 1.6, 'sl_value': 2.5, 'rr': 5.0}

### `Al Brooks - Trading Price Action Reversals.pdf`

- **`strategy_gen_al_brooks_trading_price_action_reversa_breakout__ea1482ae`** — Al Brooks - Trading Price Action Reversals — breakout
  - Direction: `both`
  - Premise: Range/level breakout with volume expansion and failed-breakout avoidance.
  - Citation: Al Brooks - Trading Price Action Reversals <Al Brooks - Trading Price Action Reversals.pdf> ch.? p.55
  - Notes: auto variant {'n_dc': 20, 'n_fast': 50, 'n_slow': 200, 'rsi_n': 2, 'lo': 10.0, 'hi': 90.0, 'vol_mult': 1.5, 'sl_value': 2.0, 'rr': 2.0}
- **`strategy_gen_al_brooks_trading_price_action_reversa_fvg_0_ba865750`** — Al Brooks - Trading Price Action Reversals — fvg
  - Direction: `both`
  - Premise: Breakout aligned with an unmitigated fair-value gap / imbalance.
  - Citation: Al Brooks - Trading Price Action Reversals <Al Brooks - Trading Price Action Reversals.pdf> ch.? p.162
  - Notes: auto variant {'n_dc': 20, 'n_fast': 50, 'n_slow': 200, 'rsi_n': 2, 'lo': 10.0, 'hi': 90.0, 'vol_mult': 1.5, 'sl_value': 2.0, 'rr': 2.0}
- **`strategy_gen_al_brooks_trading_price_action_reversa_momentum__ffe94360`** — Al Brooks - Trading Price Action Reversals — momentum
  - Direction: `both`
  - Premise: Follow positive/negative rate-of-change with trend alignment.
  - Citation: Al Brooks - Trading Price Action Reversals <Al Brooks - Trading Price Action Reversals.pdf> ch.? p.140
  - Notes: auto variant {'n_dc': 20, 'n_fast': 50, 'n_slow': 200, 'rsi_n': 2, 'lo': 10.0, 'hi': 90.0, 'vol_mult': 1.5, 'sl_value': 2.0, 'rr': 2.0}
- **`strategy_gen_al_brooks_trading_price_action_reversa_trend_0_bd8ae9ba`** — Al Brooks - Trading Price Action Reversals — trend
  - Direction: `both`
  - Premise: Trade with the dominant trend using moving-average structure.
  - Citation: Al Brooks - Trading Price Action Reversals <Al Brooks - Trading Price Action Reversals.pdf> ch.? p.15
  - Notes: auto variant {'n_dc': 20, 'n_fast': 50, 'n_slow': 200, 'rsi_n': 2, 'lo': 10.0, 'hi': 90.0, 'vol_mult': 1.5, 'sl_value': 2.0, 'rr': 2.0}
- **`strategy_gen_al_brooks_trading_price_action_reversa_trend_pul_0e13bf8e`** — Al Brooks - Trading Price Action Reversals — trend_pullback
  - Direction: `both`
  - Premise: Buy pullbacks to a fast average inside a larger uptrend.
  - Citation: Al Brooks - Trading Price Action Reversals <Al Brooks - Trading Price Action Reversals.pdf> ch.? p.140
  - Notes: auto variant {'n_dc': 20, 'n_fast': 50, 'n_slow': 200, 'rsi_n': 2, 'lo': 10.0, 'hi': 90.0, 'vol_mult': 1.5, 'sl_value': 2.0, 'rr': 2.0}

### `scalping_trading_top_5_strategies_making_money_with_the_ultimate` (new, books_2)

- **`strategy_gen_scal_ema50_100_stoch_983db43a`** — 50/100 EMA trend with stochastic 20/80 reset
  - Direction: `both`
  - Premise: Trade only with the 50/100 EMA alignment; a fast stochastic leaving oversold/overbought resets the pullback entry.
  - Citation: 50/100 EMA trend with stochastic 20/80 reset <scalping_trading_top_5_strategies_making_money_with_the_ultimate.txt> p.11-15
  - Notes: Stochastic (5,3,3) literal; 'price close to EMAs' proximity dropped (not expressible).
- **`strategy_gen_scal_ema8_34_momentum_0cfbf0ee`** — 8/34 EMA momentum re-cross
  - Direction: `both`
  - Premise: Hourly 8/34 EMA alignment with a lower-timeframe re-cross of the 8 EMA times the strongest intraday leg.
  - Citation: 8/34 EMA momentum re-cross <scalping_trading_top_5_strategies_making_money_with_the_ultimate.txt> p.32-35
  - Notes: H1 context + M5 trigger collapsed onto one timeframe.
- **`strategy_gen_scal_bb_fade_retrace_aac62d96`** — Bollinger band touch retrace (range)
  - Direction: `both`
  - Premise: In a range, a bar touching a Bollinger extreme that closes back inside fades toward the mean.
  - Citation: Bollinger band touch retrace (range) <scalping_trading_top_5_strategies_making_money_with_the_ultimate.txt> p.17-22
  - Notes: Range-bound precondition not parameterised; 20/2 assumed; half-bandwidth stop.
- **`strategy_gen_scal_macd_stoch_pullback_b2b92098`** — MACD histogram dip + stochastic reset
  - Direction: `both`
  - Premise: In a trend the MACD histogram dips toward zero for ~one bar and turns while stochastic resets to the opposite extreme.
  - Citation: MACD histogram dip + stochastic reset <scalping_trading_top_5_strategies_making_money_with_the_ultimate.txt> p.26-30
  - Notes: MACD 12/26/9 and stochastic 14/3,3 assumed (book charts).

### `trading_the_measured_move_a_path_to_trading_success_in_a_world_of` (new, books_2)

- **`strategy_gen_mmea_618_failure_c3b01a85`** — 61.8% measured-move failure reversal
  - Direction: `both`
  - Premise: A 61.8% retracement breach of the prevailing swing fails the series and marks the start of the opposite trend.
  - Citation: 61.8% measured-move failure reversal <trading_the_measured_move_a_path_to_trading_success_in_a_world_of.txt> p.34-102
  - Notes: Swing anchors judgmental; 40-bar donchian window proxy.
- **`strategy_gen_mmea_50pct_first_test_long_74dfb048`** — Measured-move 50% first-test
  - Direction: `long`
  - Premise: Programs rest at the 50% retracement of the last rally; the first test of the 50% level in an uptrend is bought.
  - Citation: Measured-move 50% first-test <trading_the_measured_move_a_path_to_trading_success_in_a_world_of.txt> p.34-115
  - Notes: Fib anchor tracing not expressible; trailing-range 50% proxy; stop -12 ticks (~$1.20/oz, book /GC).
- **`strategy_gen_mmea_second_test_ca4baf69`** — Measured-move second-test fade
  - Direction: `both`
  - Premise: Fade the first test, go with the second: a return to the prior test extreme front-run with a tight stop.
  - Citation: Measured-move second-test fade <trading_the_measured_move_a_path_to_trading_success_in_a_world_of.txt> p.115-121
  - Notes: First-test memory needs state; 1-bar test extreme + tight stop proxy (book front-runs 4 ticks ~$0.40/oz).
- **`strategy_gen_mmea_trend_break_next_b9da3ca5`** — Measured-move trend break, enter next MM
  - Direction: `both`
  - Premise: A break of the opposing measured move confirms the trend change; buy the first pullback of the new trend.
  - Citation: Measured-move trend break, enter next MM <trading_the_measured_move_a_path_to_trading_success_in_a_world_of.txt> p.98-121
  - Notes: 61.8%-failure MM break proxied by N-bar range break (n=20).

### `master_mind_of_day_trading_how_to_make_money_in_intraday_trading` (new, books_2)

- **`strategy_gen_mm_ib_breakout_2a8f80c3`** — Initial-balance breakout
  - Direction: `both`
  - Premise: A decisive break of the first-range high/low on a small/medium range day extends toward the range-multiple target.
  - Citation: Initial-balance breakout <master_mind_of_day_trading_how_to_make_money_in_intraday_trading.txt> p.88-106
  - Notes: IB = first 4 bars (donchian(4)); true session-anchored IB not a primitive. IB-size filter engine-level.
- **`strategy_gen_mm_swing_breakout_fe4b78ff`** — Swing-structure breakout (session)
  - Direction: `both`
  - Premise: With a small/medium IB in place, a close through the last swing extreme continues the session trend.
  - Citation: Swing-structure breakout (session) <master_mind_of_day_trading_how_to_make_money_in_intraday_trading.txt> p.100-103
  - Notes: Fractal swing pivots not a primitive; donchian(4) close-break proxy (distinct from mm_ib_breakout's high/low trigger).
- **`strategy_gen_mm_vwap_pullback_84bfe93b`** — VWAP pullback with reversal candle
  - Direction: `both`
  - Premise: VWAP is the day's point of control; a reversal candle at VWAP resumes the day's direction.
  - Citation: VWAP pullback with reversal candle <master_mind_of_day_trading_how_to_make_money_in_intraday_trading.txt> p.97-100
  - Notes: 15-min in book; session VWAP reset 00:00 UTC.

### `the_complete_strategy_guide_to_day_trading_for_a_living_in_2019` (new, books_2)

- **`strategy_gen_csg_golden_cross_50_200_86d499b9`** — 50/200 MA golden cross
  - Direction: `both`
  - Premise: Automated-system example: enter long when the 50-period MA crosses above the 200-period MA.
  - Citation: 50/200 MA golden cross <the_complete_strategy_guide_to_day_trading_for_a_living_in_2019.txt> p.99
  - Notes: Book illustrates on 5-minute charts; periods applied on the trading timeframe (H1 50/200 = fast).
- **`strategy_gen_csg_pivot_breakout_volume_20a6888e`** — Pivot breakout with +50% volume and 5% anti-chase cap
  - Direction: `long`
  - Premise: Buy the pivot-point breakout confirmed by a >=50% volume surge, never chasing more than 5% beyond the pivot.
  - Citation: Pivot breakout with +50% volume and 5% anti-chase cap <the_complete_strategy_guide_to_day_trading_for_a_living_in_2019.txt> p.73
  - Notes: 'Pivot point' is a chart-pattern base, proxied by donchian(20); long-side stock playbook (one-sided, excluded by the direction gate).
- **`strategy_gen_csg_weekly_ma_alignment_cd8db8b0`** — Weekly MA alignment trend filter
  - Direction: `both`
  - Premise: Trade only with the larger trend: price above its rising 10-week MA (or below a falling one).
  - Citation: Weekly MA alignment trend filter <the_complete_strategy_guide_to_day_trading_for_a_living_in_2019.txt> p.54-55
  - Notes: 10 weeks ~1610 H1 bars (70 days). Book applies it as a stock-market filter; reinterpreted as a self-trend filter.

### `the_5_secrets_to_highly_profitable_swing_trading_by_ivaylo_ivanov` (new, books_2)

- **`strategy_gen_ivan_bearish_short_screen_c934dc51`** — Bearish momentum short screen
  - Direction: `short`
  - Premise: Below a declining MA stack, a sharp down day to a new 5-day low (not three straight down) continues lower.
  - Citation: Bearish momentum short screen <the_5_secrets_to_highly_profitable_swing_trading_by_ivaylo_ivanov.txt> p.24-25
  - Notes: Cross-instrument market-context plus dropped; one-sided (gate excludes).
- **`strategy_gen_ivan_perfect_breakout_long_7d65f447`** — Perfect breakout: 2% thrust to a 10-day high
  - Direction: `long`
  - Premise: After a tight consolidation in an uptrend, a >2% day to a new 10-day high on rising volume starts a momentum leg.
  - Citation: Perfect breakout: 2% thrust to a 10-day high <the_5_secrets_to_highly_profitable_swing_trading_by_ivaylo_ivanov.txt> p.7-31
  - Notes: Equity screening dropped; 'previous uptrend/consolidation' qualitative; one-sided (direction gate excludes).

### `report_parabolic_sar_trading_strategy` (new, books_2)

- **`strategy_gen_psar_ma_cross_reversal_4e21a7c3`** — Parabolic SAR flip + 20/40 EMA cross reversal
  - Direction: `both`
  - Premise: A Parabolic SAR dot flips to the other side of price while the 20 and 40 period MAs cross in the same direction; enter next candle.
  - Citation: Parabolic SAR flip + 20/40 EMA cross reversal <report_parabolic_sar_trading_strategy.txt> p.5-10
  - Notes: Book: stop 30-50 pips (~$3-5/oz); exit on opposite MA cross. State-based (both conditions hold) rather than cross-detected.

