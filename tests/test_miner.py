"""Concept-miner tests (offline: in-memory store + fake embedder)."""

from __future__ import annotations

from knowledge.miner import citation, coverage, mine_book
from knowledge.store import FakeEmbedder, InMemoryStore


def _store():
    s = InMemoryStore()
    emb = FakeEmbedder()
    docs = [
        "A breakout is confirmed when volume expands above its average.",
        "Place the stop below the swing low of the flag.",
        "Trade with the trend; never short above a rising 200-period average.",
    ]
    ids = [f"b:1:{i}" for i in range(len(docs))]
    metas = [{"book": "b.pdf", "title": "Book B", "author": "X",
              "chapter": "ch1", "page": i + 1, "topics": "breakout, volume"}
             for i in range(len(docs))]
    s.add(ids, emb.embed(docs), docs, metas)
    return s, emb, docs


def test_citation_format():
    assert citation({"title": "T", "book": "b.pdf", "chapter": "c", "page": 3}) == \
        "T <b.pdf> ch.c p.3"
    assert citation({"book": "b.pdf", "page": -1}) == "b.pdf <b.pdf> ch.? p.?"


def test_mine_book_returns_cited_passages():
    store, emb, _ = _store()
    q = emb.embed(["breakout volume"])[0]
    pack = mine_book(store, {"breakout": q}, "b.pdf", per_topic=2)
    assert pack["book"] == "b.pdf"
    assert pack["n_passages"] >= 1
    p = pack["topics"]["breakout"][0]
    assert p["citation"].startswith("Book B <b.pdf>")
    assert p["text"]


def test_coverage_counts():
    store, _, _ = _store()
    cov = coverage(store)
    assert cov["chunks"] == 3
    assert cov["books_indexed"] == 1
    assert cov["per_book"]["b.pdf"] == 3
