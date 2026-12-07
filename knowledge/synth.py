"""Synthesise StrategyBriefs from evidence packs.

Two paths:

* ``auto_brief`` — deterministic: maps a canonical topic to a causal rule
  template and attaches the pack's citations. This lets the whole library be
  processed without an external LLM while still being *derived from* the
  passages (rules are generic mechanisms, marked ``derived=True``).
* ``brief_from_interpretation`` — the agent supplies the rule trees and the
  citation strings; every citation must exist in the pack, so sources cannot be
  invented.

Both paths validate through ``StrategyBrief`` (DSL + citation checks).
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import paths
from .brief import StrategyBrief, save_brief

TOPIC_DESCRIPTIONS = {
    "breakout": "Range/level breakout with volume expansion and failed-breakout avoidance.",
    "trend": "Trade with the dominant trend using moving-average structure.",
    "mean_reversion": "Fade short-term extremes only in the direction of the larger trend.",
    "fvg": "Breakout aligned with an unmitigated fair-value gap / imbalance.",
    "candlestick": "Candlestick reversal/continuation signal filtered by trend.",
    "support_resistance": "Trade breaks of prior support/resistance levels.",
    "volume": "Require volume confirmation before accepting a breakout.",
    "reversal": "Fade exhaustion at an extreme with a reversal candle.",
    "inside_bar_breakout": "Enter when a prior inside bar breaks (compression -> expansion).",
    "trend_pullback": "Buy pullbacks to a fast average inside a larger uptrend.",
    "gap_continuation": "Trade in the direction of a gap that continues.",
    "prev_day_breakout": "Break of the prior session high/low.",
    "momentum": "Follow positive/negative rate-of-change with trend alignment.",
    "range_fade": "Fade band extremes when short-term RSI is stretched.",
}

# Causal rule templates (all evaluated on data <= t, pre-shifted by the engine).
TEMPLATES: dict[str, dict] = {
    "breakout": {
        "long": {"op": "and", "args": [
            {"op": "gt", "a": {"src": "close"}, "b": {"op": "ind", "name": "donchian_high", "n": 20}},
            {"op": "volume_confirm", "n": 20, "mult": 1.2},
        ]},
        "short": {"op": "lt", "a": {"src": "close"}, "b": {"op": "ind", "name": "donchian_low", "n": 20}},
    },
    "trend": {
        "long": {"op": "and", "args": [
            {"op": "gt", "a": {"src": "close"}, "b": {"op": "ind", "name": "ema", "n": 50}},
            {"op": "gt", "a": {"src": "close"}, "b": {"op": "ind", "name": "ema", "n": 200}},
        ]},
        "short": {"op": "and", "args": [
            {"op": "lt", "a": {"src": "close"}, "b": {"op": "ind", "name": "ema", "n": 50}},
            {"op": "lt", "a": {"src": "close"}, "b": {"op": "ind", "name": "ema", "n": 200}},
        ]},
    },
    "mean_reversion": {
        "long": {"op": "and", "args": [
            {"op": "lt", "a": {"op": "ind", "name": "rsi", "n": 2}, "b": {"const": 10}},
            {"op": "gt", "a": {"src": "close"}, "b": {"op": "ind", "name": "ema", "n": 200}},
        ]},
        "short": {"op": "and", "args": [
            {"op": "gt", "a": {"op": "ind", "name": "rsi", "n": 2}, "b": {"const": 90}},
            {"op": "lt", "a": {"src": "close"}, "b": {"op": "ind", "name": "ema", "n": 200}},
        ]},
    },
    "fvg": {
        "long": {"op": "and", "args": [
            {"op": "gt", "a": {"src": "close"}, "b": {"op": "ind", "name": "donchian_high", "n": 20}},
            {"op": "fvg", "dir": 1},
        ]},
        "short": {"op": "and", "args": [
            {"op": "lt", "a": {"src": "close"}, "b": {"op": "ind", "name": "donchian_low", "n": 20}},
            {"op": "fvg", "dir": -1},
        ]},
    },
    "candlestick": {
        "long": {"op": "and", "args": [
            {"op": "candle", "pattern": "engulfing", "dir": 1},
            {"op": "trend", "dir": 1, "n": 200},
        ]},
        "short": {"op": "and", "args": [
            {"op": "candle", "pattern": "engulfing", "dir": -1},
            {"op": "trend", "dir": -1, "n": 200},
        ]},
    },
    "support_resistance": {
        "long": {"op": "gt", "a": {"src": "close"}, "b": {"op": "ind", "name": "donchian_high", "n": 10}},
        "short": {"op": "lt", "a": {"src": "close"}, "b": {"op": "ind", "name": "donchian_low", "n": 10}},
    },
    "volume": {
        "long": {"op": "and", "args": [
            {"op": "gt", "a": {"src": "close"}, "b": {"op": "ind", "name": "donchian_high", "n": 20}},
            {"op": "volume_confirm", "n": 20, "mult": 1.5},
        ]},
        "short": {"op": "and", "args": [
            {"op": "lt", "a": {"src": "close"}, "b": {"op": "ind", "name": "donchian_low", "n": 20}},
            {"op": "volume_confirm", "n": 20, "mult": 1.5},
        ]},
    },
    "reversal": {
        "long": {"op": "and", "args": [
            {"op": "lt", "a": {"op": "ind", "name": "rsi", "n": 14}, "b": {"const": 25}},
            {"op": "candle", "pattern": "pin", "dir": 1},
        ]},
        "short": {"op": "and", "args": [
            {"op": "gt", "a": {"op": "ind", "name": "rsi", "n": 14}, "b": {"const": 75}},
            {"op": "candle", "pattern": "pin", "dir": -1},
        ]},
    },
    "inside_bar_breakout": {
        "long": {"op": "and", "args": [
            {"op": "lag", "n": 1, "a": {"op": "candle", "pattern": "inside"}},
            {"op": "gt", "a": {"src": "close"},
             "b": {"op": "lag", "n": 1, "a": {"src": "high"}}},
        ]},
        "short": {"op": "and", "args": [
            {"op": "lag", "n": 1, "a": {"op": "candle", "pattern": "inside"}},
            {"op": "lt", "a": {"src": "close"},
             "b": {"op": "lag", "n": 1, "a": {"src": "low"}}},
        ]},
    },
    "trend_pullback": {
        "long": {"op": "and", "args": [
            {"op": "gt", "a": {"src": "close"}, "b": {"op": "ind", "name": "ema", "n": 200}},
            {"op": "lte", "a": {"src": "low"}, "b": {"op": "ind", "name": "ema", "n": 20}},
            {"op": "gt", "a": {"src": "close"}, "b": {"src": "open"}},
        ]},
        "short": {"op": "and", "args": [
            {"op": "lt", "a": {"src": "close"}, "b": {"op": "ind", "name": "ema", "n": 200}},
            {"op": "gte", "a": {"src": "high"}, "b": {"op": "ind", "name": "ema", "n": 20}},
            {"op": "lt", "a": {"src": "close"}, "b": {"src": "open"}},
        ]},
    },
    "gap_continuation": {
        "long": {"op": "and", "args": [
            {"op": "gt", "a": {"src": "open"},
             "b": {"op": "mul", "a": {"op": "lag", "n": 1, "a": {"src": "close"}},
                   "b": {"const": 1.002}}},
            {"op": "gt", "a": {"src": "close"}, "b": {"src": "open"}},
            {"op": "gt", "a": {"src": "close"},
             "b": {"op": "lag", "n": 1, "a": {"src": "high"}}},
        ]},
        "short": {"op": "and", "args": [
            {"op": "lt", "a": {"src": "open"},
             "b": {"op": "mul", "a": {"op": "lag", "n": 1, "a": {"src": "close"}},
                   "b": {"const": 0.998}}},
            {"op": "lt", "a": {"src": "close"}, "b": {"src": "open"}},
            {"op": "lt", "a": {"src": "close"},
             "b": {"op": "lag", "n": 1, "a": {"src": "low"}}},
        ]},
    },
    "prev_day_breakout": {
        "long": {"op": "and", "args": [
            {"op": "gt", "a": {"src": "close"}, "b": {"op": "prev_day_high"}},
            {"op": "gt", "a": {"src": "close"}, "b": {"src": "open"}},
        ]},
        "short": {"op": "and", "args": [
            {"op": "lt", "a": {"src": "close"}, "b": {"op": "prev_day_low"}},
            {"op": "lt", "a": {"src": "close"}, "b": {"src": "open"}},
        ]},
    },
    "momentum": {
        "long": {"op": "and", "args": [
            {"op": "gt", "a": {"op": "ind", "name": "roc", "n": 10}, "b": {"const": 0}},
            {"op": "gt", "a": {"src": "close"}, "b": {"op": "ind", "name": "ema", "n": 50}},
        ]},
        "short": {"op": "and", "args": [
            {"op": "lt", "a": {"op": "ind", "name": "roc", "n": 10}, "b": {"const": 0}},
            {"op": "lt", "a": {"src": "close"}, "b": {"op": "ind", "name": "ema", "n": 50}},
        ]},
    },
    "range_fade": {
        "long": {"op": "and", "args": [
            {"op": "lt", "a": {"src": "close"},
             "b": {"op": "ind", "name": "bb_lower", "n": 20, "k": 2.0}},
            {"op": "lt", "a": {"op": "ind", "name": "rsi", "n": 2}, "b": {"const": 10}},
        ]},
        "short": {"op": "and", "args": [
            {"op": "gt", "a": {"src": "close"},
             "b": {"op": "ind", "name": "bb_upper", "n": 20, "k": 2.0}},
            {"op": "gt", "a": {"op": "ind", "name": "rsi", "n": 2}, "b": {"const": 90}},
        ]},
    },
}


# Deterministic parameter bundles: books map to different variants so the
# corpus produces a diverse (not identical) population of strategies.
PARAM_VARIANTS = [
    {"n_dc": 10, "n_fast": 20, "n_slow": 200, "rsi_n": 2,
     "lo": 10.0, "hi": 90.0, "vol_mult": 1.2, "sl_value": 1.5, "rr": 2.0},
    {"n_dc": 20, "n_fast": 50, "n_slow": 200, "rsi_n": 2,
     "lo": 10.0, "hi": 90.0, "vol_mult": 1.5, "sl_value": 2.0, "rr": 2.0},
    {"n_dc": 30, "n_fast": 34, "n_slow": 100, "rsi_n": 3,
     "lo": 15.0, "hi": 85.0, "vol_mult": 1.3, "sl_value": 2.5, "rr": 3.0},
    {"n_dc": 55, "n_fast": 21, "n_slow": 200, "rsi_n": 2,
     "lo": 5.0, "hi": 95.0, "vol_mult": 1.8, "sl_value": 2.0, "rr": 1.5},
    {"n_dc": 40, "n_fast": 15, "n_slow": 150, "rsi_n": 2,
     "lo": 12.0, "hi": 88.0, "vol_mult": 1.4, "sl_value": 3.0, "rr": 4.0},
    {"n_dc": 15, "n_fast": 30, "n_slow": 250, "rsi_n": 4,
     "lo": 20.0, "hi": 80.0, "vol_mult": 1.1, "sl_value": 1.5, "rr": 1.5},
    {"n_dc": 25, "n_fast": 10, "n_slow": 100, "rsi_n": 2,
     "lo": 10.0, "hi": 90.0, "vol_mult": 1.6, "sl_value": 2.5, "rr": 5.0},
    {"n_dc": 12, "n_fast": 40, "n_slow": 200, "rsi_n": 3,
     "lo": 10.0, "hi": 90.0, "vol_mult": 1.25, "sl_value": 2.0, "rr": 6.0},
]


def _pick_params(pack: dict, seq: int) -> dict:
    seed = f"{pack.get('book','')}|{seq}".encode()
    idx = hashlib.md5(seed).digest()[0] % len(PARAM_VARIANTS)
    return dict(PARAM_VARIANTS[idx])


def _apply_params(node, p: dict):
    if not isinstance(node, dict):
        return node
    if "const" in node:
        v = float(node["const"])
        if v in (10.0, 25.0):
            return {"const": p["lo"]}
        if v in (90.0, 75.0):
            return {"const": p["hi"]}
        return node
    if node.get("op") == "ind":
        n = node.get("n")
        out = dict(node)
        if node["name"] in ("donchian_high", "donchian_low"):
            out["n"] = p["n_dc"]
        elif node["name"] == "ema":
            out["n"] = p["n_slow"] if (n or 0) >= 100 else p["n_fast"]
        elif node["name"] == "rsi":
            out["n"] = p["rsi_n"]
        elif node["name"] == "macd":
            out["fast"] = max(5, p["n_fast"] // 2)
            out["slow"] = p["n_slow"] // 4
        elif node["name"] == "macd_signal":
            out["signal"] = 9
        return out
    if node.get("op") == "volume_confirm":
        return {**node, "mult": p["vol_mult"]}
    if "args" in node:
        return {**node, "args": [_apply_params(a, p) for a in node["args"]]}
    if "a" in node and "b" in node:
        return {**node, "a": _apply_params(node["a"], p),
                "b": _apply_params(node["b"], p)}
    if "a" in node:
        return {**node, "a": _apply_params(node["a"], p)}
    return node


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")[:50] or "brief"


def _topic_passages(pack: dict, topic: str, limit: int = 3) -> list[dict]:
    passages = pack.get("topics", {}).get(topic, [])
    if not passages:
        passages = [p for items in pack.get("topics", {}).values() for p in items]
    passages = sorted(passages, key=lambda p: -p.get("score", 0.0))
    return passages[:limit]


def auto_brief(pack: dict, topic: str, seq: int = 0) -> StrategyBrief | None:
    tpl = TEMPLATES.get(topic)
    if tpl is None:
        return None
    passages = _topic_passages(pack, topic)
    if not passages:
        return None
    cites = [p["citation"] for p in passages]
    title = pack.get("title") or pack.get("book", "book")
    p = _pick_params(pack, seq)
    long_tree = _apply_params(tpl["long"], p)
    short_tree = _apply_params(tpl["short"], p)
    name = f"{title[:40]} {topic} {seq}"
    return StrategyBrief(
        name=name,
        title=f"{title[:60]} — {topic}",
        premise=TOPIC_DESCRIPTIONS.get(topic, topic),
        edge_hypothesis=(
            f"Passages on '{topic}' describe a repeatable behaviour; the rule "
            f"template tests it on XAUUSD."
        ),
        regime=topic,
        direction="both",
        entry_long=long_tree,
        entry_short=short_tree,
        sl_mode="atr",
        sl_value=p["sl_value"],
        rr=p["rr"],
        citations=cites,
        rule_citations={"entry_long": list(range(len(cites))),
                        "entry_short": list(range(len(cites)))},
        derived=True,
        source_book=pack.get("book", ""),
        notes=f"auto variant {p}",
    )


def auto_briefs(packs: list[dict], topics: list[str] | None = None,
                per_topic: int = 1, max_briefs: int | None = None,
                min_passages: int = 1) -> list[StrategyBrief]:
    topics = topics or list(TEMPLATES)
    out: list[StrategyBrief] = []
    seen: set[str] = set()
    packs = sorted(packs, key=lambda p: -p.get("n_passages", 0))
    for pack in packs:
        if pack.get("n_passages", 0) < min_passages:
            continue
        for topic in topics:
            for seq in range(per_topic):
                b = auto_brief(pack, topic, seq)
                if b is None:
                    continue
                fp = b.fingerprint()
                if fp in seen:
                    continue
                seen.add(fp)
                out.append(b)
                if max_briefs and len(out) >= max_briefs:
                    return out
    return out


def brief_from_interpretation(pack: dict, interp: dict) -> StrategyBrief:
    """Agent-authored brief. Every citation must exist in the pack."""
    valid = {p["citation"] for items in pack.get("topics", {}).values() for p in items}
    cites = list(interp.get("citations", []))
    bad = [c for c in cites if c not in valid]
    if bad:
        raise ValueError(f"citations not found in evidence pack: {bad[:3]}")
    if not cites:
        raise ValueError("interpretation must carry at least one pack citation")
    rc = interp.get("rule_citations") or {"entry_long": [0], "entry_short": [0]}
    payload = dict(interp)
    payload["citations"] = cites
    payload["rule_citations"] = rc
    payload.setdefault("source_book", pack.get("book", ""))
    payload.setdefault("derived", True)
    return StrategyBrief(**payload)


def save_briefs(briefs: list[StrategyBrief], out_dir: Path | None = None) -> list[Path]:
    out_dir = Path(out_dir or paths.BRIEFS)
    out_dir.mkdir(parents=True, exist_ok=True)
    paths_out = []
    for b in briefs:
        p = out_dir / f"{_slug(b.name)}_{b.fingerprint()[:8]}.json"
        paths_out.append(save_brief(b, p))
    return paths_out


def template_help() -> dict:
    return {"topics": sorted(TEMPLATES), "descriptions": TOPIC_DESCRIPTIONS,
            "example": TEMPLATES["breakout"]}
