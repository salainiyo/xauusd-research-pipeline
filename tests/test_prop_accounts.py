"""Prop-firm account evaluator tests.

Tests for the prop-firm ranking and evaluation code (AGENTS.md sections 11, 14, 15, 17).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from prop_accounts import apply_ladder_sizing, normalise_aquafunded, normalise_city_traders_imperium, normalise_e8_markets, normalise_ftmo, normalise_funded_next, normalise_funded_trading_plus
import btcore
from contract_engine import DEFAULT_COSTS


# ---------------------------------------------------------------------------
# Helper: flat OHLC data
# ---------------------------------------------------------------------------

def _flat(n: int = 40, px: float = 100.0) -> pd.DataFrame:
    import pandas as pd
    dates = pd.date_range("2026-03-02", periods=n, freq="h", tz="UTC")
    o = np.full(n, px)
    return pd.DataFrame({
        "Date": dates, "Open": o, "High": o + 0.5, "Low": o - 0.5,
        "Close": o, "Volume": np.ones(n)
    })


# ---------------------------------------------------------------------------
# Ladder sizing tests (AGENTS §17)
# ---------------------------------------------------------------------------

class TestLadderSizing:
    def test_ladder_off(self):
        risk, consec = apply_ladder_sizing(50.0, 50.0, 0, 1.5, 0.02, 3, -5.0, 0)
        assert risk == 50.0
        assert consec == 0

    def test_ladder_win_resets(self):
        risk, consec = apply_ladder_sizing(50.0, 50.0, 1, 1.5, 0.02, 3, 15.0, 2)
        assert risk == 50.0
        assert consec == 0

    def test_ladder_loss_increases_risk(self):
        risk, consec = apply_ladder_sizing(50.0, 50.0, 1, 1.5, 0.02, 3, -10.0, 0)
        assert risk == 75.0  # 50 * 1.5^1
        assert consec == 1

    def test_ladder_loss_to_cap(self):
        risk, consec = apply_ladder_sizing(50.0, 50.0, 1, 3.0, 0.02, 10, -5.0, 0)
        assert risk == 150.0  # 50 * 3^1, under 2% cap ($200)
        assert consec == 1

    def test_ladder_multi_level(self):
        """Three consecutive losses compound the risk multiplier."""
        risk, consec = apply_ladder_sizing(50.0, 50.0, 1, 1.5, 0.02, 3, -10.0, 2)
        assert risk == 168.75  # 50 * 1.5^3 (level increments from prior 2 losses)
        assert consec == 3

    def test_ladder_win_resets_multilevel(self):
        """Win resets risk to base and clears consecutive loss count."""
        risk, consec = apply_ladder_sizing(50.0, 50.0, 1, 1.5, 0.02, 3, 20.0, 3)
        assert risk == 50.0
        assert consec == 0


# ---------------------------------------------------------------------------
# Normalisation tests (all 6 firms)
# ---------------------------------------------------------------------------

class TestNormalisation:
    def test_aquafunded_2step(self):
        with open("config/prop_firms/aquafunded.json") as f:
            ac = json.load(f)
        n = normalise_aquafunded(ac["programs"]["2step_standard"])
        assert n is not None
        assert n["firm"] == "aquafunded"
        assert n["max_dd_pct"] > 0
        assert n["profit_split"] == 0.9
        assert n["min_profitable_days"] == 3

    def test_city_traders_imperium_1step(self):
        with open("config/prop_firms/city_traders_imperium.json") as f:
            cti = json.load(f)
        n = normalise_city_traders_imperium(cti["programs"]["1step"])
        assert n is not None
        assert n["firm"] == "city_traders_imperium"
        assert n["martingale_allowed"] is True  # CTI 1-Step permits it
        assert n["profit_split"] == 0.8

    def test_e8_markets_pro(self):
        with open("config/prop_firms/e8_markets.json") as f:
            e8 = json.load(f)
        n = normalise_e8_markets(e8["programs"]["e8_pro"])
        assert n is not None
        assert n["firm"] == "e8_markets"
        assert n["martingale_allowed"] is True  # E8 Pro permits it
        assert n["daily_profit_cap_usd"] == 200

    def test_ftmo_1step(self):
        with open("config/prop_firms/ftmo.json") as f:
            ftmo = json.load(f)
        n = normalise_ftmo(ftmo["programs"]["1step"])
        assert n is not None
        assert n["firm"] == "ftmo"
        assert n["martingale_allowed"] is False  # FTMO does not permit martingale
        assert n["min_trading_days"] == 0  # 1-step has no min trading days requirement

    def test_fundednext_stellar_lite(self):
        with open("config/prop_firms/fundednext.json") as f:
            fn = json.load(f)
        n = normalise_funded_next(fn["programs"]["stellar_lite"])
        assert n is not None
        assert n["firm"] == "fundednext"
        assert n["martingale_allowed"] is False  # not permitted
        assert n["max_dd_pct"] == 0.08  # 8% static

    def test_funded_trading_plus_instant(self):
        with open("config/prop_firms/funded_trading_plus.json") as f:
            ftp = json.load(f)
        n = normalise_funded_trading_plus(ftp["programs"]["instant"])
        assert n is not None
        assert n["firm"] == "funded_trading_plus"
        assert n["swap_free"] is True  # instant accounts are swap-free


# ---------------------------------------------------------------------------
# Integration: winner config evaluation
# ---------------------------------------------------------------------------

class TestWinnerEvaluation:
    def test_winner_cfg_loaded(self):
        """The frozen winner config from the test_final run is valid."""
        path = Path("results/runs/20261205T034853Z_test_final/config.json")
        if not path.exists():
            pytest.skip("private frozen run artifact is not shipped in the public mirror")
        with open(path) as f:
            cfg = json.load(f)
        winner = cfg["winner"]
        assert winner["strategy"] == "strategy_gen_john_burford_tramline_trading_a_practica_fvg_0_7c060ee5"
        assert winner["sl_mode"] == 0  # fixed stop
        assert winner["tp_r"] == 2.5
        assert winner["risk_cash"] == 50.0

    def test_h1_data_loadable(self):
        import btcore
        h1 = btcore.load_data("datasets/xauusd_h1_2016-2026.csv")
        assert len(h1) > 1000
        assert h1["Date"].min().year == 2016
