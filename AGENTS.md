# AGENTS.md — Backtesting Operating Contract

This file governs every backtest, code change and published number in this
repository. It is the single authoritative contract: the former `Qwen.md`
revision 2 has been merged into it and is archived as a historical proposal.
Rules are mandatory unless explicitly marked **DEFERRED** (a requirement fully
specified here but not yet implemented in code — no result that depends on a
DEFERRED item may be published). A result that violates any rule is not a result
and must not be reported.

## 1. Universal rule — no lookahead, in any way

- A decision made at bar `i` may use **only** information available at or before
  bar `i`. No future price, future indicator value, future date, or future
  outcome may influence a signal, a fill, a size, a stop, or a selection.
- This overrides speed, convenience, prior practice, and any "small" exception.
  If causality cannot be proven by a test, the result is unpublished.
- The rule applies to the whole pipeline: strategy code, kernels, challenge
  evaluation, selection, Monte Carlo, and reporting — not just fills.

## 2. Data contract

- The research price sources are `data/XAU_H1.csv` (64,074 bars) and
  `data/XAU_M15.csv` (256,004 bars): columns `Date, Open, High, Low, Close,
  Volume` (bid OHLC plus volume in millions), 2016-01-03 → 2026-10-30, UTC.
  They are built with `scripts/build_datasets.py` from Dukascopy:
  `npx dukascopy-node -i xauusd -from 2016-01-01 -to 2026-11-01 -t {h1,m15} -f csv -v`.
  `XAU_TIMEFRAME=h1|m15` selects the active research dataset; `XAU_DATA`
  overrides the path in standalone scripts. The former `XAU_1h_merged.csv`
  has been deleted.
- The data has **no bid/ask, swap, tick, or order-book fields**. Every execution
  cost is therefore a declared modelling assumption (section 5), never something
  claimed to be measured.
- `btcore.load_data()` sorts, de-duplicates and normalises dates to UTC.
  Indicators must use rolling / expanding look-back only. Full-history
  statistics used as a per-bar constant are lookahead and forbidden.
- All bars before `FORWARD_START` (2026-10-31) belong to either DEVELOPMENT
  or HOLDOUT (§3). Parity data (§16) must be downloaded **after** the freeze,
  strictly later than 2026-10-30, into a sealed file that is never read by
  sweeps, selection or reporting before the freeze.

## 3. Temporal split — strict (revised 2026-12-04)

**The original 2026-LEARNING / 2016–2025-TEST split is retired.** It put
learning *after* test, so every "out-of-sample" number was measured on data
older than the data used to choose the configuration. Two consecutive
one-shot TESTs failed (Schabacker `+5.9%` return / 77% max DD; range-fade
`−73.9%` / 103%), which is the expected consequence of selecting on a 303-day
window and validating on 10 years. The split below replaces it.

| Slice | Range | Permitted use |
|---|---|---|
| **DEVELOPMENT** (selection) | 2016-01-03 → 2025-01-01 (exclusive) | **Every decision**: strategy, SL mode/distance, TP, RR, filters, risk, concurrency/add-ons, shortlists, ranks, eligibility gates, **selection Monte Carlo** — evaluated through the walk-forward folds below |
| **HOLDOUT** (one shot) | 2025-01-01 → 2026-10-31 (exclusive) | **Exactly one frozen evaluation of the single locked winner** after the manifest is written. No selection, filtering, sorting, sweeps or feedback |
| **FORWARD** (sealed) | 2026-10-31 → | §16 L2 parity only, downloaded after the freeze into a sealed file |

**Walk-forward structure inside DEVELOPMENT** — six sequential folds, each a
purely chronological out-of-sample year inside a 3-year signal context:

| Fold | Signal context | Scored (OOS) window |
|---|---|---|
| `f2019` | 2016-01-03 → 2019-01-01 | 2019-01-01 → 2020-01-01 |
| `f2020` | 2017-01-01 → 2020-01-01 | 2020-01-01 → 2021-01-01 |
| `f2021` | 2018-01-01 → 2021-01-01 | 2021-01-01 → 2022-01-01 |
| `f2022` | 2019-01-01 → 2022-01-01 | 2022-01-01 → 2023-01-01 |
| `f2023` | 2020-01-01 → 2023-01-01 | 2023-01-01 → 2024-01-01 |
| `f2024` | 2021-01-01 → 2024-01-01 | 2024-01-01 → 2025-01-01 |

- Signals are built on the **whole context** (3-year look-back for the
  indicators) and scored only on the OOS window; a configuration's parameters
  are **fixed a priori** — there is no per-fold fitting, so the folds are a
  validation of one fixed hypothesis across regimes, not six selections.
- **Eligibility (declared before any run):** positive in ≥4 of 6 H1 folds,
  worst-fold max DD ≤ 8%, ≥60 H1 trades total, each direction ≥20% of trades,
  positive in ≥4 of 6 M15 folds with ≥60 M15 trades.
- **Ranking:** H1 median fold Calmar across folds, then selection MC on
  pooled development daily PnL (§11), then `payout_rate` desc →
  `avg_monthly_income_funded` desc.
- **Bounds live in `src/splits.py` only.** `src/run_grid.py` re-exports them
  under the legacy names (`LEARNING_*`, `TEST_*`, `slice_learning`,
  `slice_test`) so old scripts keep working, but new code imports `splits`.
  End bounds are exclusive (last HOLDOUT bar 2026-10-30). Do not scatter date
  literals; add a named constant first.
- HOLDOUT is scored with the same 3-year context
  (`splits.holdout_context_frame`, context from 2022-01-01), warm-up bars are
  never traded, and the winner's HOLDOUT report is written once.
