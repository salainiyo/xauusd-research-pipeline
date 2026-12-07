"""Fixtures. All tests run offline: synthetic OHLC, fake embedder, in-memory
store, isolated caches. No data download and no model download in CI."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))


def make_ohlc(n: int = 600, start: str = "2025-12-20", freq: str = "h",
              seed: int = 7, price: float = 2000.0) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    dates = pd.date_range(start, periods=n, freq=freq, tz="UTC")
    ret = rng.normal(0.0, 0.0015, n)
    close = price * np.exp(np.cumsum(ret))
    open_ = np.empty(n)
    open_[0] = price
    open_[1:] = close[:-1] * (1.0 + rng.normal(0.0, 0.0005, n - 1))
    high = np.maximum(open_, close) * (1.0 + np.abs(rng.normal(0.0, 0.0008, n)))
    low = np.minimum(open_, close) * (1.0 - np.abs(rng.normal(0.0, 0.0008, n)))
    volume = rng.integers(1, 100, n).astype(float)
    return pd.DataFrame(
        {"Date": dates, "Open": open_, "High": high, "Low": low,
         "Close": close, "Volume": volume}
    )


@pytest.fixture
def ohlc_df() -> pd.DataFrame:
    return make_ohlc()


@pytest.fixture
def rulebooks():
    import paths
    from contract_engine import load_rulebook

    return {f: load_rulebook(paths.FIRMS / f) for f in
            ("goatfunded.yaml", "fundingpips.yaml", "aquafunded.yaml")}


@pytest.fixture(autouse=True)
def isolate_caches(tmp_path, monkeypatch):
    import run_grid

    monkeypatch.setattr(run_grid, "SIGNAL_CACHE", tmp_path / "signals")
    monkeypatch.setattr(run_grid.paths, "RUNS", tmp_path / "runs")
    monkeypatch.setattr(run_grid.paths, "RESULTS", tmp_path / "results")
    return tmp_path
