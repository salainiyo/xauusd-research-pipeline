"""Concept miner: turn the vector DB into deterministic evidence packs.

For every indexed book and every canonical topic we retrieve the most relevant
passages and store them with citation anchors. This is the raw material the
agent (or ``synth.auto_brief``) converts into a StrategyBrief — including books
that never state an explicit strategy, where we extract testable mechanisms.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import paths
from .search import TOPIC_QUERIES
from .store import Embedder, VectorStore


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")[:80] or "book"


def _squash(text: str) -> str:
    return re.sub(r"\s+", " ", str(text)).strip()


def citation(meta: dict) -> str:
    title = _squash(meta.get("title") or meta.get("book", "?"))
    ch = _squash(meta.get("chapter") or "?")
    page = meta.get("page", -1)
    p = page if page is not None and page >= 0 else "?"
    return f"{title} <{meta.get('book','')}> ch.{ch} p.{p}"


def mine_book(store: VectorStore, query_embs: dict[str, list[float]],
              book: str, per_topic: int = 5) -> dict:
    topics_out: dict[str, list[dict]] = {}
    seen: set[tuple] = set()
    total = 0
    for topic, emb in query_embs.items():
        res = store.query(emb, k=max(per_topic * 2, per_topic), where={"book": book})
        items = []
        for text, meta, dist in zip(
            res["documents"][0], res["metadatas"][0], res["distances"][0]
        ):
            key = (meta.get("chapter"), meta.get("page"), text[:120])
            if key in seen:
                continue
            seen.add(key)
            items.append({
                "text": text,
                "chapter": meta.get("chapter", ""),
                "page": meta.get("page", -1),
                "citation": citation(meta),
                "score": round(float(1.0 - dist), 4),
            })
            if len(items) >= per_topic:
                break
        if items:
            topics_out[topic] = items
            total += len(items)
    return {
        "book": book,
        "title": (topics_out.get("breakout") or [{}])[0].get("citation", book).split(" <")[0]
        if topics_out else book,
        "n_passages": total,
        "topics": topics_out,
    }


def mine(store: VectorStore, embedder: Embedder, books: list[str] | None = None,
         out_dir: Path | None = None, per_topic: int = 5,
         topics: dict[str, str] | None = None, verbose: bool = True) -> dict:
    """Mine evidence packs for each book. Returns a summary dict."""
    out_dir = Path(out_dir or paths.EVIDENCE)
    out_dir.mkdir(parents=True, exist_ok=True)
    topics = topics or TOPIC_QUERIES
    books = books if books is not None else store.books()
    query_embs = {t: embedder.embed([q])[0] for t, q in topics.items()}
    written = 0
    empty = 0
    for i, book in enumerate(books, start=1):
        pack = mine_book(store, query_embs, book, per_topic=per_topic)
        if pack["n_passages"] == 0:
            empty += 1
            continue
        path = out_dir / f"{_slug(book)}.json"
        path.write_text(json.dumps(pack, indent=2))
        written += 1
        if verbose:
            print(f"[{i}/{len(books)}] {pack['n_passages']:4d} passages  {book}",
                  flush=True)
    summary = {"books": len(books), "packs_written": written, "books_empty": empty,
               "out_dir": str(out_dir)}
    (out_dir / "_summary.json").write_text(json.dumps(summary, indent=2))
    return summary


def load_packs(directory: Path | None = None) -> list[dict]:
    directory = Path(directory or paths.EVIDENCE)
    return [json.loads(p.read_text()) for p in sorted(directory.glob("*.json"))
            if not p.name.startswith("_")]


def coverage(store: VectorStore) -> dict:
    counts = store.book_counts()
    return {
        "chunks": store.count(),
        "books_indexed": len(counts),
        "per_book": dict(sorted(counts.items(), key=lambda kv: -kv[1])),
    }
