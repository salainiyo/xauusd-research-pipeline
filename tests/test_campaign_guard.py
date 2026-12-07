"""Campaign guardrails: LEARNING-only, direction handling, M15 gate."""

from __future__ import annotations

import importlib.util
import sys

import numpy as np
import pandas as pd
import pytest

from conftest import make_ohlc
import run_campaign as rc
from knowledge.brief import StrategyBrief
from knowledge import compiler


def test_assert_learning_rejects_outside_frames():
    # DEVELOPMENT is 2016-01-03 -> 2025-01-01; holdout and far past are rejected.
    with pytest.raises(RuntimeError):
        rc.assert_learning(make_ohlc(50, start="2025-06-01", freq="h"))
    with pytest.raises(RuntimeError):
        rc.assert_learning(make_ohlc(50, start="2026-02-01", freq="h"))
    with pytest.raises(RuntimeError):
        rc.assert_learning(make_ohlc(50, start="2015-06-01", freq="h"))
    rc.assert_learning(make_ohlc(50, start="2020-06-01", freq="h"))


def test_apply_direction():
    sig = np.array([1, -1, 0, 1, -1], dtype=np.int8)
    assert list(rc._apply_direction(sig, "long")) == [1, 0, 0, 1, 0]
    assert list(rc._apply_direction(sig, "short")) == [0, -1, 0, 0, -1]
    assert list(rc._apply_direction(sig, "both")) == [1, -1, 0, 1, -1]


def _row(dataset, m15_return=0.05, m15_trades=30):
    return {
        "dataset": dataset, "brief": "b", "brief_fp": "x",
        "strategy": "s", "source_book": "", "derived": True,
        "sl_mode": 1, "sl_value": 2.0, "trail_mult": 0.0, "partial_r": 0.0,
        "tp_r": 2.0, "risk_cash": 50.0,
        "pnl": 500.0, "return_pct": 0.10 if dataset == "h1" else m15_return,
        "ann_return_pct": 0.2, "max_dd_usd": 250.0, "max_dd_pct": 0.05,
        "calmar": 2.0, "n_trades": 30 if dataset == "h1" else m15_trades,
        "n_long": 15, "n_short": 15, "t_dir": 0, "n_wins": 15,
        "win_rate": 0.5, "total_r": 10.0, "long_share": 0.5, "short_share": 0.5,
    }


def test_leaderboard_m15_gate():
    good = pd.DataFrame([_row("h1"), _row("m15")])
    lb = rc._leaderboard(good)
    assert bool(lb.iloc[0]["m15_pass"]) is True
    assert bool(lb.iloc[0]["h1_pass"]) is True

    bad = pd.DataFrame([_row("h1"), _row("m15", m15_return=-0.02)])
    lb2 = rc._leaderboard(bad)
    assert bool(lb2.iloc[0]["m15_pass"]) is False

    thin = pd.DataFrame([_row("h1"), _row("m15", m15_trades=5)])
    lb3 = rc._leaderboard(thin)
    assert bool(lb3.iloc[0]["m15_pass"]) is False


def test_evaluate_runs_generated_strategy_on_learning(tmp_path, monkeypatch):
    monkeypatch.setattr(compiler, "REGISTRY_JSON", tmp_path / "reg.json")
    monkeypatch.setattr(compiler, "MODULE", tmp_path / "gen_campaign_mod.py")
    brief = StrategyBrief(
        name="campaign smoke",
        entry_long={"op": "gt", "a": {"src": "close"},
                    "b": {"op": "ind", "name": "donchian_high", "n": 20}},
        entry_short={"op": "lt", "a": {"src": "close"},
                     "b": {"op": "ind", "name": "donchian_low", "n": 20}},
        citations=["Book <b.pdf> ch.1 p.1"],
        rule_citations={"entry_long": [0], "entry_short": [0]},
    )
    name = compiler.compile_brief(brief)
    spec = importlib.util.spec_from_file_location(
        "gen_campaign_mod", tmp_path / "gen_campaign_mod.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["gen_campaign_mod"] = mod
    spec.loader.exec_module(mod)
    import strategies

    strategies.REGISTRY[name] = mod.GENERATED_REGISTRY[name]

    learning = make_ohlc(n=400, start="2018-02-01", freq="h", seed=5)
    learning.index = pd.DatetimeIndex(learning["Date"])
    rc.assert_learning(learning)
    out = rc.evaluate(learning, "sha", [{"brief": brief, "strategy": name}], "h1")
    assert len(out) == len(rc._sl_values(brief)) * len(rc._rr_values(brief))
    assert np.isfinite(out["pnl"]).all()
    assert set(out["dataset"]) == {"h1"}
