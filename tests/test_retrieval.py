"""Retrieval tests: relevance, citations, topic filtering (offline)."""

from __future__ import annotations

import yaml

from knowledge.ingest import ingest_library
from knowledge.search import get_strategy_patterns, search_books
from knowledge.store import FakeEmbedder, InMemoryStore

DOCS = {
    "breakout.txt": "A breakout above resistance signals a long entry. "
                    "Confirm with volume and place the stop below the range low.",
    "reversal.txt": "A reversal is confirmed by a bullish engulfing candle at "
                    "support. Enter on the close and risk below the swing low.",
    "sizing.txt": "Position sizing caps risk per trade. Never risk more than one "
                  "percent of equity. Compute the stop distance first.",
    "psychology.txt": "Discipline and patience are the trader's edge. Follow the "
                      "plan and accept losses without revenge trading.",
}


def _build(tmp_path):
    books = tmp_path / "books"
    books.mkdir()
    for name, text in DOCS.items():
        (books / name).write_text(text * 5)
    (books / "MANIFEST.yaml").write_text(yaml.safe_dump({"books": [
        {"file": "breakout.txt", "title": "Breakout Methods", "topics": ["breakout"]},
        {"file": "reversal.txt", "title": "Reversal Methods", "topics": ["reversal"]},
        {"file": "sizing.txt", "title": "Risk Management", "topics": ["risk"]},
        {"file": "psychology.txt", "title": "Trading Mind", "topics": ["psychology"]},
    ]}))
    store, emb = InMemoryStore(), FakeEmbedder()
    ingest_library(books, store, emb, verbose=False)
    return store, emb


def test_relevant_document_ranks_first(tmp_path):
    store, emb = _build(tmp_path)
    results = search_books(store, emb, "breakout resistance entry", k=4)
    assert results
    assert results[0].book == "breakout.txt"


def test_citations_present(tmp_path):
    store, emb = _build(tmp_path)
    r = search_books(store, emb, "position sizing risk", k=1)[0]
    assert r.title and r.book
    assert r.page is None or isinstance(r.page, int)


def test_topic_filter(tmp_path):
    store, emb = _build(tmp_path)
    results = search_books(store, emb, "the stop", k=8, topic="risk")
    assert results
    assert all("risk" in r.topics or "risk" in r.text.lower() for r in results)


def test_get_strategy_patterns(tmp_path):
    store, emb = _build(tmp_path)
    pats = get_strategy_patterns(store, emb, "risk", k=3)
    assert 0 < len(pats) <= 3
    assert all("text" in p and "book" in p for p in pats)
