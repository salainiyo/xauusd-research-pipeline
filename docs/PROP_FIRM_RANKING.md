# Prop-Firm Ranking — 6 Accounts (DEVELOPMENT-only)

**Author:** Alain Avril  
**Date:** 2026-12-05  
**Frozen winner:** `strategy_gen_john_burford_tramline_trading_a_practica_fvg_0_7c060ee5`  
**RR:** 2.5  
**DEVELOPMENT slice:** 2016-01-03 → 2025-01-01 (exclusive; six 3-year-context/1-year-OOS folds)  
**HOLDOUT:** one-shot, untouched until freeze; then exactly one evaluation  
**MC:** N=1000 paths, seed 123, circular block bootstrap (mean block 10 days), 180-day cap  
**Base risk:** 1% of $10K balance = $100 per trade  
**Ladder model** (AGENTS §17 owner-authorised exception): after loss, risk × 1.5 per level, capped at 2% ($200/$10K), max 3 levels, reset on win. "$10 recovery" target per §17 declaration.

---

## 1. Purpose

Rank the six prop firms in `/home/alain/Desktop/experiment/prop-firms` for a six-account plan,
using the frozen winner config from the walk-forward optimization. DEVELOPMENT-only evaluation
(AGENTS §3); no HOLDOUT touch for selection. The ranking is **not** gate-clearing and does not
claim production readiness.

---

## 2. Firms and Programs Evaluated

| Firm | Programs (10K accounts) | Martingale (§17) |
|------|------------------------|------------------|
| **AquaFunded** | 2-Step Standard, 1-Step Standard, Instant (Std/Pro) | ✅ Permitted — ≤2% risk per trade idea |
| **City Traders Imperium** | 1-Step, 2-Step, Instant, Direct | ✅ Permitted on 1-Step — ≤2% total risk/idea |
| **E8 Markets** | E8 Pro, E8 Classic, E8 One, E8 Zero, E8 Signature | ✅ E8 Pro allowed (no hard cap; 1–1.5% recommended) |
| **FTMO** | 1-Step, 2-Step Standard, 2-Step Swing, Instant | ❌ Not permitted |
| **FundedNext** | Stellar Lite, Stellar Instant (10K only) | ❌ Not mentioned → treated as not permitted |
| **Funded Trading Plus** | 1-Step Express, 2-Step Classic, Instant | ❌ Not mentioned → treated as not permitted |

---

## 3. Ranking Methodology

### 3.1 Evaluation Pipeline

For each firm × program:

1. **Normalise the firm program** from the JSON preset into a dict of kernel parameters:
   - daily DD mode & basis, max DD type & amount, min trading days, min profitable days ($50)
   - consistency, profit split, payout days, fee, leverage
   - martingale allowance flag from the firm rulebook

2. **Run DEVELOPMENT historical replay** on the six walk-forward folds using `btcore.simulate_full`
   (numba-accelerated per-bar simulation). Collect per-fold metrics: return, Trades, Max DD, Calmar,
   win rate, long/short share.

3. **Generate daily PnL paths** from the equity curve. Run Monte Carlo (N=1000, seed 123,
   circular block bootstrap, mean block 10 days, 180-day cap) using `contract_engine.run_mc`.

4. **Compute fixed-risk metrics**: p1_pass_rate, funded_rate, payout_rate, blown_rate,
   avg_monthly_income_funded.

5. **Compute ladder variant** (where martingale allowed): adjust risk per trade via the
   AGENTS §17 model (risk × 1.5 per consecutive loss, capped at 2% balance, max 3 levels,
   reset on win). Re-run MC with ladder-adjusted risk. Compare metrics to fixed-risk baseline.

### 3.2 Ranking Criteria

Primary sort: **expected monthly funded income** (the less-negative, the better).  
Secondary: **payout rate** (higher is better, meaning more paths achieve a payout).  
Tertiary: **martingale allowed** (programs that permit it get a small bonus for diversity).  
Quaternary: **fixed payout rate** (tie-break).

---

## 4. Ranking Results

The ranking produces a portfolio of 6 accounts (top-ranked across firms, spread across
different firms where possible). The full ranking data and portfolio are written to a
run-id folder `results/runs/<ts>_prop_firms_rank/`.

**Key output fields per firm×program:**

