"""Data models bridging book knowledge and the backtest contract."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

SLMode = Literal["fixed", "atr", "trail", "partial_be", "be_trail"]

SL_MODE_TO_KERNEL = {
    "fixed": 0,
    "atr": 1,
    "trail": 2,
    "be_trail": 3,
    "partial_be": 4,
}


class BookMeta(BaseModel):
    file: str
    title: str
    author: str = ""
    year: int | None = None
    topics: list[str] = Field(default_factory=list)
    sha256: str = ""


class Chunk(BaseModel):
    id: str
    book: str
    title: str
    author: str = ""
    chapter: str = ""
    page: int | None = None
    topics: list[str] = Field(default_factory=list)
    text: str
    score: float = 0.0


class StrategyPattern(BaseModel):
    """A distilled, causal strategy idea extracted from the corpus.

    Every pattern must cite the passages it came from (reporting honesty,
    AGENTS.md section 11.8).
    """

    name: str
    archetype: str
    summary: str
    entry_rules: list[str]
    exit_rules: list[str] = Field(default_factory=list)
    filters: list[str] = Field(default_factory=list)
    citations: list[str] = Field(default_factory=list)


class StrategySpec(BaseModel):
    """A complete, sweepable configuration derived from a pattern."""

    name: str
    archetype: str = "donchian_breakout"
    params: dict = Field(default_factory=dict)
    sl_mode: SLMode = "atr"
    sl_value: float = 2.0
    trail_mult: float = 0.0
    partial_r: float = 0.0
    rr: float = 2.0
    filter_trend: bool = False
    filter_fvg: bool = False
    max_pos: int = 1
    addon: str = "none"
    citations: list[str] = Field(default_factory=list)
    notes: str = ""

    def sl_mode_int(self) -> int:
        return SL_MODE_TO_KERNEL[self.sl_mode]

    def registry_name(self) -> str:
        """Map spec -> an existing causal strategy in strategies.REGISTRY.

        Filter on/off must map to an explicit function name (section 8).
        """
        base = {
            "donchian_breakout": "strategy_02_donchian_breakout",
            "rsi2_meanrev": "strategy_03_rsi2_meanrev",
            "supertrend": "strategy_09_supertrend_flip",
        }.get(self.archetype)
        if base is None:
            raise ValueError(f"unknown archetype: {self.archetype}")
        if not self.filter_trend and not self.filter_fvg:
            return base
        stem = base.split("_")[1]
        mapping = {
            ("02", True, False): "strategy_02b_donchian_trend",
            ("02", False, True): "strategy_02c_donchian_fvg",
            ("02", True, True): "strategy_02d_donchian_trend_fvg",
            ("03", True, False): "strategy_03b_rsi2_trend",
            ("03", False, True): "strategy_03c_rsi2_fvg",
            ("03", True, True): "strategy_03d_rsi2_trend_fvg",
            ("09", True, False): "strategy_09b_supertrend_trend",
            ("09", False, True): "strategy_09c_supertrend_fvg",
            ("09", True, True): "strategy_09d_supertrend_trend_fvg",
        }
        key = (stem, self.filter_trend, self.filter_fvg)
        if key not in mapping:
            raise ValueError(f"no filter variant for {self.archetype}")
        return mapping[key]

    def to_sweep_row(self) -> dict:
        return {
            "strategy": self.registry_name(),
            "sl_mode": self.sl_mode_int(),
            "sl_value": self.sl_value,
            "trail_mult": self.trail_mult,
            "partial_r": self.partial_r,
            "tp_r": self.rr,
        }
