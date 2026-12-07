# Results — books_2 expansion (run `20261205T034853Z_test_final`)

Status: **research result only**. It is not gate-clearing, not production-ready,
and §16 parity gates L1–L4 have not run. It supersedes the invalidated run
`20261204T153712Z_test_final` (see Disclosed HOLDOUT touches below).

## 1. What changed

- Added `books_2/` (152 files, 2.0 GB). SHA-256 dedupe against `books/` found
  **116 exact duplicates**, 8 intra-set duplicates and **35 genuinely new unique
  files** (all PDFs). Two are informative-only (options/day-trading context) and
  were not mined for entry rules; 3 are unusable (one encrypted, two image-only
  scans with no text). **30 usable new books** were ingested.
- Store grew from **6,758 → 13,054 chunks** (+6,296).
- Page-marked extractions (with `=== p.N ===` markers) for 32 books in
  `research/evidence/newbooks/`; `_manifest.json` records pages/chars.
- Extended the causal DSL (`src/strategy_dsl.py`) with six indicators:
  `psar`, `stoch_k`/`stoch_d`, `willr`, `adx`, session-anchored `vwap`,
  `supertrend`. All are rolling/expanding and pass the truncation audit.
- Authored **101 new book-derived StrategyBriefs from 15 books**
  (`research/briefs/`, manifest `research/evidence/books2_briefs_manifest.json`).
- Fixed three real defects found while validating the new briefs:
  1. `_val()` returned the raw source series for any node carrying `"src"`,
     collapsing indicator arithmetic such as `sma(volume)` to `volume-volume=0`.
  2. `describe()` had the same `"src"`-before-`"op"` ordering bug, corrupting
     `rule_text()` dedup keys.
  3. Several zone/extreme briefs compared a **lagged** low/high to a
     non-lagged Donchian band, which is unsatisfiable; corrected to the current
     bar (causal, fills next open).
- Parallelised the H1 fold sweep with a fork process pool (4 workers);
  verified **bit-identical** rows against the sequential path before use.

## 2. Candidate universe

- **158 unique rule trees** compiled from 189 briefs (23 source books; **15 from
  books_2**). Every strategy passes the truncation audit; all 158 fire on the
  2016–2024 H1 development window.
- Docs for every strategy: [`docs/STRATEGIES.md`](STRATEGIES.md).

## 3. Selection (DEVELOPMENT only)

- **25,596 configurations** (5 exit modes × SL grid × RR grid) from 158 rules.
- H1 gates: positive in ≥4/6 folds, worst-fold DD ≤8%, ≥60 trades, each
  direction ≥20% → **322 eligible** (227 of these from books_2, 45 distinct
  new-book rules).
- M15 gate: positive in ≥4/6 folds, ≥60 M15 trades → **8 finalists**.
- Firm MC floor (payout>0, funded>0, blown-after-funded-no-pay ≤5%) → **3**.
- Rank: payout_rate desc → avg_monthly_income_funded desc.

Winner: `strategy_gen_john_burford_tramline_trading_a_practica_fvg_0_7c060ee5`
(Burford **Tramline Trading**, FVG filter variant), **fixed $50 stop, RR 2.5**,
direction both. Development median fold Calmar 1.57, 5/6 positive H1 folds,
M15 4/6, worst-fold DD 6.9%, 71 H1 trades, 57.7%/42.3% long/short.

## 4. HOLDOUT (exactly one evaluation of the locked winner)

Window 2025-01-01 → 2026-10-31 (exclusive); 10,840 H1 / 43,346 M15 bars.

| dataset | return | max DD | Calmar | trades | win rate | long/short | total R |
|---|---|---|---|---|---|---|---|
| H1 | **+38.7%** | 10.3% | 2.05 | 139 | 36.7% | 56.1%/43.9% | 39.2 |
| M15 | **+18.0%** | 18.6% | 0.53 | 236 | 30.9% | 53.4%/46.6% | 18.6 |

Firm MC on the holdout (N=1000, 180-day window, block 10d, seed 123):

| firm | P1 pass | funded | payout | blown | blown-no-pay | payouts | d→P1 | d→funded | $/mo funded |
|---|---|---|---|---|---|---|---|---|---|
| GoatFunded | 82.4% | 49.7% | 40.9% | 7.8% | 0.3% | 1.29 | 95 | 147 | +46 |
| FundingPips | 82.4% | 54.1% | 45.9% | 8.8% | 0.2% | 1.50 | 95 | 142 | +49 |
| AquaFunded | 84.0% | 55.1% | 46.2% | 20.4% | 0.8% | 1.45 | 93 | 141 | +51 |

**Verdict:** HOLDOUT H1 max DD is **10.3% vs the 8.0% guard (1.3× over)** — not
gate-clearing. Worst firm blow rate 20.4%. No production claim.

## 5. Contribution of the new books (honest)

- New books supplied **227 / 322** H1-eligible configs and **45 distinct**
  eligible rule trees — a large share of the search.
- **No new-book strategy reached the M15-gated finalists.** Best new-book
  configs by H1 median Calmar:
  - `pv_3bar_orb_reversal` (Pivots/Patterns) 1.61 — M15: 3/6 positive, 374 trades.
  - `zl_pinbar_range_reversal` (51 Trading Strategies) 1.40 — M15: 0/6, 361 trades.
  - `pw_gartley_trend_retest` (Trade What You See) 1.38 — M15: 2/6, 72 trades.
  They had enough M15 trades but did not replicate positivity across folds, so
  the pre-declared gate correctly excluded them. This is reported, not hidden.

## 6. Disclosed HOLDOUT touches

1. `20261204T140909Z_test_final` — invalid (folds used a 1-year signal window).
2. `20261204T143504Z_test_final` — aborted before scoring.
3. `20261204T153712Z_test_final` — invalidated (`INVALIDATED.json`): the
   books_2 candidate universe, six new indicators and the DSL `src`-node fixes
   are post-HOLDOUT changes under AGENTS.md §3, so that result is discarded.
4. **`20261205T034853Z_test_final` — the authoritative single locked-winner
   HOLDOUT reported above.** Because touches 1–3 were observed, this is not a
   pristine first look; treat the holdout as **weakened evidence**, not clean
   out-of-sample confirmation.

## 7. Caveats and sign-off

- Costs are declared assumptions (spread 0.35, slippage 0.10/side, swap
  −0.05/night, commission 0.0 UNVERIFIED); not measured.
- Firm rulebook UNVERIFIED fields use conservative defaults.
- Development firm-MC payout is near-non-discriminative (~0.1–0.2%); the
  effective ranking is H1 median fold Calmar (as recorded in AGENTS.md §13).
- §16 parity gates L1–L4 have not run; **no production account may be started**.
- AGENTS.md §12 sign-off checklist is **not** satisfied.

## 8. Reproduce

```bash
python3 scripts/ingest_new_books.py --max-minutes 60   # idempotent by SHA-256
python3 scripts/build_new_briefs.py                    # write 101 new briefs
python3 scripts/compile_briefs.py                      # compile + prune registry
python3 scripts/document_strategies.py                 # docs/STRATEGIES.md
python3 src/run_walkforward.py --workers 4             # folds -> MC -> freeze -> holdout
python3 scripts/report_walkforward.py results/runs/20261205T034853Z_test_final
```

Outputs of this run live only in `results/runs/20261205T034853Z_test_final/`
(`config.json`, `freeze_manifest.json`, `folds.csv`, `folds_leaderboard.csv`,
`shortlist_mc*.csv`, `report.md`, `top10_report.md`, `test_report.json`).
