"""Authoritative temporal splits (AGENTS.md section 3, superseding the old
2026-LEARNING / 2016-2025-TEST reversal).

Design:
  * DEVELOPMENT 2016-01-03 -> 2024-12-31: six sequential out-of-sample folds
    (rolling 3-year context, 1-year test). Selection/validation only here.
  * HOLDOUT 2025-01-01 -> 2026-10-31 (exclusive): untouched until a manifest is
    frozen; then exactly one evaluation.
  * FORWARD 2026-10-31 -> : sealed parity data, downloaded after the freeze and
    never used for any decision (AGENTS.md section 16 L2).

All bounds are UTC. End bounds are exclusive.
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

DEVELOPMENT_START = "2016-01-03"
DEVELOPMENT_END = "2025-01-01"      # exclusive
HOLDOUT_START = "2025-01-01"
HOLDOUT_END = "2026-10-31"          # exclusive (last available bar 2026-10-30)
FORWARD_START = "2026-10-31"

WARMUP_BARS = 300                   # dropped at the start of every test window
EMBARGO_BARS = 20                   # unused by fixed-hypothesis folds; reserved


@dataclass(frozen=True)
class Fold:
    name: str
    context_start: str
    context_end: str
    test_start: str
    test_end: str


# Rolling 3-year context, 1-year out-of-sample test, all inside DEVELOPMENT.
FOLDS = (
    Fold("f2019", "2016-01-03", "2019-01-01", "2019-01-01", "2020-01-01"),
    Fold("f2020", "2017-01-01", "2020-01-01", "2020-01-01", "2021-01-01"),
    Fold("f2021", "2018-01-01", "2021-01-01", "2021-01-01", "2022-01-01"),
    Fold("f2022", "2019-01-01", "2022-01-01", "2022-01-01", "2023-01-01"),
    Fold("f2023", "2020-01-01", "2023-01-01", "2023-01-01", "2024-01-01"),
    Fold("f2024", "2021-01-01", "2024-01-01", "2024-01-01", "2025-01-01"),
)


def _ts(s: str) -> pd.Timestamp:
    return pd.Timestamp(s, tz="UTC")


def slice_range(df: pd.DataFrame, start: str, end: str) -> pd.DataFrame:
    return df[(df["Date"] >= _ts(start)) & (df["Date"] < _ts(end))].reset_index(drop=True)


def slice_development(df: pd.DataFrame) -> pd.DataFrame:
    return slice_range(df, DEVELOPMENT_START, DEVELOPMENT_END)


def slice_holdout(df: pd.DataFrame) -> pd.DataFrame:
    return slice_range(df, HOLDOUT_START, HOLDOUT_END)


def fold_frame(df: pd.DataFrame, fold: Fold) -> pd.DataFrame:
    return slice_range(df, fold.test_start, fold.test_end)


def context_frame(df: pd.DataFrame, fold: Fold) -> pd.DataFrame:
    """Rolling 3-year context plus the 1-year test window (signals warm up on
    the context; only the test window is ever scored)."""
    return slice_range(df, fold.context_start, fold.test_end)


HOLDOUT_CONTEXT_START = "2022-01-01"


def holdout_context_frame(df: pd.DataFrame) -> pd.DataFrame:
    return slice_range(df, HOLDOUT_CONTEXT_START, HOLDOUT_END)


def assert_development(df: pd.DataFrame) -> None:
    if len(df) == 0:
        raise RuntimeError("empty DEVELOPMENT frame")
    lo, hi = _ts(DEVELOPMENT_START), _ts(DEVELOPMENT_END)
    dates = pd.DatetimeIndex(df["Date"])
    if dates.min() < lo or dates.max() >= hi:
        raise RuntimeError(
            f"frame outside DEVELOPMENT [{lo}, {hi}): "
            f"{dates.min()} .. {dates.max()}")


def assert_holdout(df: pd.DataFrame) -> None:
    if len(df) == 0:
        raise RuntimeError("empty HOLDOUT frame")
    lo, hi = _ts(HOLDOUT_START), _ts(HOLDOUT_END)
    dates = pd.DatetimeIndex(df["Date"])
    if dates.min() < lo or dates.max() >= hi:
        raise RuntimeError(
            f"frame outside HOLDOUT [{lo}, {hi}): "
            f"{dates.min()} .. {dates.max()}")