- **Freeze protocol:** before the HOLDOUT-touching run, write the manifest
  defined in §6 (data SHA-256, code hashes, rulebook hashes and verification
  flags, split bounds **and fold table**, cost config, seed, MC method/N/window
  cap, candidate grid, eligibility gates, ranking rule, firm-aggregation
  rule). Any post-HOLDOUT change invalidates the result: discard it, mark the
  run folder `INVALIDATED.json`, and re-run from a clean state.
- **Disclosed touches:** earlier HOLDOUT evaluations exist and are invalid —
  `20261204T140909Z_test_final` (folds used a 1-year signal window instead of
  the declared 3-year context), `20261204T143504Z_test_final` (aborted before
  scoring), and `20261204T153712Z_test_final` (**invalidated**: the books_2
  corpus expansion, six new causal DSL indicators and the `src`-node fixes are
  post-holdout changes). They are marked in their run folders and must never be
  quoted as results. The authoritative result is `20261205T034853Z_test_final`,
  but because earlier touches were observed it is **weakened evidence**, not a
  pristine first look. See `docs/RESULTS_books2_20261205.md`.
- Legacy scripts that still select on the old TEST slice (`shortlist.py`,
  `stage3.py`, `select_best.py`, `risk_search.py`, `risk_sweep_final.py`,
  `mc_*.py`, `screen_all.py`) are superseded by `src/run_walkforward.py`.
  See gap register.

## 4. No-lookahead implementation rules

Required by the active kernels (`btcore.py:simulate_single` / `simulate_multi`,
and the standalone kernel in `make_standalone.py`):

1. Signal and ATR at bar `t` come from bar `t-1`; fill is at `open[t]`.
2. Entries (including scale-in adds, §15) are processed **before** bar-`t`
   exits; an intrabar exit cannot free a slot for a same-bar re-entry or add.
3. When stop and target are both inside a bar, the **stop wins** (pessimistic).
4. If bar `t` opens beyond a resting stop, the fill is `open[t]` (adverse gap),
   not the stop price; slippage then applies. Weekend holding is allowed at all
   three firms, so gap-through-stop is real risk, not a footnote.
5. Trailing / breakeven updates happen on bar close and affect later bars only.
6. Add-on eligibility and sizing use positions and `cl[t-1]` from the start of
   the bar, never the current close (§15).
7. Daily drawdown "last bar of day" detection uses a **precomputed** `is_eod`
   mask, never a future bar. The mask is derived from the known bar-timestamp
   schedule (`day[1:] != day[:-1]`) with a declared firm EOD reset offset
   (`reset_offset_hours`, default 0, **UNVERIFIED** until §16 confirms it). This
   is a schedule lookup, not a future price or outcome; no fill, size or signal
   may use it.

Forbidden anywhere in `src/` or `standalone/`:

- negative shifts / forward indexing unless explicitly delayed before the
  signal (the only acceptable patterns are `strategies.py:227-237` fractal and
  `strategies.py:555-565` month-end, both already shifted);
- whole-series aggregates such as `atr.mean()` used as a per-bar constant;
- `*_legacy` kernels in production (they live in `tests/legacy_kernels.py` only);
- audits that merely print `FAIL` — audits must assert and abort the run.

## 5. Execution cost model — mandatory

Declared defaults, overridable per run and recorded in every manifest:

| Component | Default | Rule |
|---|---|---|
| Spread | `0.35 USD/oz` round trip | half charged at entry, half at exit |
| Swap / rollover | `-0.05 USD/oz/night` | overnight positions only, 3× on Wednesday, charged at the firm's declared server rollover |
| Slippage | `0.10 USD/oz per side` | applied adversarially to fills; ATR-scaled variant allowed if declared |
| Commission | `0.00 USD/lot` round turn | optional fourth component; default declared **UNVERIFIED**, measured in §16 |

- Costs apply identically in research and standalone engines and are included
  in the R-multiple denominator. They are assumptions, not measurements.
- A measured correction is a model change: it routes through the freeze protocol
  (invalidate, re-freeze, re-run TEST from a clean state). At most one cost
  recalibration per configuration family; a second failure shelves it.
- The contract engine (`contract_engine.py`) applies all three components;
  commission is assumed 0 and remains UNVERIFIED. The **legacy** scripts still
  use a single flat `COST = 0.35` (`run_grid.py:34`; generator token
  `make_standalone.py:49`, literal `0.35` at `standalone/*.py:45`). See gap
  register.

## 6. Directory discipline — run-id folders

Every sweep writes one self-contained directory; nothing is overwritten in place:

```
results/runs/<UTC_timestamp>_<sweep>/
    config.json            # manifest, written BEFORE the run
    <sweep>_results.csv    # machine-readable output
    run.log                # captured stdout
```

- Timestamp format: `YYYYMMDDTHHMMSSZ`. Sweep token vocabulary: `sl_fixed`,
  `sl_atr`, `sl_trail`, `sl_be`, `sl_be_trail`, `tp`, `rr`, `select_mc`,
  `test_final`, `contract` (the end-to-end runner).
- **This is the single authoritative manifest schema.** Fields: `run_id`,
  `created_at`, `sweep`, script + code hashes, data SHA-256, signals-cache hash,
  split bounds, all four cost components, firm rulebook hashes and per-field
  verified flags, concurrency config (`max_pos`, `addon`, `addon_trigger_r`,
  `addon_size`, `max_adds`, heat cap), leverage/margin per phase, seed, MC
  method/block/N/window cap, balance, candidate grid, ranking metric, ranking
  weights, firm-aggregation rule, decision log. Both §3's freeze protocol and
  this list refer to this one manifest; the run must not start until it exists.
