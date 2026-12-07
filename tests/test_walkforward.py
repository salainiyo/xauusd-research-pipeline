"""Walk-forward split contract (AGENTS.md section 3)."""

from __future__ import annotations

import pandas as pd

import splits


def test_folds_are_chronological_and_inside_development():
    dev_lo = pd.Timestamp(splits.DEVELOPMENT_START, tz="UTC")
    dev_hi = pd.Timestamp(splits.DEVELOPMENT_END, tz="UTC")
    prev_end = dev_lo
    for f in splits.FOLDS:
        s = pd.Timestamp(f.test_start, tz="UTC")
        e = pd.Timestamp(f.test_end, tz="UTC")
        assert s >= prev_end                      # no overlap, forward only
        assert s >= dev_lo and e <= dev_hi        # inside development
        assert pd.Timestamp(f.context_start, tz="UTC") < s
        assert pd.Timestamp(f.context_end, tz="UTC") == s
        prev_end = e
    assert prev_end == dev_hi


def test_holdout_follows_development_then_forward():
    assert splits.DEVELOPMENT_END == splits.HOLDOUT_START
    assert splits.HOLDOUT_END == splits.FORWARD_START
    assert splits.DEVELOPMENT_START < splits.HOLDOUT_START < splits.FORWARD_START


def test_slice_helpers_do_not_overlap():
    dates = pd.date_range("2018-12-20", "2025-01-10", freq="h", tz="UTC")
    df = pd.DataFrame({"Date": dates})
    dev = splits.slice_development(df)
    hold = splits.slice_holdout(df)
    assert dev["Date"].max() < pd.Timestamp(splits.HOLDOUT_START, tz="UTC")
    assert hold["Date"].min() >= pd.Timestamp(splits.HOLDOUT_START, tz="UTC")
    assert set(dev["Date"]).isdisjoint(set(hold["Date"]))


def test_guards_reject_wrong_frames():
    dev = pd.DataFrame({"Date": pd.date_range("2020-01-01", periods=10, freq="h", tz="UTC")})
    hold = pd.DataFrame({"Date": pd.date_range("2025-06-01", periods=10, freq="h", tz="UTC")})
    splits.assert_development(dev)
    splits.assert_holdout(hold)
    import pytest
    with pytest.raises(RuntimeError):
        splits.assert_development(hold)
    with pytest.raises(RuntimeError):
        splits.assert_holdout(dev)