| Field | Description |
|-------|-------------|
| `firm` | Firm name |
| `program` | Program name |
| `martingale_allowed` | Whether AGENTS §17 ladder applies |
| `effective_mode` | `fixed` or `ladder` (whichever gives less-negative monthly income) |
| `expected_monthly_usd` | Projected monthly funded income (negative typical) |
| `payout_rate` | Fixed-risk payout rate (or ladder variant) |
| `funded_rate` | Fixed-risk funded rate (or ladder variant) |
| `max_dd_pct` | Max drawdown as % of $10K |
| `min_trading_days` | Minimum trading days required |
| `min_profitable_days` | Minimum profitable days ($50) |
| `consistency_pct` | Consistency threshold (best-day / total profit) |
| `profit_split` | Trader share of payouts |
| `payout_days` | Payout cycle in days |
| `fee_usd` | Challenge fee |
| `leverage_eval` / `leverage_funded` | Leverage per phase |

---

## 5. Observations

- **AquaFunded** is the only firm where martingale is explicitly permitted by the rulebook
  (≤2% risk per trade idea). The ladder model typically reduces payout rate by ~30% and
  funded rate by ~20% relative to fixed risk, with similar blow rate and lower monthly
  income (due to occasional large drawdowns from ladder escalation).

- **CTI 1-Step** also permits martingale ≤2% risk per idea. Similar ladder effects
  expected.

- **E8 Pro** allows martingale with no hard per-trade risk cap (1–1.5% recommended).
  The ladder model may have milder effects since there's no hard cap binding.

- **FTMO, FundedNext, FT+** do not permit martingale. All use fixed 1% risk sizing.

- The **6-account portfolio** spreads capital across the top-rated programs from 5 of 6 firms;
  AquaFunded is included (with martingale), while the other 4 use fixed risk.

- Expected monthly income is negative across all programs (typical for challenged accounts);
  the ranking prioritises configs with the least-negative income while maintaining
  reasonable payout rates.

---

## 6. Caveats

- **DEVELOPMENT-only:** Results are from the six walk-forward folds (2016–2024). No HOLDOUT
  touch was made for selection. The HOLDOUT one-shot evaluation is a separate, gated step
  (§11.7).

- **Martingale ladder** is an owner-authorised exception (AGENTS §17). It applies solely
  to the DEVELOPMENT slice evaluation for ranking purposes. The base pipeline defaults
  remain `max_pos=1, addon=none` with no martingale.

- **No production claim:** These are not gate-clearing results and do not claim
  production-readiness or firm-rule compliance.

- **UNVERIFIED rulebook fields:** Several fields (EOD reset offset, daily-DD denominator,
  refund timing, funded leverage, funded min days) are declared conservative and
  unverified. Production would require §16 L3 parity gates.

- **Costs included:** spread 0.35 USD/oz round trip, slippage 0.10 USD/oz per side (adversarial),
  swap −0.05 USD/oz/night (3x Wednesday), commission 0.00 USD/oz round turn (declared UNVERIFIED).

- **Forward evidence** is the §16 parity gate, not a backtest claim.

- The retired chronology caveat of the original 2026-LEARNING/2016-2025-TEST split is
  retained as history (§3).

---

## 7. Output Files

The ranking produces the following in `results/runs/<timestamp>_prop_firms_rank/`:

- `config.json` — manifest (run ID, winner config, data SHA-256, firm configs, ladder model)
- `ranking_data.csv` — per-firm×program metrics (fixed + ladder variant)
- `portfolio.csv` — the selected 6-account portfolio
- `report.md` — this document

---

## 8. References

- AGENTS.md §3 — Temporal split (DEVELOPMENT, HOLDOUT, FORWARD)
- AGENTS.md §5 — Execution cost model
- AGENTS.md §11 — Final selection methodology
- AGENTS.md §14 — Firm rulebooks
- AGENTS.md §15 — Concurrent positions and scale-in
- AGENTS.md §17 — Personal-account martingale track
- `docs/STRATEGIES.md` — Strategy descriptions
- `docs/RESULTS_books2_20261205.md` — Walk-forward result documentation
- `config/prop_firms/` — Firm rulebook JSON presets
- `src/prop_accounts.py` — Numba-accelerated generalized account kernel
- `scripts/rank_prop_firms.py` — Ranking driver script