- A run writing outside its own folder is a bug. `logs/` is for ad-hoc output
  only. Superseded runs move to `archive/`, never deleted in place.
- `paths.py` currently has no `run_dir()` helper. See gap register.

## 7. Sweep runbook — hierarchical SL → TP → RR

All three stages run **on the DEVELOPMENT slice only**.

**Stage A — stop loss**, one run-id folder per mode:

| Mode | Grid |
|---|---|
| Fixed USD/oz stop | `$25, $50, $75, $100, $150` per ounce |
| ATR levels | `1.0, 1.5, 2.0, 3.0 × ATR(14)` |
| Trailing SL | `trail_mult` `1.0, 1.5, 2.5` |
| Breakeven | partial + BE, `partial_r` `1.0, 1.5, 2.0` |
| BE → trailing (combined) | BE trigger then trail; **required new mode** (`exit_type=3` currently silently behaves as plain SL/TP) |

**Stage B — take profit:** freeze the winning SL (highest learning Calmar under
the §11 metric, declared in the manifest); `TP = entry ± R × d`, where `d` is
that SL's dollar loss **including costs**.

**Stage C — risk/reward:** R and RR are the **same parameter**; Stage B and
Stage C share one grid: `1.0, 1.5, 2, 2.5, 3, 4, 5, 6, 8`. Stage C freezes the
SL/TP basis chosen in A/B and performs the authoritative RR sweep; Stage B is
its narrowed pre-pass, not a second metric.

Concurrency and add-on dimensions (§15) are swept on DEVELOPMENT alongside
SL/TP/RR/risk/filters; they are part of full configuration identity.

**Stage D — final test:** the single locked winner gets one frozen one-shot
evaluation on HOLDOUT (2025-01-01 → 2026-10-30) under each firm rulebook. This
is the same event as §11's one-shot HOLDOUT — no selection, no second
configuration, no feedback.

Implementation gaps (kernel fixed-dollar stop parameter, BE→trail mode, sweep
driver scripts) are listed in section 13.

## 8. Filters as a first-class sweep dimension

- A "configuration" includes filter on/off and filter parameters; filters are
  swept on the learning slice alongside SL/TP/RR.
- Required filters: a trend filter and an FVG (fair-value-gap) filter. Both now
  exist as `filter_trend` / `filter_fvg` (`strategies.py:63,70`) and are swept as
  four mask variants; `_supertrend_pd` (`strategies.py:48-61`) was the causal
  helper reused to build them.
- Causal contract: gap detection may look forward only to confirm a pattern,
  then must delay the result before it reaches the signal — follow the fractal
  template at `strategies.py:227-237`. No whole-series aggregates.
- Filter state must align with the host strategy's shift convention: strategies
  01–51 return pre-shifted signals (2-bar effective delay), the rest return raw
  signals (1-bar engine delay).
- Filters must live in `strategies.py` so the SHA-256 cache key
  (`run_grid.py:44-45`) invalidates; a filter defined elsewhere silently serves
  stale signals. **Because `build_signals()` hashes the file bytes, filter
  variants must be explicit functions with distinct names** (e.g.
  `strategy_c08_rsi2_vwap_trend`, `..._fvg`, `..._trend_fvg`), not runtime
  toggles. Cache meta must also cover the data SHA-256, filter/strategy params
  and pinned library versions; today it holds only `strategy_hash` (DEFERRED).

## 9. Numba JIT and parallel execution — mandatory

- Every per-bar simulation must run through `@njit(cache=True)`, nopython
  kernels. Active kernels: `btcore.py:simulate_single` / `simulate_multi` and the
  standalone `simulate_multi` (`make_standalone.py:127`, 9 generated scripts).
- Add explicit C-contiguous signatures (`float64[::1]`, `int8[::1]`,
  `int32[::1]`, `int64[::1]` for `t_entry`/`t_exit`); no object mode, no
  `exec()` of the generator template with caching — generated scripts must be
  materialised to disk first.
- Pin exact versions (`numba==0.61.2`, `numpy==2.2.6`, `pandas==3.0.1`) in
  `requirements.txt` (currently ranges). The environment variables
  `NUMBA_CACHE_DIR=data/cache/numba`, `NUMBA_NUM_THREADS=1` (baseline) and
  `NUMBA_THREADING_LAYER` must be set by the runner before importing numba, and
  recorded in the manifest; kernels are pre-warmed serially before any parallel
  region.
- **Parallel workers:** process-based, one per available core (4 on this host).
  Each worker gets a disjoint sweep configuration and writes only its own
  run-id folder.
- Generate RNG starts once in the parent with a fixed seed; never share a
  generator across workers. Keep `build_signals()` serial and make its cache
  writes atomic (temp file + `os.replace`) — `run_grid.py:70-73` is non-atomic.
- Refactor `select_best.set_engine` (`select_best.py:43-61`) to pass config
  explicitly: its 17 mutated module globals make concurrent evaluation unsafe.
- `prange` is allowed only after explicit signatures, determinism tests and the
  global-state refactor pass. Floating-point reductions must be bit-identical
  at 1, 2 and 4 threads.
- Performance priority: (1) collapse the 1008-call grid at `run_grid.py:96-99`
  into one jitted batch kernel; (2) jit `evaluate_single_challenge`
  (`btcore.py:562`, loop `:593`) and the standalone `evaluate_challenge`
  (`make_standalone.py:426`); (3) process pool; (4) jit the Gann/Renko signal
  loops; (5) remove duplicated work at `final_check.py:76` and hoist the
  2,000-simulation loop out of the firm loop at `check_goat.py:22-28` (it
  currently runs three times).

## 10. Very thorough test suite — mandatory (DEFERRED)

