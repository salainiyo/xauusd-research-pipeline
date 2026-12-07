"""MCP server contract tests (no mcp install required)."""

from __future__ import annotations

import knowledge.mcp_server as srv


def test_list_topics_available():
    topics = srv.tool_list_topics()
    assert "breakout" in topics and "risk" in topics


def test_main_without_mcp_package_returns_helpful_code():
    # mcp is not part of the offline test environment; main() must fail cleanly.
    try:
        import mcp  # noqa: F401
        has_mcp = True
    except ImportError:
        has_mcp = False
    if not has_mcp:
        assert srv.main() == 2
