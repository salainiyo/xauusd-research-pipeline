"""Production hygiene: split bounds, run-id folders, manifest, pins (sections
3, 6, 9, 10)."""

from __future__ import annotations

import json
import re

import numpy as np
import pandas as pd
import pytest

import paths
import run_grid


def _span_df():
    dates = pd.date_range("2024-12-01", periods=60 * 24, freq="h", tz="UTC")
    n = len(dates)
    px = 2000 + np.cumsum(np.random.default_rng(0).normal(0, 1, n))
    return pd.DataFrame({"Date": dates, "Open": px, "High": px + 2,
                         "Low": px - 2, "Close": px, "Volume": np.ones(n)})


def test_development_holdout_slices_disjoint():
    df = _span_df()
    dev = run_grid.slice_learning(df)
    hold = run_grid.slice_test(df)
    assert len(dev) > 0 and len(hold) > 0
    assert dev["Date"].min() >= pd.Timestamp("2016-01-03", tz="UTC")
    assert dev["Date"].max() < pd.Timestamp("2025-01-01", tz="UTC")
    assert hold["Date"].min() >= pd.Timestamp("2025-01-01", tz="UTC")
    assert hold["Date"].max() < pd.Timestamp("2026-10-31", tz="UTC")
    assert set(dev["Date"]).isdisjoint(set(hold["Date"]))
    assert run_grid.DEVELOPMENT_END == "2025-01-01"  # exclusive bound
    assert run_grid.HOLDOUT_END == "2026-10-31"      # exclusive bound


def test_prepare_run_writes_manifest_before_results(tmp_path):
    df = _span_df()
    run_dir = run_grid.prepare_run("sl_atr", df, "deadbeef", {"grid": []})
    assert run_dir.exists()
    files = {p.name for p in run_dir.iterdir()}
    assert files == {"config.json"}  # manifest exists before any result
    m = json.loads((run_dir / "config.json").read_text())
    for key in ("run_id", "created_at", "sweep", "code_hashes", "data_sha256",
                "split_bounds", "costs", "firm_rulebook_hashes", "concurrency",
                "seed", "mc", "balance", "candidate_grid", "ranking_metric",
                "ranking_weights", "firm_aggregation", "decision_log"):
        assert key in m
    assert re.match(r"^\d{8}T\d{6}Z_sl_atr$", m["run_id"])


def test_unknown_sweep_token_rejected(tmp_path):
    with pytest.raises(ValueError):
        run_grid.prepare_run("not_a_token", _span_df(), "x", {})


def test_requirements_are_pinned():
    text = (paths.ROOT / "requirements.txt").read_text()
    for lib in ("numba", "numpy", "pandas"):
        line = [ln for ln in text.splitlines() if ln.startswith(lib + "==")]
        assert line, f"{lib} not exactly pinned"


def test_no_legacy_kernels_in_production():
    for base in (paths.SRC, paths.ROOT / "standalone"):
        if not base.exists():
            continue
        for p in base.glob("*legacy*"):
            pytest.fail(f"legacy kernel in production: {p}")


def test_split_constants_are_single_source():
    src = (paths.SRC / "splits.py").read_text()
    assert 'DEVELOPMENT_START = "2016-01-03"' in src
    assert 'DEVELOPMENT_END = "2025-01-01"' in src
    assert 'HOLDOUT_START = "2025-01-01"' in src
    assert 'HOLDOUT_END = "2026-10-31"' in src
    assert 'FORWARD_START = "2026-10-31"' in src