```
tests/conftest.py                    fixtures; all 87 strategies; tmp_path cache isolation
tests/test_no_lookahead.py           existing 4 + fill==open[t], trailing-on-close, stop-first, gap-through-stop
tests/test_strategy_causality.py     truncation audit parametrised over all 87 strategies
tests/test_engine_invariants.py      costs (4 components), TP=R×SL, BE, fixed-$ stop, add-on modes
tests/test_engine_parity.py          btcore 10-tuple vs standalone 13-tuple (first 10 bit-equal)
tests/test_split_and_selection.py    split bounds, non-overlap, cache hash, selection MC on DEVELOPMENT, exactly one HOLDOUT touch of one winner
tests/test_production_hygiene.py     no *_legacy, audits abort, manifest, run-id/no-overwrite
tests/test_filters.py                trend/FVG causality and shift alignment
tests/test_numba_engine_parity.py    golden hashes, bit-equivalence across engines
tests/test_numba_determinism.py      subprocess 1/2/4 threads, order-independent selection
tests/test_numba_no_object_mode.py   nopython, cache=True, explicit signatures
tests/test_selection.py              direction gate, payout/profit/day metrics, weighted score, norm degeneracy, censoring cap, firm-mean aggregation
tests/test_firm_rulebooks.py         EOD max(balance,equity) reference, static floor, daily denominator, min-3-days, P1→P2→funded chain, payout/split/refund/fee, margin/lot step, per-firm golden cases
tests/test_concurrency.py            max_pos, heat cap, margin skips, add trigger from t-1, BE-required, no averaging down, one add per bar, chain reset, earn-your-place gate
tests/test_parity_live.py            live runner event-loop replay vs research kernel, bit-identical trades
tests/test_forward_seal.py           sealed forward download-once, SHA logged, no research access before freeze
```

- A causality test must fail on a whole-history aggregate and on a future-row
  read; the negative control for a lookahead kernel is `tests/test_no_lookahead.py`
  (a `*_legacy` import must fail — see gap register: `tests/legacy_kernels.py`
  is specified but not present).
- Present today (465 tests): `test_no_lookahead.py`, `test_strategy_causality.py`,
  `test_selection.py`, `test_engine_invariants.py`, `test_engine_parity.py`,
  `test_firm_rulebooks.py`, `test_mc_chain.py`, `test_hygiene.py`,
  `test_campaign_guard.py`, `test_walkforward.py`, `test_dsl.py`,
  `test_compiler.py`, `test_codegen_lint.py`, `test_brief.py`, `test_miner.py`,
  `test_retrieval.py`, `test_ingest.py`, `test_mcp_server.py`.
  `test_dsl.py` now also covers the six new indicators and regression tests for
  source-carrying indicators inside arithmetic. The remaining §10 files are
  DEFERRED and must be implemented before any result is published.

## 11. Final selection methodology

The unit of selection is a **full configuration**, not a base strategy name:

```
strategy, risk, rr, SL mode/distance, exit_type, trail_mult, partial_r,
max_pos, addon (+ trigger/size/max_adds, §15), filter on/off + filter params
```

1. **Prefilter (DEVELOPMENT only).** Keep configurations with total return > 0
   after all costs, and long trades ≥ 20% and short trades ≥ 20% of closed
   trades (minimum 20 trades). Direction comes from `t_dir` — kernel tuple index
   5 (`btcore.py:228,470`) — which current metrics never export. This gate is
   deliberately strict and excludes previously validated one-sided candidates;
   no exception may be added post-hoc.
