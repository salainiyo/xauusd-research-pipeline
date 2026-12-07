"""Monte Carlo chain kernel tests (section 11.3)."""

from __future__ import annotations

import numpy as np

from contract_engine import run_mc


def _rulebook():
    return {
        "firm": "Test", "initial_balance": 5000.0, "p1_target_pct": 0.08,
        "p2_target_pct": 0.05, "daily_dd_pct": 0.04, "max_dd_pct": 0.10,
        "min_trading_days": 3, "profit_split": 0.80, "payout_days": 14,
        "fee_usd": 17.0,
    }


def test_positive_path_passes_and_pays():
    rb = _rulebook()
    paths = np.full((5, 180), 50.0)  # +50/day
    out = run_mc(paths, rb, window_days=180)
    assert (out["days_to_pass"] < 180).all()
    assert (out["n_payouts"] >= 1).all()
    assert (out["net_profit"] > 0).all()


def test_negative_path_breaches_and_is_censored():
    rb = _rulebook()
    paths = np.full((5, 180), -50.0)
    out = run_mc(paths, rb, window_days=180)
    assert (out["n_payouts"] == 0).all()
    assert (out["days_to_pass"] == 180).all()   # censoring cap, no NaNs
    assert (out["n_breaches"] > 0).all()
    assert (out["net_profit"] < 0).all()


def test_flat_path_never_passes():
    rb = _rulebook()
    paths = np.zeros((3, 180))
    out = run_mc(paths, rb, window_days=180)
    assert (out["days_to_pass"] == 180).all()
    assert (out["n_payouts"] == 0).all()
    assert not np.isnan(out["net_profit"]).any()


def test_days_to_pass_not_nan_and_bounded():
    rb = _rulebook()
    rng = np.random.default_rng(0)
    paths = rng.normal(10, 60, size=(20, 180))
    out = run_mc(paths, rb, window_days=180)
    assert not np.isnan(out["days_to_pass"]).any()
    assert (out["days_to_pass"] >= 0).all()
    assert (out["days_to_pass"] <= 180).all()
