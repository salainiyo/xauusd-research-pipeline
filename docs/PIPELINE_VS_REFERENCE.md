# Pipeline vs Reference Prop-Firm Study

Date: 2026-12-06  
Status: **DEVELOPMENT-only exploratory comparison. Not a HOLDOUT result, not
gate-clearing, not production evidence.**

## What was compared

- Reference script: `three_account_book_v8.py --no-mc`, four $10K 2-step
  programs, four hand-chosen sleeves (~2% aggregate risk, 0.5% per sleeve).
- Pipeline: `scripts/rank_prop_firms.py` over the frozen winner manifest
  `results/runs/20261205T034853Z_test_final/config.json`, auto-selecting the
  best exit profile per strategy from the DEVELOPMENT fold leaderboard.
- Pipeline run: `results/runs/20261206T180046Z_prop_firms_rank`
  (`max_risk = 0.02`, 400 bootstrap paths, seed 123, 180-day window).

Data: `datasets/xauusd_h1_2016-2026.csv` (64,577 H1 bars). The reference script
needs a `Date` header, so it was run on the normalised copy
`/tmp/opencode/XAU_H1.csv`:

```
python3 three_account_book_v8.py --m15 datasets/XAU_M15.csv \
  --h1 /tmp/opencode/XAU_H1.csv --no-mc
```

## Matched 2-step comparison (2% risk cap)

| Program | Reference monthly | Ref funded | Pipeline monthly | Pipe funded | Pipe payout |
|---|---:|---:|---:|---:|---:|
| AquaFunded 2-Step | +$60 | 26% | **+$50.54** | **29.0%** | 19.5% |
| CTI 2-Step | +$50 | 38% | **+$22.47** | **22.3%** | 10.5% |
| FTMO 2-Step Swing | +$43 | 45% | **+$37.21** | **22.0%** | 13.3% |
| FundedNext Lite 2-Step | +$88 | 34% | **+$51.92** | **33.3%** | 23.3% |

All four pipeline picks use the same top strategy
(`strategy_gen_pv_3bar_orb_reversal_7a1c1f89`) at 2% risk.

Reading:

- Aqua and FundedNext reach funded at essentially the reference rates; monthly
  income is lower because the pipeline models fees, splits and payouts more
  conservatively.
- CTI and FTMO reach funded materially less often than the reference. The
  reference groups are hand-picked four-sleeve portfolios; the pipeline is one
  strategy per account. This is the main gap to close.
- At the frozen winner's 1% risk the 2-step programs are effectively non-viable
  (e.g. Aqua +$2.59/mo, FN +$3.75/mo, others $0), which is why the risk/allocation
  question below matters.

## Selected portfolio (one account per firm, instant/direct excluded)

| Firm | Program | Risk | $/month | Funded | Payout |
|---|---|---:|---:|---:|---:|
| E8 Markets | e8_pro | 2% | $74.50 | 60.5% | 52.7% |
| FundedNext | stellar_lite | 2% | $51.92 | 33.3% | 23.3% |
| AquaFunded | 2step_standard | 2% | $50.54 | 29.0% | 19.5% |
| Funded Trading Plus | 1step_express | 2% | $37.66 | 52.7% | 40.3% |
| FTMO | 1step | 2% | $37.62 | 45.8% | 24.5% |
| City Traders Imperium | 2step | 2% | $22.47 | 22.3% | 10.5% |

Instant/direct programs (`target <= 0`) are excluded from the portfolio:
they are funded from day zero, so a 100% funded rate is definitional, not an
evaluation result, and their fee-recycle economics dominate any monthly ranking.

## Risk / allocation tuning

- Without a cap, the sweep chose 3% for 16 of 22 programs (Aqua 2-Step reached
  49.7% funded). That result was rejected: 3% exceeds AquaFunded's declared 2%
  per-idea cap and materially raises ruin risk. The final run caps risk at 2%.
- With the cap, every one of the four reference 2-step programs selected 2%.
- Equal-weight sleeve diversification did **not** help the 2-step programs:
  top-2 sleeves at 2% cut Aqua 2-Step from 29.0% to 15.8% funded and CTI 2-Step
  from 22.3% to 8.5%, because averaging weaker siblings lowers expected return
  and volatility without lowering the fixed 8% target. Diversification is only
  attractive if the added sleeves have comparable standalone edge.

## Rulebook fidelity added in this pass

`src/prop_ranking.py` now has `rich_mc`, which honours:

- trailing max-DD (`trail_fixed_amount*`, `trail_balance_pct`, capped-at-initial);
- `initial_balance` vs reset-reference daily basis;
- per-phase min trading days and min profitable days ($50 threshold);
- consistency gates at phase pass and payout;
- one-step programs get a synthetic funded phase inheriting the evaluation
  phase's drawdown rules.

`src/prop_accounts.py` basis mappings were corrected for FTMO 2-step
(`balance_0000_CEST` is the day-start/reset reference, not initial) and E8
(`initial_balance` vs `day_start_balance`).

Static 2-step validation against the older `detailed_mc` at 2% risk:

| Program | rich_mc funded | detailed_mc funded |
|---|---:|---:|
| Aqua 2-Step | 29.0% | 29.7% |
| CTI 2-Step | 22.3% | 22.4% |
| FTMO 2-Step Swing | 22.0% | 22.0% |
| FundedNext Lite | 33.3% | 34.0% |

Remaining differences are from correct calendar-from-window pass-day accounting
after a breach restart.

## Caveats

- DEVELOPMENT only (2016-01-03 → 2025-01-01); no HOLDOUT touch, no ranking on
  HOLDOUT, no production claim.
- The daily MC has no intraday path, does not enforce margin/leverage, and uses
  declared cost assumptions (`commission = 0`, UNVERIFIED). Instant programs'
  starting-balance and payout-consistency details are approximate.
- Firm rulebook fields remain UNVERIFIED; `config.json` records
  `rulebook_fields_verified: false`.
- The reference script is a full-history, hand-selected four-sleeve study, not a
  frozen out-of-sample evaluation; the comparison is directional.

## Reproduce

```
python3 scripts/rank_prop_firms.py \
  results/runs/20261205T034853Z_test_final/config.json \
  datasets/xauusd_h1_2016-2026.csv results/runs \
  --mode auto --top 8 --paths 400 --no-ladder \
  --risk-levels 0.01,0.0125,0.015,0.0175,0.02 --max-risk 0.02 \
  --portfolios 2,4,8
```

Outputs: `ranking_all.csv`, `best_per_program.csv`, `portfolio.csv`,
`portfolio_all.csv`, `portfolio_best.csv`, `report.md`, `config.json`.
