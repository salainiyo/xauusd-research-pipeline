"""MCP server exposing the trading-book vector DB to the coding agent.

Tools:
  search_books(query, k, book?, topic?) -> passages with citations
  get_strategy_patterns(topic, k?)     -> canonical-topic passages
  library_stats()                      -> chunk/book counts
  list_topics()                        -> available canonical topics

Run:  python3 knowledge/mcp_server.py        (stdio transport)

Requires `pip install mcp` plus fastembed + chromadb (see requirements.txt).
"""

from __future__ import annotations

import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT))
sys.path.insert(0, str(_ROOT / "src"))

import paths  # noqa: E402
from knowledge.search import TOPIC_QUERIES, get_strategy_patterns, search_books  # noqa: E402

_STORE = None
_EMB = None


def _backend():
    global _STORE, _EMB
    if _STORE is None:
        from knowledge.store import ChromaStore, FastEmbedder

        _STORE = ChromaStore()
        _EMB = FastEmbedder()
    return _STORE, _EMB


def tool_search_books(query: str, k: int = 8, book: str | None = None,
                      topic: str | None = None) -> list[dict]:
    store, emb = _backend()
    return [c.model_dump() for c in search_books(store, emb, query, k, book, topic)]


def tool_get_strategy_patterns(topic: str, k: int = 6) -> list[dict]:
    store, emb = _backend()
    return get_strategy_patterns(store, emb, topic, k)


def tool_library_stats() -> dict:
    store, _ = _backend()
    return {"chunks": store.count(), "books_dir": str(paths.BOOKS)}


def tool_list_topics() -> list[str]:
    return sorted(TOPIC_QUERIES)


def main() -> int:
    try:
        from mcp.server.fastmcp import FastMCP
    except ImportError:
        print(
            "The 'mcp' package is not installed. Run:\n"
            "  pip install mcp chromadb fastembed pymupdf",
            file=sys.stderr,
        )
        return 2

    mcp = FastMCP("trading-books")

    @mcp.tool()
    def search_books_tool(query: str, k: int = 8, book: str | None = None,
                          topic: str | None = None) -> list[dict]:
        """Search the trading-book corpus. Returns passages with citations."""
        return tool_search_books(query, k, book, topic)

    @mcp.tool()
    def get_strategy_patterns_tool(topic: str, k: int = 6) -> list[dict]:
        """Retrieve passages for a canonical strategy topic."""
        return tool_get_strategy_patterns(topic, k)

    @mcp.tool()
    def library_stats_tool() -> dict:
        """Counts of indexed chunks and the books directory."""
        return tool_library_stats()

    @mcp.tool()
    def list_topics_tool() -> list[str]:
        """Canonical topics available for get_strategy_patterns."""
        return tool_list_topics()

    mcp.run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
