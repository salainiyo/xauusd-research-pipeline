# Best LEARNING combinations — readable outcomes

- Source: latest campaign, 89 robust candidates screened; deduped, H1+M15 gates, both LEARNING halves positive, 2x-cost PnL > 0.
- **LEARNING only (2026).** Not a holdout. TEST was NOT used to rank these.
- Each row averages the three firm rulebooks over 1,000 bootstrap paths (180-day cap).
- P1/Funded/Payout/Blown are per-attempt rates. Days→funded is among funded accounts. $/mo = net trader profit / 6 months.

| # | Combination | Exit | Calmar | P1 pass | Funded | Payout | Blown | Funded→blow, no pay | Days→funded | $/mo (all) | $/mo (funded) | M15 ret% | 2x-cost PnL |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | tools_and_tactics_for_daytrading_fvg_0 | partialbe_1/RR6 | 4.75 | 94.9% | 82.5% | 76.7% | 9.3% | 1.00% | 92 | $68 | $84 | 4.3 | $1045 |
| 2 | r_schabacker_technical_analysis_and_st | partialbe_1.5/RR3 | 5.36 | 95.8% | 83.2% | 75.8% | 13.7% | 0.83% | 93 | $71 | $87 | 8.6 | $1233 |
| 3 | r_schabacker_technical_analysis_and_st | partialbe_1.5/RR2.5 | 4.62 | 95.7% | 81.8% | 74.7% | 24.9% | 1.30% | 93 | $71 | $88 | 7.1 | $951 |
| 4 | john_burford_tramline_trading_a_practi | fixed_75/RR5 | 5.90 | 96.4% | 82.1% | 74.2% | 5.5% | 0.47% | 101 | $56 | $69 | 9.7 | $647 |
| 5 | tools_and_tactics_for_daytrading_range | atr_3/RR6 | 5.52 | 92.4% | 78.6% | 73.2% | 2.2% | 0.03% | 97 | $58 | $75 | 41.9 | $1490 |
| 6 | r_schabacker_technical_analysis_and_st | partialbe_1/RR3 | 4.56 | 92.5% | 78.1% | 70.9% | 15.3% | 0.53% | 98 | $59 | $77 | 8.9 | $1130 |
| 7 | 5_6172245617876665752_inside_bar_break | fixed_75/RR2.5 | 4.73 | 92.4% | 77.1% | 69.3% | 10.8% | 0.90% | 106 | $43 | $58 | 15.6 | $1476 |
| 8 | r_schabacker_technical_analysis_and_st | partialbe_1.5/RR4 | 4.09 | 95.6% | 77.4% | 69.0% | 19.7% | 1.33% | 97 | $54 | $71 | 18.8 | $1034 |
| 9 | 5_6334429699007053934_breakout_0_e900f | fixed_100/RR2 | 5.41 | 92.9% | 75.3% | 66.5% | 0.9% | 0.03% | 111 | $38 | $52 | 18.3 | $1299 |
| 10 | john_burford_tramline_trading_a_practi | fixed_75/RR1.5 | 6.29 | 92.6% | 72.8% | 64.8% | 1.3% | 0.10% | 109 | $38 | $55 | 7.4 | $972 |

## Honest comparison — the only valid TEST so far

The §11-selected combination (row 2: Schabacker trend, partial-BE1.5/RR3) on 2016–2025:

| Firm | P1 pass | Funded | Payout | Blown | Funded→blow, no pay | Days→funded | $/mo (funded) |
|---|---|---|---|---|---|---|---|
| Goat | 73.9% | 39.1% | 29.4% | 73.5% | 4.0% | 108 | $42 |
| FundingPips | 73.3% | 43.8% | 32.7% | 71.6% | 4.2% | 107 | $40 |
| Aqua | 79.3% | 45.8% | 33.0% | 83.8% | 7.3% | 108 | $35 |

LEARNING clearly overstates outcomes; none of the combinations above is proven out-of-sample.

## TEST result for the #5 pick (frozen single shot)

`Tools&tactics range-fade, ATR3 / RR6` — run `20261204T131702Z_test_final`, 2016–2025:

- Return **−73.9%**, max drawdown **103%**, 363 trades, win rate 11.8%.
- Per firm: P1 pass 36–42%, funded **12–16%**, payout **9–11%**, blown **52–66%**,
  funded-then-blow-no-payout 1.1–1.7%, days→funded 108–112.
- Funded-only income +$24–29/mo, but averaged over all attempts it is −$0.6 to −$7.3/mo.

This combination does not work out-of-sample. The robustness-first screen, like the
§11 screen, was overfit to the 2026 LEARNING slice.
