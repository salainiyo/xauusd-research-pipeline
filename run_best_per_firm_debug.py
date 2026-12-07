#!/usr/bin/env python3
"""Debug version - test one strategy on one firm."""

import json
import sys
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

import btcore
from contract_engine import DEFAULT_COSTS, run_mc
from run_contract_pipeline import bootstrap_paths, SEED
from splits import FOLDS, slice_development, context_frame
import strategies
from prop_accounts import normalise_aquafunded


def run_simulation_on_fold(fr: pd.DataFrame, cfg: dict, strategy_name: str) -> np.ndarray:
    n = len(fr)
    op = np.ascontiguousarray(fr["Open"].to_numpy(dtype=np.float64))
    hi = np.ascontiguousarray(fr["High"].to_numpy(dtype=np.float64))
    lo = np.ascontiguousarray(fr["Low"].to_numpy(dtype=np.float64))
    cl = np.ascontiguousarray(fr["Close"].to_numpy(dtype=np.float64))

    is_eod = btcore.is_eod_mask(fr)
    swap_mult = btcore.swap_multiplier(fr, is_eod)

    sig, atr = strategies.REGISTRY[strategy_name](fr)
    sig = np.ascontiguousarray(sig, dtype=np.int8)
    atr = np.ascontiguousarray(atr, dtype=np.float64)

    sl_mode = int(cfg.get("sl_mode", 0))
    sl_value = float(cfg.get("sl_value", 50.0))
    trail_mult = float(cfg.get("trail_mult", 0.0))
    partial_r = float(cfg.get("partial_r", 0.0))
    tp_r = float(cfg.get("tp_r", 2.5))
    risk_cash = float(cfg.get("risk_cash", 50.0))

    res = btcore.simulate_full(
        op, hi, lo, cl,
        sig, atr,
        is_eod, swap_mult,
        sl_mode, sl_value, trail_mult, partial_r, tp_r, risk_cash,
        DEFAULT_COSTS["spread"], -DEFAULT_COSTS["swap"],
        DEFAULT_COSTS["slippage"], DEFAULT_COSTS["commission"] / 100.0,
    )
    eq = res[1]
    return btcore.daily_pnl(eq, btcore.is_eod_mask(fr))


def build_10k_rulebook(norm: dict) -> dict:
    p1_target_usd = norm["phases"][0]["target"]
    p2_target_usd = norm["phases"][1]["target"] if len(norm["phases"]) > 1 else 0
    
    return {
        "firm": norm["firm"],
        "program": norm["program"],
        "initial_balance": 10000.0,
        "p1_target_pct": p1_target_usd / 10000.0,
        "p2_target_pct": p2_target_usd / 10000.0,
        "daily_dd_pct": float(norm["daily_dd_pct"]),
        "max_dd_pct": float(norm["max_dd_pct"]),
        "min_trading_days": int(norm.get("min_trading_days", 0)),
        "profit_split": float(norm["profit_split"]),
        "payout_days": int(norm["payout_days"]),
        "fee_usd": float(norm["fee_usd"]),
        "contract_oz_per_lot": 100.0,
        "lot_step": 0.01,
        "min_lot": 0.01,
        "leverage_eval": int(norm["leverage_eval"]),
        "leverage_funded": int(norm["leverage_funded"]),
        "max_dd_type": int(norm["max_dd_type"]),
        "daily_dd_mode": int(norm["daily_dd_mode"]),
        "daily_basis": int(norm["daily_basis"]),
        "min_profitable_days": int(norm.get("min_profitable_days", 0)),
        "consistency_pct": float(norm.get("consistency_pct") or 0.0),
    }


def run_mc_on_daily_pnl(daily_pnl: np.ndarray, rulebook: dict, n_paths: int = 500) -> dict:
    paths = bootstrap_paths(daily_pnl, n_paths, 180, 10.0, SEED)
    return run_mc(paths, rulebook, 180)


