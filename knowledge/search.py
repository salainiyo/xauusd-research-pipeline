"""Retrieval + strategy-pattern distillation.

Every result carries citations (book / chapter / page) so the agent can trace
a strategy idea back to the source — reporting honesty (AGENTS.md section 11.8).
"""

from __future__ import annotations

from .schema import Chunk, StrategyPattern
from .store import Embedder, VectorStore

TOPIC_QUERIES = {
    "breakout": "breakout entry rules stop placement false breakout confirmation",
    "reversal": "reversal pattern entry confirmation stop loss",
    "trend": "trend following moving average entry exit",
    "mean_reversion": "mean reversion overbought oversold entry exit",
    "fvg": "fair value gap imbalance entry confirmation",
    "risk": "position sizing risk per trade stop loss money management",
    "psychology": "trading discipline patience rules execution mistakes",
    "candlestick": "candlestick pattern signal confirmation",
    "support_resistance": "support resistance levels breakout retest",
    "volume": "volume confirmation breakout",
}


def search_books(store: VectorStore, embedder: Embedder, query: str, k: int = 8,
                 book: str | None = None, topic: str | None = None) -> list[Chunk]:
    emb = embedder.embed([query])[0]
    where = {"book": book} if book else None
    res = store.query(emb, k=max(k * 3, k) if topic else k, where=where)
    ids = res["ids"][0]
    docs = res["documents"][0]
    metas = res["metadatas"][0]
    dists = res["distances"][0]
    out: list[Chunk] = []
    for cid, text, meta, dist in zip(ids, docs, metas, dists):
        topics = [t.strip() for t in (meta.get("topics") or "").split(",") if t.strip()]
        if topic and topic not in topics and topic.lower() not in text.lower():
            continue
        out.append(Chunk(
            id=cid,
            book=meta.get("book", ""),
            title=meta.get("title", ""),
            author=meta.get("author", ""),
            chapter=meta.get("chapter", ""),
            page=(meta.get("page") if meta.get("page", -1) >= 0 else None),
            topics=topics,
            text=text,
            score=float(1.0 - dist),
        ))
        if len(out) >= k:
            break
    return out


def get_strategy_patterns(store: VectorStore, embedder: Embedder, topic: str,
                          k: int = 6) -> list[dict]:
    """Return the most relevant passages for a strategy topic, with a query
    hint for each canonical topic so the agent sees rule-level excerpts."""
    query = TOPIC_QUERIES.get(topic, topic)
    chunks = search_books(store, embedder, query, k=k)
    return [c.model_dump() for c in chunks]


def distill_patterns(topic: str, chunks: list[Chunk]) -> list[StrategyPattern]:
    """Group retrieved chunks into a draft pattern with citations.

    The rules themselves are written by the agent from these passages; this
    helper only assembles the citation bundle so nothing is invented.
    """
    cites = [
        f"{c.title} <{c.book}> ch.{c.chapter or '?'} p.{c.page if c.page else '?'}"
        for c in chunks
    ]
    return [StrategyPattern(
        name=f"{topic}_candidate",
        archetype=topic,
        summary=f"Pattern material retrieved for '{topic}' ({len(chunks)} passages).",
        entry_rules=[],
        exit_rules=[],
        filters=[],
        citations=cites,
    )]
