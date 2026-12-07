"""Selection methodology tests (section 11): prefilter, top-10, weighting,
bootstrap determinism, censoring."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

import run_contract_pipeline as rcp


def _row(**kw):
    base = {
        "strategy": "s", "sl_label": "atr_2", "sl_mode": 1, "sl_value": 2.0,
        "trail_mult": 0.0, "partial_r": 0.0, "tp_r": 2.0,
        "pnl": 100.0, "return_pct": 0.02, "ann_return_pct": 0.024,
        "max_dd_usd": 100.0, "max_dd_pct": 0.02, "calmar": 1.2,
        "n_trades": 40, "n_long": 20, "n_short": 20, "t_dir": 0,
        "n_wins": 20, "win_rate": 0.5, "total_r": 4.0,
        "long_share": 0.5, "short_share": 0.5,
    }
    base.update(kw)
    return base


def test_prefilter_direction_gate():
    df = pd.DataFrame([
        _row(config_id="ok"),
        _row(config_id="one_sided", n_short=2, short_share=0.05),
        _row(config_id="negative", return_pct=-0.01),
        _row(config_id="few", n_trades=5, n_long=3, n_short=2),
    ])
    kept = rcp.prefilter(df)
    assert set(kept["config_id"]) == {"ok"}


def test_rank_top10_caps_and_dd_guard():
    rows = [_row(config_id=i, calmar=float(i)) for i in range(15)]
    rows.append(_row(config_id="risky", calmar=99.0, max_dd_pct=0.09))
    df = pd.DataFrame(rows)
    top = rcp.rank_top10(df)
    assert len(top) == 10
    assert "risky" not in set(top["config_id"])
    assert top["calmar"].is_monotonic_decreasing


def test_bootstrap_determinism_and_shape():
    rng = np.random.default_rng(5)
    pnl = rng.normal(1, 20, 200)
    a = rcp.bootstrap_paths(pnl, n_paths=8, window_days=50, seed=123)
    b = rcp.bootstrap_paths(pnl, n_paths=8, window_days=50, seed=123)
    np.testing.assert_array_equal(a, b)
    assert a.shape == (8, 50)
    assert np.isin(a, pnl).all()


def test_weighted_score_degenerate_norm():
    mc = pd.DataFrame([
        {"firm": f, "config": "A", "rank": 1, "strategy": "s",
         "learning_calmar": 1.0, "n_payouts": 2.0, "net_profit": 100.0,
         "avg_days_to_pass": 30.0, "avg_days_to_funded": 40.0,
         "n_breaches": 0.0, "n_long_trades": 10, "n_short_trades": 10}
        for f in ("Goat", "FP", "Aqua")
    ] + [
        {"firm": f, "config": "B", "rank": 2, "strategy": "s",
         "learning_calmar": 1.0, "n_payouts": 2.0, "net_profit": 100.0,
         "avg_days_to_pass": 30.0, "avg_days_to_funded": 40.0,
         "n_breaches": 0.0, "n_long_trades": 10, "n_short_trades": 10}
        for f in ("Goat", "FP", "Aqua")
    ])
    scored = rcp.weighted_score(mc)
    assert (scored["final_score"] == 0.5).all()  # degenerate norm -> 0.5


def test_weighted_score_monotonic_in_payouts():
    def cfg(config, pays):
        return [{"firm": f, "config": config, "rank": 1, "strategy": "s",
                 "learning_calmar": 1.0, "n_payouts": pays, "net_profit": 100.0,
                 "avg_days_to_pass": 30.0, "avg_days_to_funded": 40.0,
                 "n_breaches": 0.0, "n_long_trades": 10, "n_short_trades": 10}
                for f in ("Goat", "FP", "Aqua")]

    mc = pd.DataFrame(cfg("low", 1.0) + cfg("high", 5.0))
    scored = rcp.weighted_score(mc).set_index("config")
    assert scored.loc["high", "final_score"] > scored.loc["low", "final_score"]