def compute_metrics(mc_out: dict, window_days: int = 180) -> dict:
    funded = mc_out["days_to_funded"] < 180
    return {
        "payout_rate": float(np.mean(mc_out["n_payouts"] > 0)),
        "funded_rate": float(np.mean(funded)),
        "blown_rate": float(np.mean(mc_out["n_breaches"] > 0)),
        "avg_days_to_pass": float(np.mean(mc_out["days_to_pass"])),
        "avg_days_to_funded": float(np.mean(mc_out["days_to_funded"])),
        "avg_monthly_income": float(np.mean(mc_out["net_profit"])) / (180/30),
        "avg_monthly_income_funded": float(np.mean(mc_out["net_profit"][funded])) / (180/30) if np.any(funded) else 0.0,
        "n_payouts_mean": float(np.mean(mc_out["n_payouts"])),
    }


def main():
    # Load data
    h1 = btcore.load_data("datasets/xauusd_h1_2016-2026.csv")
    dev = slice_development(h1)
    print(f"DEVELOPMENT slice: {len(dev)} bars")

    winner_params = {
        "sl_mode": 0, "sl_value": 50.0, "trail_mult": 0.0,
        "partial_r": 0.0, "tp_r": 2.5, "risk_cash": 50.0,
    }
    strategy_name = "strategy_gen_pv_3bar_orb_reversal_7a1c1f89"

    # Pool daily PnL from all 6 folds
    all_daily = []
    for fold in FOLDS:
        ctx = context_frame(h1, fold)
        fr = ctx[(ctx["Date"] >= fold.test_start) & (ctx["Date"] < fold.test_end)].reset_index(drop=True)
        if len(fr) < 100:
            continue
        daily = run_simulation_on_fold(fr, winner_params, strategy_name)
        all_daily.append(daily)

    pooled_daily = np.concatenate(all_daily) * 2.0  # Scale $50 -> $100 risk
    print(f"Pooled daily PnL: {len(pooled_daily)} days")

    # Test on aquafunded 2step_standard
    firm_name = "aquafunded"
    program_name = "2step_standard"
    
    with open(f"config/prop_firms/aquafunded.json") as f:
        firm_cfg = json.load(f)
    pdata = firm_cfg["programs"]["2step_standard"]
    
    from prop_accounts import normalise_aquafunded
    norm = normalise_aquafunded(pdata, account_size=10000.0)
    print(f"norm keys: {list(norm.keys())}")
    print(f"firm in norm: {'firm' in norm}")
    print(f"firm value: {norm.get('firm')}")
    print(f"program value: {norm.get('program')}")
    print(f"phases: {len(norm.get('phases', []))}")

    rb = {
        "firm": norm["firm"],
        "program": norm["program"],
        "initial_balance": 10000.0,
        "p1_target_pct": norm["phases"][0]["target"] / 10000.0,
        "p2_target_pct": norm["phases"][1]["target"] / 10000.0 if len(norm["phases"]) > 1 else 0.0,
        "daily_dd_pct": float(norm["daily_dd_pct"]),
        "max_dd_pct": float(norm["max_dd_pct"]),
        "min_trading_days": int(norm.get("min_trading_days", 0)),
        "profit_split": float(norm["profit_split"]),
        "payout_days": int(norm["payout_days"]),
        "fee_usd": float(norm["fee_usd"]),
        "contract_oz_per_lot": 100.0,
        "lot_step": 0.01,
        "min_lot": 0.01,
        "leverage_eval": int(norm["leverage_eval"]),
        "leverage_funded": int(norm["leverage_funded"]),
        "max_dd_type": int(norm["max_dd_type"]),
        "daily_dd_mode": int(norm["daily_dd_mode"]),
        "daily_basis": int(norm["daily_basis"]),
        "min_profitable_days": int(norm.get("min_profitable_days", 0)),
        "consistency_pct": float(norm.get("consistency_pct") or 0.0),
    }
    print(f"rb keys: {list(rb.keys())}")
    print(f"rb firm: {rb.get('firm')}")
    print(f"rb firm type: {type(rb.get('firm'))}")

    # Test MC
    from run_contract_pipeline import bootstrap_paths, SEED
    from contract_engine import run_mc

    paths = bootstrap_paths(daily_pnl * 2.0, 500, 180, 10.0, SEED)
    print(f"Bootstrap paths: {paths.shape}")

    try:
        out = run_mc(paths, rb, 180)
        print("SUCCESS!")
        print(f"out keys: {list(out.keys())}")
    except Exception as e:
        print(f"ERROR: {e}")
        traceback.print_exc()


