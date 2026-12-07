"""Firm rulebook tests (AGENTS.md section 14)."""

from __future__ import annotations

import numpy as np
import pytest

import paths
from contract_engine import DEFAULT_COSTS, load_rulebook, run_account, unverified_fields


def test_rulebook_values(rulebooks):
    goat = rulebooks["goatfunded.yaml"]
    fp = rulebooks["fundingpips.yaml"]
    aqua = rulebooks["aquafunded.yaml"]

    assert goat["daily_dd_pct"] == 0.04 and goat["max_dd_pct"] == 0.10
    assert goat["p1_target_pct"] == 0.08 and goat["p2_target_pct"] == 0.06
    assert goat["fee_usd"] == 17 and goat["profit_split"] == 0.80

    assert fp["daily_dd_pct"] == 0.05 and fp["max_dd_pct"] == 0.10
    assert fp["p2_target_pct"] == 0.05 and fp["fee_usd"] == 36

    assert aqua["daily_dd_pct"] == 0.05 and aqua["max_dd_pct"] == 0.08
    assert aqua["profit_split"] == 0.90 and aqua["fee_usd"] == 39


def test_unverified_flags_recorded(rulebooks):
    # Daily-DD denominator is conservative-default, UNVERIFIED for all firms.
    for rb in rulebooks.values():
        assert "daily_denominator" in unverified_fields(rb)
    # FundingPips funded leverage is explicitly UNVERIFIED in section 14.
    assert "leverage_funded" in unverified_fields(rulebooks["fundingpips.yaml"])


def test_run_account_exports(ohlc_df, rulebooks):
    import strategies

    sig, atr = strategies.strategy_02_donchian_breakout(ohlc_df)
    sl_cfg = {"mode": 1, "value": 2.0, "trail_mult": 0.0, "partial_r": 0.0, "tp_r": 2.0}
    out = run_account(ohlc_df, sig, atr, rulebooks["goatfunded.yaml"], DEFAULT_COSTS,
                      sl_cfg, risk_cash=50.0)
    for key in ("phase", "balance", "net_profit", "n_trades", "n_long", "n_short",
                "n_payouts", "n_daily_breaches", "n_max_breaches", "n_skipped_margin",
                "pass_bar", "pass_day", "calendar_days", "firm"):
        assert key in out
    assert out["firm"] == "GoatFunded"
    assert out["calendar_days"] >= 0
    # fee is charged at P1 start; with no payout net_profit is at most -fee
    if out["n_payouts"] == 0:
        assert out["net_profit"] <= -goat_fee(rulebooks) + 1e-9


def goat_fee(rulebooks):
    return rulebooks["goatfunded.yaml"]["fee_usd"]


def test_missing_rulebook_field_is_fatal(tmp_path):
    p = tmp_path / "bad.yaml"
    p.write_text("firm: X\ninitial_balance: 5000\n")
    with pytest.raises(ValueError):
        load_rulebook(p)
