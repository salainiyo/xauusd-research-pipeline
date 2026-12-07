# XAUUSD Backtest Pipeline + Trading-Book RAG

[![CI](https://github.com/salainiyo/xauusd-research-pipeline/actions/workflows/ci.yml/badge.svg)](https://github.com/salainiyo/xauusd-research-pipeline/actions/workflows/ci.yml)
[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/)
[![tests](https://img.shields.io/badge/tests-479%20passed-brightgreen.svg)](#tests)

A no-lookahead research pipeline that evaluates causal gold strategies against
three prop-firm rulebooks, plus a local vector database of trading books that
the coding agent uses to design and validate new strategies.

Everything is governed by `AGENTS.md` (the operating contract). Read it before
publishing any number.

> **Public mirror.** This is a public edition of a private research repository.
> The book corpus (PDF/EPUB/TXT) and the extracted-text evidence packs are
> intentionally **not** included, for size and copyright reasons. The ingestion,
> retrieval, strategy-generation and backtest code is complete and runs on your
> own corpus.
>
> **Learning journey.** This project is the applied artifact for **Phase 10
> (RAG engine)** of the 15-phase curriculum in
> [`salainiyo`](https://github.com/salainiyo/salainiyo), and reinforces
> **Phase 02** (idempotent ETL / integrity guards) and **Phase 13** (agentic
> tool use). See [`LEARNING_JOURNEY.md`](LEARNING_JOURNEY.md) for the full map.

## Layout

```
src/                 research pipeline
  paths.py           single source of truth for paths (+ run_dir helper)
  btcore.py          data loader + njit research kernels (10-tuple, is_eod, t_dir)
  strategies.py      causal strategy library + trend/FVG filters
  contract_engine.py firm rulebook evaluator + daily Monte Carlo chain
  run_grid.py        Stage A/B/C sweeps, signal cache, run-id folders, manifest
  splits.py          authoritative temporal split (§3): development folds,
                     holdout, sealed forward, warmup/embargo
  run_walkforward.py book-derived candidates -> 6 OOS folds -> eligibility ->
                     firm MC -> freeze manifest -> one-shot holdout
  run_contract_pipeline.py  prefilter -> top10 -> selection MC -> weighted score
  strategy_dsl.py    causal JSON rule-tree -> signals (the strategy compiler core)
  generated_strategies.py  auto-generated functions (hash-covered; do not edit)
  run_campaign.py    briefs -> variants -> H1+M15 LEARNING leaderboard + dossiers
  robustness.py      sub-period, cost-stress, bootstrap diagnostics
knowledge/           book vector DB (RAG)
  schema.py          StrategySpec / Chunk / StrategyPattern models
  store.py           FastEmbed (ONNX bge-small) + Chroma / in-memory stores
  ingest.py          PDF/EPUB/TXT -> structure-aware chunks -> embeddings
  search.py          retrieval with citations + canonical topics
  miner.py           per-book evidence packs (10 canonical topics)
  brief.py           StrategyBrief (cited rules, DSL trees, provenance)
  synth.py           auto_briefs (topic templates x book variants) + agent briefs
  compiler.py        brief -> generated_strategies.py (lint + registry)
  gen_strategy.py    legacy archetype codegen + lookahead lint
  mcp_server.py      MCP tools for the agent (search_books, ...)
  cli.py             ingest / search / stats / mine / autobriefs
config/firms/        Goat / FundingPips / Aqua rulebooks (verified flags)
datasets/            owner-provided XAU H1 + M15 CSV (preferred)
books/               drop your PDFs/EPUBs/TXT here (+ MANIFEST.yaml)
tests/               offline suite (synthetic data + fake embedder)
scripts/             build_datasets.py (Dukascopy, one-time heavy download)
```

## Setup

The engine runs on the pinned stack already present (`numba==0.61.2`,
`numpy==2.2.6`, `pandas==3.0.1`). The knowledge layer additionally needs:

```bash
pip install --user --break-system-packages chromadb fastembed pymupdf mcp
```

`fastembed` uses ONNX (no torch). The `bge-small-en-v1.5` model (~130MB) is
pulled once and cached locally; after that everything is offline.

## Data

The pipeline prefers `datasets/xauusd_h1_2016-2026.csv` and
`datasets/XAU_M15.csv`, falling back to `data/XAU_H1.csv` / `data/XAU_M15.csv`.
Rebuild from Dukascopy only if needed (heavy download):

```bash
python3 scripts/build_datasets.py
```

Splits (AGENTS.md §3, authoritative in `src/splits.py`; `src/run_grid.py`
re-exports the legacy `LEARNING_*`/`TEST_*` names as aliases):

- **DEVELOPMENT** 2016-01-03 → 2025-01-01 (exclusive): all selection, scored
  through six walk-forward folds (`f2019`…`f2024`), each a 1-year OOS window
  inside a 3-year signal context.
- **HOLDOUT** 2025-01-01 → 2026-10-31 (exclusive): exactly one frozen
  evaluation of the locked winner, after the manifest is written.
- **FORWARD** 2026-10-31 →: sealed §16 parity data, downloaded after the freeze.
  Bars at or after `FORWARD_START` are never used by any slice.

## Backtest pipeline

```bash
# Stage A stop-loss sweeps (one run-id folder per mode)
python3 src/run_grid.py sl_atr datasets/xauusd_h1_2016-2026.csv

# Full pipeline: Stage A/B/C -> prefilter -> top10 -> selection MC -> score
python3 src/run_contract_pipeline.py datasets/xauusd_h1_2016-2026.csv 1000

# Walk-forward selection over book-derived candidates (the §3 protocol)
python3 src/run_walkforward.py --shortlist 60 --mc 20
python3 src/run_walkforward.py --resume results/runs/<ts>_test_final   # reuse folds.csv
```

Outputs land in `results/runs/<UTC>_<sweep>/` with a manifest written before the
run (`config.json`), results CSVs and `run.log`. The one-shot HOLDOUT evaluation
(`run_one_shot_test` / `run_walkforward`) refuses to run without a
`freeze_manifest.json` whose locked winner matches. A run that is invalidated
after a HOLDOUT touch gets an `INVALIDATED.json` in its folder and must never be
quoted as a result.

## Knowledge layer (RAG)

```bash
python3 -m knowledge.cli ingest          # index books/ (idempotent by SHA-256)
python3 -m knowledge.cli search "breakout confirmation with volume" --k 8
python3 -m knowledge.cli stats
```

The MCP server (`knowledge/mcp_server.py`) is registered in
`.opencode/opencode.json` so the agent can call `search_books`,
`get_strategy_patterns`, `library_stats` and `list_topics` while designing
strategies. Every result carries book/chapter/page citations.

### Strategy design loop (books -> strategies -> backtests)

This is the "AI creates a strategy from the book contents" path. It works even
when a book never states an explicit strategy: the miner captures testable
mechanisms (e.g. "volume expands on valid breakouts") and the synthesizer turns
them into causal rules.

```bash
python3 -m knowledge.cli ingest                       # index books/ (idempotent)
python3 scripts/ingest_priority.py --max-minutes 20   # prioritised, resumable
python3 -m knowledge.cli mine --per-topic 6           # -> research/evidence/*.json
python3 -m knowledge.cli autobriefs --topics breakout trend mean_reversion \
  fvg candlestick inside_bar_breakout trend_pullback gap_continuation \
  prev_day_breakout momentum range_fade --max-briefs 120   # -> research/briefs/
python3 src/run_campaign.py --briefs research/briefs \
  --datasets h1 m15 --exit-modes full                 # all §7 exits, DEVELOPMENT only
python3 src/run_walkforward.py --shortlist 60 --mc 20 # §3 folds + one frozen holdout
python3 scripts/promote_campaign_winner.py            # legacy §11 MC + one frozen test
```

1. **Evidence packs** (`research/evidence/`): top cited passages per book/topic.
   Every passage carries `Title <file> ch.N p.N`.
2. **StrategyBrief** (`research/briefs/`): a JSON rule-tree over the causal DSL
   (`strategy_dsl.py`: SMA/EMA/RSI/ATR/Donchian/BB/MACD/ROC, Parabolic SAR,
   stochastic, Williams %R, ADX, session VWAP, supertrend, crossovers, FVG,
   candle patterns, prior-day levels, volume/trend/session filters). Each rule
   must cite a passage; `derived=true` marks synthesised (non-explicit) rules.
   `auto_briefs` maps topics to causal templates and varies parameters per book;
   `synth.brief_from_interpretation` is the agent-authored path (rejects any
   citation not present in the pack).
3. **Compile** (`compiler.py`): the brief becomes a named function in
   `src/generated_strategies.py`; code is AST-linted and registered. The signal
   cache key hashes `strategies.py` + `generated_strategies.py` +
   `strategy_dsl.py`, so new code invalidates stale signals.
4. **Campaign** (`run_campaign.py`): with `--exit-modes full` sweeps every §7
   exit mode (fixed / ATR / trailing / BE / BE→trail) x RR on the DEVELOPMENT slice
   of **H1 and M15**, applies the pre-declared rule (H1 Calmar primary; M15 gate:
   pnl>0 and >=20 trades; DD<=8%; >=20 trades; each direction >=20%), runs
   robustness (halves, 1.5-2x costs, bootstrap CI) and writes one dossier per
   brief + `leaderboard.csv` in `results/runs/<ts>_contract/`. It records
   `trial_count` and `test_rows_used: 0`.
5. **Walk-forward** (`src/run_walkforward.py`, the §3 protocol): compiles the
   unique book-derived rule trees, sweeps the full exit x RR grid, and evaluates
   every configuration on six chronological OOS folds (3-year signal context,
   1-year scored window). Eligibility: positive in >=4/6 H1 folds, worst-fold
   DD <= 8%, >=60 H1 trades, each direction >=20%, positive in >=4/6 M15 folds
   with >=60 M15 trades. The shortlist is ranked by H1 median fold Calmar, then
   by firm selection MC on pooled development daily PnL. The winner is frozen in
   `freeze_manifest.json` **before** the holdout is touched, then evaluated once
   on 2025-01-01 → 2026-10-30 under each firm rulebook. Resume a previous run
   with `--resume results/runs/<ts>_test_final` to reuse `folds.csv`.
6. **Promotion** (`scripts/promote_campaign_winner.py`, legacy, single winner):
   takes the campaign top 10 by DEVELOPMENT Calmar, runs the §11 firm selection MC
   on DEVELOPMENT, freezes a manifest, then
   `run_contract_pipeline.run_one_shot_test` performs the one and only
   HOLDOUT evaluation. No campaign ever ranks on HOLDOUT.

Generated strategies are causal by construction (all primitives look back, then
the signal is pre-shifted one bar) and are checked by the truncation tests.

### Corpus expansion (`books_2`)

`books_2/` is a superset of `books/`; ingestion dedupes by SHA-256. (The corpus
itself is not shipped in this public mirror.) The full
"new books -> briefs -> compile -> document -> walk-forward -> report" loop:

```bash
python3 scripts/ingest_new_books.py --max-minutes 60  # only new unique files
python3 scripts/build_new_briefs.py                   # agent-authored briefs
python3 scripts/compile_briefs.py                     # compile + prune registry
python3 scripts/document_strategies.py                # -> docs/STRATEGIES.md
python3 src/run_walkforward.py --workers 4            # folds -> MC -> holdout
python3 scripts/report_walkforward.py results/runs/<ts>_test_final
```

Every compiled strategy is documented in [`docs/STRATEGIES.md`](docs/STRATEGIES.md)
(name -> title -> direction -> premise -> book/page citation). The latest
books_2 result, including its caveats and disclosed holdout touches, is
[`docs/RESULTS_books2_20261205.md`](docs/RESULTS_books2_20261205.md).

## Tests

```bash
python3 -m pytest        # 340+ tests, fully offline
```

Covers: no-lookahead fills/stop-first/gap-through-stop, truncation causality
over every strategy (including generated DSL strategies) with negative controls,
DSL primitive causality, brief citation/provenance enforcement, compiler lint +
idempotency, campaign DEVELOPMENT-only guard + M15 gate, walk-forward fold
chronology/split guards, engine invariants (costs,
TP=R·SL, BE, fixed-$ stop, direction export), research/account kernel parity,
firm rulebooks, MC chain censoring, selection gating/norm/tie-breaks, ingestion
idempotency, retrieval citations, codegen lint, split/manifest hygiene.

## Honest caveats (AGENTS.md §11.8, §14, §16)

- **The original split was reversed and has been retired.** Learning (2026)
  came *after* test (2016–2025), so every old "out-of-sample" number was
  measured on data older than the data used to choose the configuration. Two
  consecutive one-shot TESTs failed under it (Schabacker `+5.9%` return /
  77.3% max DD; range-fade `−73.9%` / 103% max DD). AGENTS.md §3 now defines a
  chronological walk-forward: six OOS folds inside DEVELOPMENT 2016–2024, then
  a single frozen HOLDOUT on 2025-01-01 → 2026-10-30.
- Rulebook fields marked UNVERIFIED (daily-DD denominator, reset offset, refund
  timing, FundingPips funded leverage) use conservative defaults. No production
  account may start while they are unverified.
- Concurrency / scale-in (§15) is OFF (`max_pos=1`, `addon=none`).
- Commission is assumed 0.00 (UNVERIFIED).
- The selection MC is daily-granularity (per §11.3); intraday breach risk is
  covered only by the bar-level replay gate, not the MC.
- **The development selection MC is near-non-discriminative.** Development
  daily PnL is small relative to the 8% P1 target, so every finalist's pooled
  180-day MC payout lands around 0.1–0.2%: the MC stage cannot meaningfully
  separate them and the effective ranking is H1 median fold Calmar. This is
  logged in the gap register; it does not leak HOLDOUT, but it weakens the
  selection rule.
- **First walk-forward result (`20261204T153712Z_test_final`), one shot, no
  feedback.** Winner: `strategy_gen_5_6334429699007053934_momentum_0_8aee1bf6`,
  fixed $50 stop, RR 1.5 — positive in 6/6 H1 folds and 4/6 M15 folds.
  HOLDOUT (2025-01-01 → 2026-10-30): H1 **+38.2%**, 20.3% max DD, 438 trades,
  43.6% win rate; M15 +40.7%, 23.2% DD. Firm MC on the holdout window: payout
  48–52%, funded 61–66%, blown 59–74%, ≈$46–48/month among funded paths.
  **Not gate-clearing:** max DD is 2.5× the 8% guard, the blow rate is ~60%,
  and §16 parity has not been run.
- **Regime caveat on that result:** signal density is identical (78% of bars)
  in development and holdout, but trade count rises 11× because a fixed $50
  stop round-trips in ~1 day in the high-volatility 2025–26 regime versus ~12
  days in 2019–21. The strategy's edge is concentrated in one regime; the
  holdout window happens to be that regime.
- **Disclosed holdout touches:** `20261204T140909Z_test_final` (folds used a
  1-year signal window instead of the declared 3-year context) and
  `20261204T143504Z_test_final` (aborted before scoring) are invalid.
  `20261204T153712Z_test_final` is **invalidated** (`INVALIDATED.json`)
  because the books_2 corpus, six new DSL indicators and the `src`-node DSL
  fixes were post-holdout changes. The authoritative result is
  `20261205T034853Z_test_final`; because earlier touches were observed, treat
  its holdout as weakened evidence, not a pristine first look. Details in
  [`docs/RESULTS_books2_20261205.md`](docs/RESULTS_books2_20261205.md).
- Book-derived strategies are hypotheses, not evidence: `auto_briefs` maps
  topics to generic causal templates and marks them `derived=true`. A campaign
  leaderboard is a DEVELOPMENT-only screening surface; only a frozen single
  winner may receive the one HOLDOUT shot. Many variants raise
  multiple-testing risk — the `trial_count` is recorded in every manifest.
- Corpus coverage: after the `books_2` expansion the vector store holds
  **13,054 chunks** from `books/` + the new unique books. Ingestion is
  SHA-256-idempotent; encrypted and image-only PDFs are skipped and logged.


## Prop-Firm Ranking

A DEVELOPMENT-only ranking evaluates multiple prop-firm programs against the
frozen walk-forward winner, using the machine-readable presets in
`config/prop_firms/`. Each account is modelled under fixed risk and, only where
the firm explicitly permits it, a capped loss-recovery ladder (AGENTS §17
owner-authorised exception).

This is a screening surface, not a production or gate-clearing claim:
DEVELOPMENT results only, all execution costs included, and UNVERIFIED rulebook
fields use conservative defaults. The HOLDOUT one-shot evaluation is a separate
gated step. See [`docs/PROP_FIRM_RANKING.md`](docs/PROP_FIRM_RANKING.md) for the
method and metrics.