if __name__ == "__main__":
    import btcore
    from splits import slice_development, FOLDS, context_frame
    import strategies
    from contract_engine import DEFAULT_COSTS
    from run_contract_pipeline import bootstrap_paths, SEED

    # Load data
    h1 = btcore.load_data("datasets/xauusd_h1_2016-2026.csv")
    dev = slice_development(h1)
    fold = FOLDS[0]
    ctx = context_frame(h1, fold)
    fr = ctx[(ctx["Date"] >= fold.test_start) & (ctx["Date"] < fold.test_end)].reset_index(drop=True)

    # Load strategy
    strategy_name = "strategy_gen_pv_3bar_orb_reversal_7a1c1f89"
    sig, atr = strategies.REGISTRY[strategy_name](fr)
    sig = np.ascontiguousarray(sig, dtype=np.int8)
    atr = np.ascontiguousarray(atr, dtype=np.float64)

    # Simulate on one fold to get daily PnL
    n = len(fr)
    res = btcore.simulate_full(
        np.ascontiguousarray(fr["Open"].to_numpy(dtype=np.float64)),
        np.ascontiguousarray(fr["High"].to_numpy(dtype=np.float64)),
        np.ascontiguousarray(fr["Low"].to_numpy(dtype=np.float64)),
        np.ascontiguousarray(fr["Close"].to_numpy(dtype=np.float64)),
        sig, atr,
        btcore.is_eod_mask(fr), btcore.swap_multiplier(fr, btcore.is_eod_mask(fr)),
        0, 50.0, 0.0, 0.0, 2.5, 50.0,
        0.35, 0.05, 0.10, 0.00,
    )
    eq = res[1]
    is_eod = btcore.is_eod_mask(fr)
    daily_pnl = btcore.daily_pnl(eq, is_eod)
    daily_pnl_10k = daily_pnl * 2.0

    print(f"daily_pnl shape: {daily_pnl.shape}")

    # Now test the MC path
    from prop_accounts import normalise_aquafunded
    with open("config/prop_firms/aquafunded.json") as f:
        ac = json.load(f)
    pdata = ac["programs"]["2step_standard"]
    norm = normalise_aquafunded(pdata, account_size=10000.0)

    rb = {
        "firm": norm["firm"],
        "program": norm["program"],
        "initial_balance": 10000.0,
        "p1_target_pct": norm["phases"][0]["target"] / 10000.0,
        "p2_target_pct": norm["phases"][1]["target"] / 10000.0 if len(norm["phases"]) > 1 else 0.0,
        "daily_dd_pct": float(norm["daily_dd_pct"]),
        "max_dd_pct": float(norm["max_dd_pct"]),
        "min_trading_days": int(norm.get("min_trading_days", 0)),
        "profit_split": float(norm["profit_split"]),
        "payout_days": int(norm["payout_days"]),
        "fee_usd": float(norm["fee_usd"]),
        "contract_oz_per_lot": 100.0,
        "lot_step": 0.01,
        "min_lot": 0.01,
        "leverage_eval": int(norm["leverage_eval"]),
        "leverage_funded": int(norm["leverage_funded"]),
        "max_dd_type": int(norm["max_dd_type"]),
        "daily_dd_mode": int(norm["daily_dd_mode"]),
        "daily_basis": int(norm["daily_basis"]),
        "min_profitable_days": int(norm.get("min_profitable_days", 0)),
        "consistency_pct": float(norm.get("consistency_pct") or 0.0),
    }

    print(f"rb firm: {rb.get('firm')}")
    print(f"rb keys: {list(rb.keys())}")

    from run_contract_pipeline import bootstrap_paths, SEED
    from contract_engine import run_mc

    paths = bootstrap_paths(daily_pnl * 2.0, 500, 180, 10.0, 123)
    print(f"Bootstrap paths: {paths.shape}")

    try:
        out = run_mc(paths, rb, 180)
        print("SUCCESS!")
        print(f"out keys: {list(out.keys())}")
    except Exception as e:
        print(f"ERROR: {e}")
        traceback.print_exc()


