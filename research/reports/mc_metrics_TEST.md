# TEST firm outcomes — frozen winner

- Run: `20261204T130247Z_test_final`; frozen winner: `strategy_gen_r_schabacker_technical_analysis_and_stoc_trend_0_00aa1e99` (partialbe_1.5, RR 3).
- TEST slice 2016-01-01 → 2025-12-31, N=1000 bootstrap paths, 180-day cap.
- Blown = at least one daily-DD or static max-DD breach. 'Blown after funded, no payout' = a funded phase breached before its first payout.

| Firm | P1 pass | Funded | Payout | Blown | Blown after funded, no payout | Days→P1 (passers) | Days→funded (funded) | Days→funded (all, capped) | Avg payouts | Avg $/month | Avg $/month (funded) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| GoatFunded | 73.9% | 39.1% | 29.4% | 73.5% | 4.0% | 55.2 | 108.5 | 152.1 | 0.76 | 12.5 | 42.0 |
| FundingPips | 73.3% | 43.8% | 32.7% | 71.6% | 4.2% | 55.9 | 106.8 | 148.0 | 0.88 | 10.1 | 40.2 |
| AquaFunded | 79.3% | 45.8% | 33.0% | 83.8% | 7.3% | 52.1 | 108.2 | 147.1 | 0.81 | 6.6 | 35.4 |
