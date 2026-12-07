"""StrategyBrief: the intermediate artefact between book passages and code.

A brief is produced by the agent from mined evidence. It must cite the passages
that support each side of the trade (reporting honesty, AGENTS.md 11.8). Rules
are causal DSL trees evaluated by ``strategy_dsl``; nothing here invents a
source.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field, field_validator

SLMode = Literal["fixed", "atr", "trail", "partial_be", "be_trail"]
SL_MODE_TO_KERNEL = {
    "fixed": 0, "atr": 1, "trail": 2, "be_trail": 3, "partial_be": 4,
}


class StrategyBrief(BaseModel):
    name: str
    title: str = ""
    archetype: str = "generated_dsl"
    premise: str = ""
    edge_hypothesis: str = ""
    regime: str = ""
    timeframes: list[str] = Field(default_factory=lambda: ["h1", "m15"])
    direction: Literal["both", "long", "short"] = "both"

    entry_long: dict
    entry_short: dict
    filters: dict | None = None

    sl_mode: SLMode = "atr"
    sl_value: float = 2.0
    trail_mult: float = 0.0
    partial_r: float = 0.0
    rr: float = 2.0
    risk_cash: float = 50.0

    citations: list[str] = Field(default_factory=list)
    rule_citations: dict[str, list[int]] = Field(default_factory=dict)
    derived: bool = True
    source_book: str = ""
    notes: str = ""

    @field_validator("name")
    @classmethod
    def _name_ok(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("name must be non-empty")
        return v.strip()

    @field_validator("citations")
    @classmethod
    def _has_citations(cls, v: list[str]) -> list[str]:
        if not v:
            raise ValueError("a brief must cite at least one source passage")
        return v

    def model_post_init(self, __context) -> None:
        from strategy_dsl import validate_tree

        validate_tree(self.entry_long)
        validate_tree(self.entry_short)
        if self.filters is not None:
            validate_tree(self.filters)
        for side in ("entry_long", "entry_short"):
            idxs = self.rule_citations.get(side)
            if not idxs:
                raise ValueError(f"rule_citations missing citations for {side!r}")
            for i in idxs:
                if i < 0 or i >= len(self.citations):
                    raise ValueError(f"rule_citations[{side}] index {i} out of range")
        if self.direction == "long" and self.entry_short not in ({"const": 0},):
            # allowed but flagged: a long-only brief should neutralise shorts
            pass

    def kernel_sl_mode(self) -> int:
        return SL_MODE_TO_KERNEL[self.sl_mode]

    def fingerprint(self) -> str:
        payload = {
            "entry_long": self.entry_long,
            "entry_short": self.entry_short,
            "filters": self.filters,
            "direction": self.direction,
            "sl_mode": self.sl_mode,
            "sl_value": self.sl_value,
            "trail_mult": self.trail_mult,
            "partial_r": self.partial_r,
            "rr": self.rr,
        }
        return hashlib.sha256(
            json.dumps(payload, sort_keys=True, default=str).encode()
        ).hexdigest()[:12]

    def rule_text(self) -> str:
        from strategy_dsl import describe

        long_d = describe(self.entry_long)
        short_d = describe(self.entry_short)
        filt = f"; filter={describe(self.filters)}" if self.filters else ""
        return f"LONG: {long_d} | SHORT: {short_d}{filt}"


def load_brief(path: Path) -> StrategyBrief:
    return StrategyBrief(**json.loads(Path(path).read_text()))


def save_brief(brief: StrategyBrief, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(brief.model_dump(), indent=2))
    return path


def load_briefs(directory: Path) -> list[StrategyBrief]:
    out = []
    for p in sorted(Path(directory).glob("*.json")):
        out.append(load_brief(p))
    return out