if __name__ == "__main__":
    import btcore
    from splits import slice_development, FOLDS, context_frame
    import strategies
    from contract_engine import DEFAULT_COSTS
    from run_contract_pipeline import bootstrap_paths, SEED

    h1 = btcore.load_data("datasets/xauusd_h1_2016-2026.csv")
    dev = slice_development(h1)
    fold = FOLDS[0]
    ctx = context_frame(h1, fold)
    fr = ctx[(ctx["Date"] >= fold.test_start) & (ctx["Date"] < fold.test_end)].reset_index(drop=True)

    strategy_name = "strategy_gen_pv_3bar_orb_reversal_7a1c1f89"
    sig, atr = strategies.REGISTRY[strategy_name](fr)
    sig = np.ascontiguousarray(sig, dtype=np.int8)
    atr = np.ascontiguousarray(atr, dtype=np.float64)

    n = len(fr)
    res = btcore.simulate_full(
        np.ascontiguousarray(fr["Open"].to_numpy(dtype=np.float64)),
        np.ascontiguousarray(fr["High"].to_numpy(dtype=np.float64)),
        np.ascontiguousarray(fr["Low"].to_numpy(dtype=np.float64)),
        np.ascontiguousarray(fr["Close"].to_numpy(dtype=np.float64)),
        sig, atr,
        btcore.is_eod_mask(fr), btcore.swap_multiplier(fr, btcore.is_eod_mask(fr)),
        0, 50.0, 0.0, 0.0, 2.5, 50.0,
        0.35, 0.05, 0.10, 0.00,
    )
    eq = res[1]
    is_eod = btcore.is_eod_mask(fr)
    daily_pnl = btcore.daily_pnl(eq, is_eod)
    daily_pnl_10k = daily_pnl * 2.0

    print(f"daily_pnl shape: {daily_pnl.shape}")

    # Now test the MC path
    from prop_accounts import normalise_aquafunded
    with open("config/prop_firms/aquafunded.json") as f:
        ac = json.load(f)
    pdata = ac["programs"]["2step_standard"]
    norm = normalise_aquafunded(pdata, account_size=10000.0)

    rb = {
        "firm": norm["firm"],
        "program": norm["program"],
        "initial_balance": 10000.0,
        "p1_target_pct": norm["phases"][0]["target"] / 10000.0,
        "p2_target_pct": norm["phases"][1]["target"] / 10000.0 if len(norm["phases"]) > 1 else 0.0,
        "daily_dd_pct": float(norm["daily_dd_pct"]),
        "max_dd_pct": float(norm["max_dd_pct"]),
        "min_trading_days": int(norm.get("min_trading_days", 0)),
        "profit_split": float(norm["profit_split"]),
        "payout_days": int(norm["payout_days"]),
        "fee_usd": float(norm["fee_usd"]),
        "contract_oz_per_lot": 100.0,
        "lot_step": 0.01,
        "min_lot": 0.01,
        "leverage_eval": int(norm["leverage_eval"]),
        "leverage_funded": int(norm["leverage_funded"]),
        "max_dd_type": int(norm["max_dd_type"]),
        "daily_dd_mode": int(norm["daily_dd_mode"]),
        "daily_basis": int(norm["daily_basis"]),
        "min_profitable_days": int(norm.get("min_profitable_days", 0)),
        "consistency_pct": float(norm.get("consistency_pct") or 0.0),
    }

    print(f"rb firm: {rb.get('firm')}")
    print(f"rb keys: {list(rb.keys())}")

    from run_contract_pipeline import bootstrap_paths, SEED
    from contract_engine import run_mc

    paths = bootstrap_paths(daily_pnl_10k, 500, 180, 10.0, 123)
    print(f"Bootstrap paths: {paths.shape}")

    out = run_mc(paths, rb, 180)
    print("SUCCESS!")
    print(f"out keys: {list(out.keys())}")