2. **Top 10.** Rank survivors on DEVELOPMENT by the **locked** metric:
   fold Calmar = annualised return / equity-based max drawdown, minimum 20
   trades, drawdown guard ≤ 8% (Aqua's limit, the tightest of the three firms).
   Annualisation uses each fold's own calendar span (§3). No post-hoc change.
3. **Selection MC (DEVELOPMENT only).** One Monte Carlo pass over exactly those 10
   configurations, run separately under each firm rulebook (§14): fixed seed
   `123`, `N = 1000` paths per firm (manifest-recorded), process-per-core
   workers. Method: circular block bootstrap of DEVELOPMENT trading-day
   mark-to-market PnL pooled across the six folds, mean block 10 days
   (preserves loss clustering); i.i.d. trade-order shuffling is forbidden.
   Each path chains P1 → P2 → funded through
    the exact rulebook. **Phase window cap and funded horizon: 180 calendar days
    (~2,907 h1 bars)** — the cap is a rulebook constraint, not a data-size
    constraint, and the pooled DEVELOPMENT series is far longer than one cap.
   Failures contribute −fee and time. RNG starts are generated once in the
   parent (§9).
4. **MC exports (per config × firm):** `n_payouts`, `net_profit`,
   `avg_days_to_pass`, `avg_days_to_funded`, `n_long_trades`, `n_short_trades`,
   pass fields, concurrency metrics (§15), and full config identity + `firm_id`.
   Both challenge evaluators must gain `pass_bar` / `pass_day` /
   `calendar_days` fields; today `days` counts distinct traded days and `bars`
   is a slice offset, neither is calendar time.
5. **Definitions (locked):**
   - `n_payouts` = funded cycles booking a positive payout.
   - `net_profit` = trader USD after all execution costs, after profit split,
     after challenge fees, with the refundable fee added back at first payout;
     mean over MC paths.
   - `avg_days_to_pass` = calendar days from window start to the P1 pass bar.
     A path that never passes P1 contributes the 180-day cap. No NaNs.
   - `days` (distinct traded days) is retained solely for the min-trading-days
     rule (§14).
6. **Weighted score**, weights fixed before the MC run. Computed per firm
   across the 10 finalists:
   ```
   score_firm = 0.50 · norm(n_payouts)
              + 0.30 · norm(net_profit)
              + 0.20 · (1 − norm(avg_days_to_pass))
   ```
   `norm` = min–max scaling across the 10 finalists to `[0,1]`; if all 10 values
   are equal, `norm = 0.5` for all (declared degenerate case). Final score =
   mean of the three firm scores. Ties break by firm-mean payouts desc → firm-mean
   profit desc → firm-mean days asc; if all still tie, by config hash ascending.
   One configuration, three accounts; per-firm scores are published alongside
   the winner. The 10-per-firm tables are a **DEVELOPMENT output** for human review;
   they are never ranked on HOLDOUT.
7. **HOLDOUT (one shot).** The single locked winner receives one frozen MC report
   on 2025-01-01 → 2026-10-30 under each firm rulebook, same seed/N/method and
   the same 180-day cap. No ranking, no argmax, no feedback, no second
   configuration. This is the only holdout touch and is identical to §7 Stage D.
8. **Reporting honesty.** Preserve the caveats in `docs/CORRECTED_RESULTS.md`:
   no claim of gate-clearing, supertrend exclusion, the single-phase `stage3.py`
   evaluator is not authoritative until the §14 chain is implemented, and the
   chronology caveat of the retired split is retained as history (§3).
   Forward evidence is the §16 parity gate, not a backtest claim.

## 12. Sign-off checklist — no result published unless all are true

- [ ] Every decision, including the selection MC, was made on the DEVELOPMENT
      slice only, evaluated through the six walk-forward folds of §3.
- [ ] HOLDOUT was evaluated exactly once, after a signed manifest, for the single
      winner, with no feedback.
- [ ] No `day[k+1]`, no whole-history aggregate, no forward leak, no `*_legacy`
      in `src/` or `standalone/`.
- [ ] Truncation, entry-timing and gap-fill audits assert and pass.
- [ ] Costs (spread, swap, slippage, commission) are configured, applied and
      recorded; any recalibration re-froze and re-ran HOLDOUT.
- [ ] Firm rulebooks (§14) drive the evaluator; UNVERIFIED fields use declared
      conservative defaults and are listed in the manifest.
- [ ] Concurrency rules (§15) applied; default single position unless earned.
- [ ] Kernels are jitted, cached, object-mode free, deterministic at 1/2/4 threads.
- [ ] Outputs live in a unique run-id folder with the complete §6 manifest.
- [ ] Direction gate, weighted score, firm-mean aggregation, tie-break, norm
      degeneracy and censoring cap applied exactly as written in §11.
- [ ] §16 parity gates L1–L4 passed and logged before any production account.

## 13. Gap register — current state vs required

**Fixed in this pass**

| Item | Location | Status |
|---|---|---|
| Renko whole-history `atr.mean()` | `strategies.py:224-241` | Fixed: causal rolling ATR shifted one bar |
| `day[k+1]` EOD peek | `btcore.py`, `make_standalone.py` template, 9 standalones | Fixed: precomputed `is_eod` mask |
| Legacy lookahead kernels in production | `btcore.py` | Moved to `tests/legacy_kernels.py`; test import updated |
| Competing contracts (`AGENTS.md` vs `Qwen.md`) | repository root | Merged into this single contract; `Qwen.md` archived |
| Data sources | `data/XAU_H1.csv`, `data/XAU_M15.csv` | Rebuilt from Dukascopy; old `XAU_1h_merged.csv` deleted; DEVELOPMENT = 2016-01-03 → 2024-12-31, HOLDOUT = 2025-01-01 → 2026-10-30 |
| Contract-compliant engine | `src/contract_engine.py` | New njit kernels: fixed-$ stops, BE→trail (`exit_type=3`), spread/slippage/swap, gap-through-stop, P1→P2→funded payouts, calendar pass days, direction counts |
| End-to-end runner | `src/run_contract_pipeline.py` | Learning sweeps → prefilter → top 10 per firm → selection MC → weighted score → one-shot HOLDOUT; run-id folders + manifest |
| Trend / FVG filters | `strategies.py:63,70` | Causal filter functions, swept as four variants |
| Signal cache invalidation | `run_grid.py:44-45,55-73` | Key now includes strategy hash, data hash, bar count; atomic writes |
| Reversed temporal split (§3) | `src/splits.py`, `src/run_walkforward.py` | Fixed: chronological DEVELOPMENT (2016-01-03 → 2024-12-31) with six 3y-context/1y-OOS folds, HOLDOUT 2025-01-01 → 2026-10-30, sealed FORWARD; `run_grid` keeps legacy names as aliases |
| Walk-forward selection runner | `src/run_walkforward.py` | Book-derived candidates → fold eligibility gates → firm MC on pooled development PnL → freeze manifest → one-shot HOLDOUT; run-id folder + `INVALIDATED.json` discipline |
| Per-config `is_eod_mask`/`swap_multiplier` recomputation | `run_walkforward.py:_frame_arrays` | Memoised per frame; fold sweep 23 min → 2 min (numba kernel was never the bottleneck) |
| books_2 corpus expansion | `scripts/ingest_new_books.py`, `scripts/build_new_briefs.py` | SHA-256 dedupe (116 duplicates skipped), 30 usable new books ingested (6,758 → 13,054 chunks); 101 cited briefs from 15 books |
| Six new causal DSL indicators | `src/strategy_dsl.py` | `psar`, `stoch_k`/`stoch_d`, `willr`, `adx`, session `vwap`, `supertrend`; truncation-tested |
| `_val`/`describe` `src`-node ordering bug | `src/strategy_dsl.py` | Fixed: indicator nodes carrying `src` were collapsed to the raw source in arithmetic and in `rule_text()`; regression tests added |
| Unsatisfiable lagged-extreme briefs | `scripts/build_new_briefs.py` | Lagged low/high vs non-lagged Donchian corrected to the current bar (causal, next-open fill) |
| Compile / prune / document pipeline | `scripts/compile_briefs.py`, `scripts/document_strategies.py` | Exact registry pruning (158 rules) and `docs/STRATEGIES.md` generated from the registry |
| Parallel H1 fold sweep | `run_walkforward.py:_fold_rows` | Fork process pool (4 workers), verified bit-identical to sequential |

**Open / DEFERRED — required before the corresponding results are published**

These remain in the **legacy** scripts (`shortlist.py`, `stage3.py`, `select_best.py`,
`risk_search.py`, `risk_sweep_final.py`, `mc_*.py`, `screen_all.py`, `btcore.py`,
`make_standalone.py`, `standalone/*.py`) and are NOT used by `run_contract_pipeline.py`:

| Item | Location |
|---|---|
| Commission component and swap sign/amount verified | §5, `contract_engine.py` (commission = 0 assumed) |
| Firm rulebook YAMLs + per-field verification (§14); rulebooks are hardcoded dicts in the runner | `config/firms/*.yaml`, `run_contract_pipeline.py:47-57` |
| Margin/lot guard, static-floor verification, min-days verification (§14) | `contract_engine.py:evaluate_path` |
| Concurrency heat cap, pyramid add modes, skip counters, earn-your-place gate (§15) | `contract_engine.py`, sweep drivers |
| Firm-mean aggregation across the three rulebooks (§11 currently scores each firm separately) | `run_contract_pipeline.py:score_table` |
| Explicit Numba signatures, `NUMBA_*` env setup, process pool, 1/2/4-thread determinism tests | `contract_engine.py`, `requirements.txt` |
| Audits must assert/abort (legacy audits still print; FAIL mis-paired) | `make_standalone.py:730,758-762` |
| Full 16-file test suite listed in §10 (`tests/legacy_kernels.py` negative control missing; 19 files / 465 tests exist) | `tests/` |
| Sealed post-freeze forward download + parity harness + live replay (§16) | `scripts/`, `tests/test_parity_live.py`, `tests/test_forward_seal.py` |
| Cache key also covers library versions | `run_grid.py:44-45` |
| Selection MC on pooled development PnL is near-non-discriminative (all finalist payouts ~0.1%: development daily PnL too small vs the 8% P1 target); ranking then rests on fold Calmar | `run_walkforward.py:_run_mc`, §11.3 |
| Owner-authorised martingale ladder in prop-firm ranking (§17 exception) | DEVELOPMENT-only ranking, §17 exception
|  new module with numba kernels | Now implemented
|  ranking driver script | Now implemented
|  test suite | Now implemented (14 tests)
| docs/PROP_FIRM_RANKING.md documentation | Now created
| No §16 parity gate run; no production claim possible | §16 |

## 14. Firm rulebooks — `config/firms/*.yaml` drives the existing evaluator (DEFERRED)

`evaluate_single_challenge` reads one rulebook instead of hardcoded constants.
Same kernel, same MC, three rulebooks. Source: PropFirmMatch listings for the
5K 2-step programs (`docs/goatfunded.md`, `docs/fundingpips.md`,
`docs/aquafunded.md`). Every field carries `verified: true|false`.

| Field | Goat | FundingPips | Aqua |
|---|---|---|---|
| Program | Goat 2-Steps 5K | Challenges 2-Steps 5K | Sea Horse 2-Step 5K |
| Fee | $17 | $36 | $39 |
| P1 / P2 target | 8% / 6% | 8% / 5% | 8% / 5% |
| Daily DD | 4% | 5% | 5% |
| Max DD | 10% static | 10% static | 8% static |
| Daily reset | Balance/Equity — Highest at EOD | same | same |
| Min trading days | 3 | 3 (evaluation only) | 3 |
| Time limit | unlimited | unlimited | unlimited |
| Leverage eval / funded | 1:100 / 1:50 | 1:100 / UNVERIFIED | 1:100 / 1:50 |
| Profit split | 80% | 80% | 90% |
| Payout | bi-weekly | bi-weekly 80% (default policy) | 14 days |
| Refundable fee | yes | yes | yes |
| Copy trading | NO | yes | yes |
| News / EA / weekend / overnight | allowed | allowed | allowed |
| Stop-loss required | no (we always attach one) | no (we always attach one) | no (we always attach one) |

FundingPips payout options (weekly 60%, on-demand 90%, bi-weekly 80%, monthly
100%): the declared default is bi-weekly 80%, matching the headline split. Any
other option is a pre-freeze configuration choice recorded in the manifest.
FundingPips reset-fee offer (eval only, within 7 days of breach) is a rulebook
field, default disabled. Aqua same-account hedging is allowed by the firm but
disabled in our config for cross-firm consistency (§15).

Evaluator rules (all firms):

- Initial balance $5,000. Gold contract 100 oz/lot, lot step 0.01, min 0.01.
- Equity = balance + floating PnL − accrued costs (spread, swap, commission,
  slippage). Drawdown checks run on equity every bar.
- At each EOD bar (`is_eod` mask, offset by `reset_offset_hours`, default 0
  UNVERIFIED): `daily_ref = max(balance, equity)`. During the following day,
  daily breach when `daily_ref − equity ≥ daily_dd_pct × denominator`.
  Denominator default: the stricter of `initial_balance` and `daily_ref`
  (conservative, UNVERIFIED — §16 confirms the firm's actual rule).
- Max DD is STATIC: floor = `initial_balance × (1 − max_dd_pct)` fixed forever
  (Goat/FP $4,500; Aqua $4,600). It never trails. Breach when equity ≤ floor.
- Phase chain: P1 (fresh $5K) → pass → P2 (fresh $5K, same DD rules, target per
  table) → pass → funded (funded leverage, payout schedule, split, refund at
  first payout, fee charged at each P1 start). Breach at any phase ends the
  cycle. `n_payouts` counts funded cycles booking a positive payout.
- Pass condition: equity ≥ initial × (1 + target_pct) AND distinct traded days
  ≥ min_days. A trading day = a day with ≥1 executed entry (declared, verify).
  If the target is hit before min days, the path continues until both hold or a
  breach occurs. `pass_bar` / `pass_day` / `calendar_days` exported. FP funded
  min days = 0; Goat/Aqua funded min days UNVERIFIED, default 0.
- Margin guard: required_margin = notional / leverage(phase); entry rejected if
  required_margin > 0.9 × free_margin (10% buffer declared). Rejections counted
  (`n_skipped_margin`). Funded 1:50 binds on gold at $5K; hard constraint, not
  a tuning knob.
- Payouts: at each scheduled payout bar, if eligible, book
  `positive_profit × split`; add fee refund at first payout (timing
  UNVERIFIED). Minimum payout threshold and consistency rules UNVERIFIED,
  default none — production is BLOCKED while any DD/payout field is UNVERIFIED
  (§16 L3 verifies them).
- Copy trading: Goat forbids it. Production runs one independent runner instance
  per account, no trade copier, on all three firms for consistency.

UNVERIFIED fields to confirm before production (via firm dashboard/rulebook and
§16 L3): EOD reset offset/timezone per platform; daily-DD denominator; P2 target
label reading; commission and actual swap sign/amount; FP funded leverage;
funded-phase consistency / minimum payout; refund timing; Goat copy-trading
scope. The live runner refuses to start if any DD/payout rulebook field is
UNVERIFIED or if code SHA ≠ frozen manifest SHA.

## 15. Concurrent positions and scale-in (DEFERRED)

Default: **OFF**. Production baseline is `max_pos = 1`, `addon = none`.
Concurrency must earn its place on DEVELOPMENT; it is never enabled because it
"looks more professional". It is a swept dimension, part of full config
identity (§11).

Sweep grid (DEVELOPMENT only):

| Dimension | Grid |
|---|---|
| max_pos | 1, 2, 3 |
| addon mode | none, pyramid |
| addon_trigger_r | 0.5, 1.0, 1.5 (R = initial risk of the unit, costs included) |
| addon_size | 0.5, 1.0 × base per-trade risk |
| max_adds | 1, 2 (original + adds ≤ max_pos) |

Forbidden unconditionally: averaging down / adding to losers, martingale sizing,
grid recovery, opposite-direction hedging to lock exposure. Adds are
same-direction only. These are prop-account killers under a 4–5% daily DD and
are banned regardless of backtest score.

Scale-in condition (pyramid mode), all must hold at the start of bar `t`,
evaluated on `cl[t-1]` and position state carried into the bar:

1. An existing same-direction unit is open and its stop is at breakeven or
   better (longs: stop ≥ entry; shorts: stop ≤ entry). Prior risk must be
   retired before new risk is added.
2. That unit's floating profit at `cl[t-1]` ≥ `addon_trigger_r × R`.
3. The host strategy's causal signal still agrees with the direction.
4. Aggregate open risk after the add ≤ heat cap (below).
5. Margin guard passes (§14).
6. At most one add per bar; entries/adds processed before exits (§4); an
   intrabar exit cannot free a slot for a same-bar add.

The add fills at `open[t]`, sized `addon_size × base_risk`, with its own stop per
the configured SL mode. Trailing/BE updates remain on-close only. Each unit keeps
its own stop; chain identity exists only for add eligibility. When all units
close, the chain resets.

Heat cap (hard kernel guard, derived from the firm rulebook):
`daily_heat_cap = 0.50 × daily_dd_pct × initial_balance` → Goat $100,
FundingPips $125, Aqua $125 at $5K. Aggregate open risk = sum over open units of
(distance to current stop × ounces), plus the new entry/add risk, plus a
declared gap reserve for weekend/news gap-through-stop (§4). Entries or adds that
would exceed the cap are skipped and counted (`n_skipped_heat`). The cap is a
safety constraint, never relaxed to make a config pass.

Earn-your-place gate: a concurrent/add-on configuration is eligible to win only
if, on DEVELOPMENT, its firm-mean weighted score (§11) exceeds the best
`max_pos=1, addon=none` sibling (same strategy, SL, TP, RR, filter, risk) by ≥5%
relative; worst single-day equity loss ≤ 75% of the tightest daily budget (Goat:
≤ $150); and zero daily-DD / max-DD breaches in the DEVELOPMENT historical replay
at the selected risk. Otherwise the parsimony tie-break applies: the
single-position sibling wins. MC under each firm rulebook prices any remaining
breach risk into `n_payouts` / `net_profit`; the gate is a floor, not a
substitute.

Required exports: `max_concurrent_units`, `n_adds`, `n_skipped_heat`,
`n_skipped_margin`, `peak_aggregate_open_risk`, `worst_day_equity_loss`,
`n_daily_breaches`, `n_max_breaches`, per firm. Until the sweep proves otherwise,
the deployed default remains `max_pos = 1`, `addon = none`.

## 16. Parity gate before production — unseen data, mandatory (DEFERRED)

Parity is a gate, not a selection slice. No configuration choice is ever made on
parity data. Order: L1 green → freeze → TEST one-shot (§11) → L2 → L3 → L4.

- **L1 — Engine parity (offline, CI on every commit).** Replay ≥ 5,000 fixture
  bars through the live runner's event loop with a mocked broker. Trades must
  be 100% identical to the research kernel (entry bar, direction, size, exit
  bar/reason). The runner imports the same pinned `strategies.py` + kernel —
  parity by construction, not reimplementation. Any mismatch is a bug and
  blocks the freeze.
 - **L2 — Unseen-bar parity.** Research data ends 2026-10-30. At freeze time,
  download 2026-10-31 → freeze timestamp once via a sealed script into
  `data/XAU_H1_forward_sealed.csv` / `data/XAU_M15_forward_sealed.csv`; log
  SHA-256 in the manifest. These bars are
  never opened for any decision. Run the locked winner on them. Gates: zero
  causality/timing violations; trade frequency, win rate and avg-R inside the
  95% bootstrap bands from the selection MC; equity above the 5th-percentile MC
  envelope at equal trade count. After a re-freeze, the parity slice must be
  strictly later, still-unseen bars.
- **L3 — Demo rule parity (2 weeks, same platform/feed as production).** Confirm
  empirically: EOD reset hour, `max(balance,equity)` reference, daily-DD
  denominator, swap charge/sign, commission, lot/margin math, payout eligibility.
  Gates: computed DD headroom matches the platform dashboard within 0.1% of
  balance for 10 consecutive trading days; swap/commission/lot/margin math
  exact; slippage p95 ≤ 0.15 USD/oz per side (declared 0.10 × 1.5). This gate
  flips the §14 UNVERIFIED fields to verified. A cost mismatch routes through
  §5 (one recalibration per family).
- **L4 — Canary, then scale.** Goat $17 first (cheapest fee, tightest daily 4% —
  the hardest rulebook), at the locked production risk, for 4 weeks or ≥ 30
  trades. Two clean weeks → add FundingPips and Aqua. One independent runner per
  account, no copier. Kill switch: flatten + halt at 80% of the daily budget
  consumed or 80% of the distance to the static floor; stale-bar halt; restart
  recovery from persisted state; idempotent order IDs. SL always attached even
  though the firms do not require it.

Failure routing (pre-committed, recorded in the manifest):

- Mechanics bug → fix code, restart L1 + L3. Not strategy tuning.
- Costs worse than declared → one recalibration: invalidate, re-freeze, re-run
  TEST from a clean state, parity on later unseen bars. Second failure → shelve
  the family.
- L2 performance failure with correct mechanics → shelve the family. No
  re-tuning on parity data; the next hypothesis comes from DEVELOPMENT only.
- Canary breach with correct rule tracking → variance; retry once. Budget cap
  $100/month across retries; 3 consecutive breaches → halt family, review.
- No production account is started while any §14 DD/payout field is UNVERIFIED
  or any L1–L4 gate is red.

## 17. Personal-account martingale track — explicit, scoped exception

§15 bans martingale **unconditionally for the prop-firm pipeline**. This section
records a deliberate, owner-approved exception for a **separate personal-account
research track** only. It does not relax any prop-firm rule.

- Scope: everything under `personal/` and the tests in
  `tests/test_personal_martingale.py`. The prop-firm pipeline (`src/`,
  `standalone/`, `config/firms/`) is unchanged and remains bound by §14–§16
  for production or gate-clearing claims.
- The personal track may size trades by a loss-recovery (martingale) ladder.
  Declared rule: after a loss, the next position is sized so that a win at the
  configured TP recovers the accumulated net loss **plus at least $10**, with
  costs (spread, slippage, commission) included. The ladder is capped at a
  declared number of levels and a declared per-trade risk fraction; when the
  cap binds, the ladder resets and the loss is accepted.
- **Prop-firm ranking exception (owner-authorised, 2026-12-05):** the DEVELOPMENT-only
  prop-firm ranking (section 11 may use martingale ladder sizing where the firm's
  rulebook explicitly permits it — currently AquaFunded ≤2% risk per trade idea,
  CTI 1-Step ≤2%, E8 Pro no hard cap 1–1.5% recommended). This exception applies
  solely to the DEVELOPMENT slice evaluation for ranking purposes; the base
  pipeline defaults remain `max_pos=1, addon=none` with no martingale. Ranking
  outputs carry the chronology caveat of §3 and are not gate-clearing.
- §1 (no lookahead), §2 (data contract), §3 (temporal split), §5 (costs),
  §6 (run-id folders + manifest) and §9 (numba) still apply to the personal
  track. Selection is on the personal-track LEARNING slice only; the locked
  winner gets exactly one frozen TEST evaluation.
- Personal-track outputs are **not** prop-firm results and must never be
  reported as gate-clearing, firm-rule-compliant, or production-ready. They
  carry the same chronology caveat as §3 and the martingale ruin caveat.
- No personal-track code may be imported by `src/` or `standalone/`.

- Personal-track split (owner-declared, 2026-11-29): for the small-account
  martingale study the temporal split is LEARNING 2016-01-01 → 2021-01-01 and
  TEST 2021-01-01 → data end. Learning still precedes test and TEST is still a
  single frozen evaluation. This supersedes the §3 date bounds for the personal
  track only. The earlier 2026-LEARNING study remains archived as a separate
  experiment.

- Owner-authorized exploratory TEST ranking (2026-11-29): on the personal
  track only, the owner may request exploratory ranking of configurations on
  the 2021+ TEST slice. This is explicitly **not** a valid out-of-sample
  result and must never be reported as holdout evidence or as a gate-clearing
  claim. The one-shot rule remains in force for any result claimed as a
  holdout. Such runs must carry a manifest flag `exploratory_test_ranking: true`
  and the output label "contaminated — TEST used for selection".
