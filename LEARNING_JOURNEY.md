# Learning Journey Mapping

This repository is the applied artifact for the 15-phase curriculum tracked in
[`salainiyo/salainiyo`](https://github.com/salainiyo/salainiyo) and
[`engineering-mastery-journey`](https://github.com/salainiyo/engineering-mastery-journey).
It is the project that turns **Phase 10 (RAG engine)** from *Planned* into
*Covered*, while also strengthening **Phase 02** and **Phase 13**.

Statuses use the same vocabulary as the journey map: **Covered / Partial**.

| Phase | Curriculum objective | What this repository demonstrates | Evidence in code | Status |
| --- | --- | --- | --- | --- |
| **02** | Idempotent ETL & integrity guards | Market-data ingestion, normalisation and dedupe; content-addressed caches; causal (no-lookahead) audits that assert and abort. | `scripts/build_datasets.py`, `src/btcore.py` (`load_data`), `src/run_grid.py` (signal cache keyed by code + data hash), `tests/test_hygiene.py`, `tests/test_no_lookahead.py` | Covered |
| **04** | Automated verification / CI/CD | A large offline test suite covering causality, engine parity, firm rulebooks and selection guards; `pytest.ini` wired for CI. | `tests/` (21 modules), `pytest.ini` | Partial — suite is here; the GitHub Actions pipeline lives in the companion `public-trading-engine` repo |
| **10** | RAG engine: semantic retrieval with document embeddings | End-to-end ingestion → structure-aware chunks → local embeddings → vector search with citations → evidence packs → cited strategy briefs → compiled strategy code. | `knowledge/ingest.py`, `knowledge/store.py` (FastEmbed ONNX + Chroma), `knowledge/search.py`, `knowledge/miner.py`, `knowledge/brief.py`, `knowledge/synth.py`, `knowledge/compiler.py`, `knowledge/cli.py` | Covered |
| **13** | Agentic logic: autonomous tool use | The coding agent discovers the corpus through an MCP server, then uses cited evidence to author rule-trees that are compiled into causal, test-covered strategies. | `knowledge/mcp_server.py` (`search_books`, `get_strategy_patterns`, `library_stats`, `list_topics`), `knowledge/synth.py`, `src/strategy_dsl.py`, `src/generated_strategies.py` | Partial — tool-use and synthesis loop only, no autonomous multi-step planner |

## How the RAG loop maps to the phases

```text
books/ ──► ingest (Phase 02: idempotent, SHA-256) ──► chunks + embeddings
                                                         │
                              Phase 10: retrieval ◄──────┘
                                   │  cited passages
                                   ▼
                         evidence packs (miner)
                                   │
                                   ▼
                    agent (Phase 13, via MCP) ──► StrategyBrief rule-tree
                                   │
                                   ▼
                     compiler ──► generated causal strategy
                                   │
                                   ▼
              backtest pipeline ──► DEVELOPMENT-only screening
```

## Notes for reviewers

- The **book corpus and extracted-text evidence packs are not shipped** in this
  public mirror (size and copyright). The code is complete: point it at your own
  `books/` directory and run `python3 -m knowledge.cli ingest`.
- No result in this repository is a production or gate-clearing claim. Selection
  happens on the DEVELOPMENT slice; the single HOLDOUT evaluation is gated by a
  frozen manifest (`AGENTS.md` §3, §11, §16).
- The companion [`public-trading-engine`](https://github.com/salainiyo/public-trading-engine)
  covers the live single-strategy execution path; this repository covers
  research, retrieval and strategy generation.
