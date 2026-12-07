"""Knowledge layer: vector database of trading books for strategy design."""

from .schema import BookMeta, Chunk, StrategyPattern, StrategySpec

__all__ = ["BookMeta", "Chunk", "StrategyPattern", "StrategySpec"]
