"""Ingestion tests: parsing, chunking, metadata, idempotency (offline)."""

from __future__ import annotations

from pathlib import Path

import yaml

from knowledge.ingest import chunk_segments, ingest_library, Segment
from knowledge.store import FakeEmbedder, InMemoryStore


BOOK_TEXT = """Chapter 1

Trend following is a robust approach. A breakout above a twenty day high can
signal a long entry, with a stop below the recent swing low.

Chapter 2

Mean reversion strategies buy oversold conditions. RSI below ten is a classic
short term entry. Position sizing must cap risk per trade at one percent.

Chapter 3

Fair value gaps occur when price leaves an imbalance. Confirm the gap before
entering and never risk more than your plan allows.
"""


def test_chunking_produces_overlap_and_no_empty(tmp_path):
    segs = [Segment(chapter="", page=1, text=BOOK_TEXT * 20)]
    chunks = chunk_segments(segs, chunk_chars=500, overlap_chars=80)
    assert len(chunks) > 1
    assert all(c["text"].strip() for c in chunks)
    assert all(len(c["text"]) <= 600 for c in chunks)


def test_ingest_metadata_and_idempotency(tmp_path):
    books = tmp_path / "books"
    books.mkdir()
    (books / "trend_book.txt").write_text(BOOK_TEXT)
    (books / "MANIFEST.yaml").write_text(yaml.safe_dump({"books": [{
        "file": "trend_book.txt", "title": "Trend Book", "author": "A. Trader",
        "topics": ["breakout", "risk"],
    }]}))
    store = InMemoryStore()
    emb = FakeEmbedder()
    stats1 = ingest_library(books, store, emb, verbose=False)
    assert stats1["books_indexed"] == 1
    assert stats1["chunks_added"] > 0
    count_after_first = store.count()
    # metadata includes title/author/topics and sha
    meta = store.query(emb.embed(["breakout"])[0], k=count_after_first)["metadatas"][0]
    assert any(m["title"] == "Trend Book" for m in meta)
    assert all(m["sha256"] for m in meta)
    # second pass is a no-op
    stats2 = ingest_library(books, store, emb, verbose=False)
    assert stats2["books_indexed"] == 0
    assert stats2["books_skipped"] == 1
    assert store.count() == count_after_first


def test_unsupported_files_skipped(tmp_path):
    books = tmp_path / "books"
    books.mkdir()
    (books / "video.mp4").write_bytes(b"\x00\x01")
    (books / "notes.xlsx").write_bytes(b"PK\x03\x04")
    (books / "chapter.txt").write_text("Some causal trend rules here.")
    store, emb = InMemoryStore(), FakeEmbedder()
    stats = ingest_library(books, store, emb, verbose=False)
    assert stats["files_found"] == 1
    assert stats["books_indexed"] == 1
