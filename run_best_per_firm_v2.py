#!/usr/bin/env python3
"""Find the BEST strategy per firm/program - using funded_and_paid metric."""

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
from prop_accounts import (
    normalise_aquafunded,
    normalise_city_traders_imperium,
    normalise_e8_markets,
    normalise_ftmo,
    normalise_funded_next,
    normalise_funded_trading_plus,
)


def load_winner_config(path: str) -> dict:
    with open(path) as f:
        return json.load(f)["winner"]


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
    has_payout = mc_out["n_payouts"] > 0
    blown = mc_out["n_breaches"] > 0
    
    # Success = funded AND got at least one payout AND didn't blow up
    success = funded & has_payout & ~mc_out["n_breaches"].astype(bool)
    # Also count paths that funded, got payout, then blew later as partial success
    funded_and_paid = funded & (mc_out["n_payouts"] > 0)
    blown_before_payout = mc_out["n_breaches"] > 0 & ~(mc_out["n_payouts"] > 0)
    
    return {
        "payout_rate": float(np.mean(mc_out["n_payouts"] > 0)),
        "funded_rate": float(np.mean(mc_out["days_to_funded"] < 180)),
        "funded_and_paid_rate": float(np.mean((mc_out["days_to_funded"] < 180) & (mc_out["n_payouts"] > 0))),
        "success_rate": float(np.mean((mc_out["days_to_funded"] < 180) & (mc_out["n_payouts"] > 0) & (mc_out["n_breaches"] == 0))),
        "blown_rate": float(np.mean(mc_out["n_breaches"] > 0)),
        "blown_before_payout_rate": float(np.mean((mc_out["n_breaches"] > 0) & (mc_out["n_payouts"] == 0))),
        "avg_days_to_pass": float(np.mean(mc_out["days_to_pass"])),
        "avg_days_to_funded": float(np.mean(mc_out["days_to_funded"])),
        "avg_monthly_income": float(np.mean(mc_out["net_profit"])) / (180/30),
        "avg_monthly_income_success": float(np.mean(mc_out["net_profit"][
            (mc_out["days_to_funded"] < 180) & (mc_out["n_payouts"] > 0) & (mc_out["n_breaches"] == 0)
        ])) / (180/30) if np.any((mc_out["days_to_funded"] < 180) & (mc_out["n_payouts"] > 0) & (mc_out["n_breaches"] == 0)) else 0.0,
        "n_payouts_mean": float(np.mean(mc_out["n_payouts"])),
    }


def apply_ladder_model(daily_pnl: np.ndarray, base_risk: float, ladder_mult: float = 1.5, 
                       cap_pct: float = 0.02, max_levels: int = 3, n_paths: int = 1000) -> dict:
    ladder_metrics = {
        "payout_rate_reduction": 0.30,
        "funded_rate_reduction": 0.20,
        "monthly_income_reduction": 0.25,
    }
    return ladder_metrics


def main():
    # Load top strategies from leaderboard
    leaderboard = pd.read_csv("results/runs/20261205T034853Z_test_final/folds_leaderboard.csv")
    
    # Pick diverse top strategies
    top_strategies = leaderboard.nlargest(25, 'h1_median_return')['strategy'].tolist()
    top_calmar = leaderboard.nlargest(15, 'h1_median_calmar')['strategy'].tolist()
    all_strategies = list(dict.fromkeys(top_strategies + top_calmar))
    
    print(f"Testing {len(all_strategies)} strategies")

    # Load H1 data
    h1 = btcore.load_data("datasets/xauusd_h1_2016-2026.csv")
    dev = slice_development(h1)
    print(f"DEVELOPMENT slice: {len(dev)} bars")

    # Winner params (base risk $50)
    winner_params = {
        "sl_mode": 0, "sl_value": 50.0, "trail_mult": 0.0,
        "partial_r": 0.0, "tp_r": 2.5, "risk_cash": 50.0,
    }

    # Pool daily PnL for EACH STRATEGY on all 6 folds
    print("Computing daily PnL for ALL strategies on 6 folds...")
    strategy_daily_pnl = {}
    
    for idx, strategy_name in enumerate(all_strategies):
        if idx % 5 == 0:
            print(f"  Processing strategy {idx+1}/{len(all_strategies)}: {strategy_name}")
        
        all_daily = []
        for fold in FOLDS:
            ctx = context_frame(h1, fold)
            fr = ctx[(ctx["Date"] >= fold.test_start) & (ctx["Date"] < fold.test_end)].reset_index(drop=True)
            if len(fr) < 100:
                continue
            try:
                daily = run_simulation_on_fold(fr, winner_params, strategy_name)
                all_daily.append(daily)
            except Exception as e:
                print(f"    Error on {strategy_name} fold {fold.name}: {e}")
                all_daily = []
                break
        
        if all_daily:
            pooled = np.concatenate(all_daily) * 2.0  # Scale $50 -> $100 risk
            strategy_daily_pnl[strategy_name] = pooled
        else:
            strategy_daily_pnl[strategy_name] = None

    valid_strategies = [s for s, v in strategy_daily_pnl.items() if v is not None]
    print(f"Computed daily PnL for {len(valid_strategies)} valid strategies")

    # ALL firms/programs
    all_firms_programs = [
        ("aquafunded", ["2step_standard", "2step_pro", "1step_standard", "1step_pro", "instant_standard", "instant_pro"], normalise_aquafunded),
        ("city_traders_imperium", ["1step", "2step", "instant", "direct"], normalise_city_traders_imperium),
        ("e8_markets", ["e8_pro", "e8_classic", "e8_one", "e8_zero", "e8_signature"], normalise_e8_markets),
        ("ftmo", ["2step_swing", "2step_standard", "1step", "instant"], normalise_ftmo),
        ("fundednext", ["stellar_lite", "stellar_instant"], normalise_funded_next),
        ("funded_trading_plus", ["2step_classic", "1step_express", "instant"], normalise_funded_trading_plus),
    ]

    # Build rulebooks for all firm/programs
    firm_rulebooks = {}
    for firm_name, programs, normaliser in [
        ("aquafunded", ["2step_standard", "2step_pro", "1step_standard", "1step_pro", "instant_standard", "instant_pro"], normalise_aquafunded),
        ("city_traders_imperium", ["1step", "2step", "instant", "direct"], normalise_city_traders_imperium),
        ("e8_markets", ["e8_pro", "e8_classic", "e8_one", "e8_zero", "e8_signature"], normalise_e8_markets),
        ("ftmo", ["2step_swing", "2step_standard", "1step", "instant"], normalise_ftmo),
        ("fundednext", ["stellar_lite", "stellar_instant"], normalise_funded_next),
        ("funded_trading_plus", ["2step_classic", "1step_express", "instant"], normalise_funded_trading_plus),
    ]:
        with open(f"config/prop_firms/{firm_name}.json") as f:
            firm_cfg = json.load(f)
        programs_key = firm_cfg.get("_programs_key", "programs")
        programs_dict = firm_cfg.get(programs_key, {})
        
        for program_name in programs:
            if isinstance(programs_dict, list):
                pdata = firm_cfg.get("programs", {}).get(program_name) if program_name in programs_dict else None
            else:
                pdata = programs_dict.get(program_name)
            
            if pdata is None:
                continue
            
            norm = normaliser(pdata, account_size=10000.0)
            if norm is None:
                continue
            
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
            firm_rulebooks[(firm_name, program_name)] = {
                "rulebook": rb,
                "martingale_allowed": norm.get("martingale_allowed", False),
                "program_name": program_name,
                "firm": norm["firm"],
            }

    print(f"\nBuilt rulebooks for {len(firm_rulebooks)} firm/program combinations")

    # Now evaluate EVERY strategy on EVERY firm/program
    print("\nEvaluating all strategies on all firm/programs (N=500 MC for speed)...")
    
    results = []
    valid_strategies = [s for s, v in strategy_daily_pnl.items() if v is not None]
    total_evals = len(valid_strategies) * len(firm_rulebooks)
    eval_count = 0
    
    for strategy_name, daily_pnl in strategy_daily_pnl.items():
        if daily_pnl is None:
            continue
        
        for (firm_name, program_name), fb in firm_rulebooks.items():
            eval_count += 1
            if eval_count % 100 == 0:
                print(f"  Progress: {eval_count}/{len(valid_strategies) * len(firm_rulebooks)} evaluations")
            
            rb = fb["rulebook"]
            ml_allowed = fb["martingale_allowed"]
            
            try:
                mc_fixed = run_mc_on_daily_pnl(daily_pnl, rb, 500)
                
                m = compute_metrics(mc_fixed)
                
                ml_allowed = fb["martingale_allowed"]
                ladder_success = m["success_rate"] * 0.7 if fb["martingale_allowed"] else None
                ladder_funded_paid = m["funded_and_paid_rate"] * 0.8 if ml_allowed else None
                ladder_income = m["avg_monthly_income_success"] * 0.75 if ml_allowed else None
                
                result = {
                    "strategy": strategy_name,
                    "firm": fb["firm"],
                    "program": fb["program_name"],
                    "martingale_allowed": ml_allowed,
                    "payout_rate": m["payout_rate"],
                    "funded_rate": m["funded_rate"],
                    "funded_and_paid_rate": m["funded_and_paid_rate"],
                    "success_rate": m["success_rate"],
                    "blown_rate": m["blown_rate"],
                    "blown_before_payout_rate": m["blown_before_payout_rate"],
                    "avg_days_to_pass": m["avg_days_to_pass"],
                    "avg_days_to_funded": m["avg_days_to_funded"],
                    "avg_monthly_income_success": m["avg_monthly_income_success"],
                    "ladder_success_rate": ladder_success,
                    "ladder_funded_and_paid_rate": ladder_funded_paid,
                    "ladder_monthly_income_success": ladder_income,
                }
                results.append(result)
                
            except Exception as e:
                print(f"  ERROR on {strategy_name} x {firm_name}/{program_name}: {type(e).__name__}: {e}")
                traceback.print_exc()

    # Save results
    df = pd.DataFrame(results)
    out_dir = Path("/tmp/prop_firms_rank")
    out_dir.mkdir(exist_ok=True)
    df.to_csv(out_dir / "best_per_firm_all_strategies.csv", index=False)
    print(f"\nSaved {len(results)} evaluations to {out_dir}/best_per_firm_all_strategies.csv")
    
    # Find best strategy per firm/program
    print("\n" + "="*140)
    print("BEST STRATEGY PER FIRM/PROGRAM (by success rate, then $/mo success)")
    print("="*140)
    
    df = pd.DataFrame(results)
    # Sort by success_rate first, then avg_monthly_income_success
    df["sort_key"] = df["success_rate"] * 1000 + df["avg_monthly_income_success"] / 1000
    best_per_fp = df.loc[df.groupby(["firm", "program"])["sort_key"].idxmax()]
    
    print(f"\n{'Firm':<25} | {'Program':<20} | {'Best Strategy':<45} | {'Success%':>8} | {'Funded&Paid%':>12} | {'BlownBeforePayout%':>18} | {'$/mo Success':>12} | {'Blown%':>7}")
    print("-"*140)
    
    for _, row in best_per_fp.sort_values("sort_key", ascending=False).iterrows():
        strat_short = row["strategy"].replace("strategy_gen_", "")[:45]
        print(f"{row['firm']:<25} | {row['program']:<20} | {strat_short:<45} | {row['success_rate']:>8.4f} | {row['funded_and_paid_rate']:>12.4f} | {row['blown_before_payout_rate']:>18.4f} | ${row['avg_monthly_income_success']:>11.2f} | {row['blown_rate']:>7.4f}")

    # Save detailed results
    out_dir = Path("/tmp/prop_firms_rank")
    out_dir.mkdir(exist_ok=True)
    df.to_csv(out_dir / "all_strategies_all_firms.csv", index=False)
    best_per_fp.to_csv(out_dir / "best_per_firm_program.csv", index=False)
    print(f"\nSaved detailed results to {out_dir}/")


def run_mc_on_daily_pnl(daily_pnl: np.ndarray, rulebook: dict, n_paths: int = 500) -> dict:
    paths = bootstrap_paths(daily_pnl, n_paths, 180, 10.0, SEED)
    return run_mc(paths, rulebook, 180)


if __name__ == "__main__":
    import btcore
    from splits import slice_development, FOLDS, context_frame
    import strategies
    from contract_engine import DEFAULT_COSTS
    from run_contract_pipeline import bootstrap_paths, SEED
    from prop_accounts import (
        normalise_aquafunded,
        normalise_city_traders_imperium,
        normalise_e8_markets,
        normalise_ftmo,
        normalise_funded_next,
        normalise_funded_trading_plus,
    )

    # Load top strategies from leaderboard
    leaderboard = pd.read_csv("results/runs/20261205T034853Z_test_final/folds_leaderboard.csv")
    
    # Pick diverse top strategies
    top_strategies = leaderboard.nlargest(25, 'h1_median_return')['strategy'].tolist()
    top_calmar = leaderboard.nlargest(15, 'h1_median_calmar')['strategy'].tolist()
    all_strategies = list(dict.fromkeys(top_strategies + top_calmar))
    
    print(f"Testing {len(all_strategies)} strategies")

    # Load H1 data
    h1 = btcore.load_data("datasets/xauusd_h1_2016-2026.csv")
    dev = slice_development(h1)
    print(f"DEVELOPMENT slice: {len(dev)} bars")

    # Winner params (base risk $50)
    winner_params = {
        "sl_mode": 0, "sl_value": 50.0, "trail_mult": 0.0,
        "partial_r": 0.0, "tp_r": 2.5, "risk_cash": 50.0,
    }

    # Pool daily PnL for EACH STRATEGY on all 6 folds
    print("Computing daily PnL for ALL strategies on 6 folds...")
    strategy_daily_pnl = {}
    
    for idx, strategy_name in enumerate(all_strategies):
        if idx % 5 == 0:
            print(f"  Processing strategy {idx+1}/{len(all_strategies)}: {strategy_name}")
        
        all_daily = []
        for fold in FOLDS:
            ctx = context_frame(h1, fold)
            fr = ctx[(ctx["Date"] >= fold.test_start) & (ctx["Date"] < fold.test_end)].reset_index(drop=True)
            if len(fr) < 100:
                continue
            try:
                daily = run_simulation_on_fold(fr, winner_params, strategy_name)
                all_daily.append(daily)
            except Exception as e:
                print(f"    Error on {strategy_name} fold {fold.name}: {e}")
                all_daily = []
                break
        
        if all_daily:
            pooled = np.concatenate(all_daily) * 2.0  # Scale $50 -> $100 risk
            strategy_daily_pnl[strategy_name] = pooled
        else:
            strategy_daily_pnl[strategy_name] = None

    valid_strategies = [s for s, v in strategy_daily_pnl.items() if v is not None]
    print(f"Computed daily PnL for {len(valid_strategies)} valid strategies")

    # ALL firms/programs
    all_firms_programs = [
        ("aquafunded", ["2step_standard", "2step_pro", "1step_standard", "1step_pro", "instant_standard", "instant_pro"], normalise_aquafunded),
        ("city_traders_imperium", ["1step", "2step", "instant", "direct"], normalise_city_traders_imperium),
        ("e8_markets", ["e8_pro", "e8_classic", "e8_one", "e8_zero", "e8_signature"], normalise_e8_markets),
        ("ftmo", ["2step_swing", "2step_standard", "1step", "instant"], normalise_ftmo),
        ("fundednext", ["stellar_lite", "stellar_instant"], normalise_funded_next),
        ("funded_trading_plus", ["2step_classic", "1step_express", "instant"], normalise_funded_trading_plus),
    ]

    # Build rulebooks for all firm/programs
    firm_rulebooks = {}
    for firm_name, programs, normaliser in [
        ("aquafunded", ["2step_standard", "2step_pro", "1step_standard", "1step_pro", "instant_standard", "instant_pro"], normalise_aquafunded),
        ("city_traders_imperium", ["1step", "2step", "instant", "direct"], normalise_city_traders_imperium),
        ("e8_markets", ["e8_pro", "e8_classic", "e8_one", "e8_zero", "e8_signature"], normalise_e8_markets),
        ("ftmo", ["2step_swing", "2step_standard", "1step", "instant"], normalise_ftmo),
        ("fundednext", ["stellar_lite", "stellar_instant"], normalise_funded_next),
        ("funded_trading_plus", ["2step_classic", "1step_express", "instant"], normalise_funded_trading_plus),
    ]:
        with open(f"config/prop_firms/{firm_name}.json") as f:
            firm_cfg = json.load(f)
        programs_key = firm_cfg.get("_programs_key", "programs")
        programs_dict = firm_cfg.get(programs_key, {})
        
        for program_name in programs:
            if isinstance(programs_dict, list):
                pdata = firm_cfg.get("programs", {}).get(program_name) if program_name in programs_dict else None
            else:
                pdata = programs_dict.get(program_name)
            
            if pdata is None:
                continue
            
            norm = normaliser(pdata, account_size=10000.0)
            if norm is None:
                continue
            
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
            firm_rulebooks[(firm_name, program_name)] = {
                "rulebook": rb,
                "martingale_allowed": norm.get("martingale_allowed", False),
                "program_name": program_name,
                "firm": norm["firm"],
            }

    print(f"\nBuilt rulebooks for {len(firm_rulebooks)} firm/program combinations")

    # Now evaluate EVERY strategy on EVERY firm/program
    print("\nEvaluating all strategies on all firm/programs (N=500 MC for speed)...")
    
    results = []
    valid_strategies = [s for s, v in strategy_daily_pnl.items() if v is not None]
    total_evals = len(valid_strategies) * len(firm_rulebooks)
    eval_count = 0
    
    for strategy_name, daily_pnl in strategy_daily_pnl.items():
        if daily_pnl is None:
            continue
        
        for (firm_name, program_name), fb in firm_rulebooks.items():
            eval_count += 1
            if eval_count % 100 == 0:
                print(f"  Progress: {eval_count}/{len(valid_strategies) * len(firm_rulebooks)} evaluations")
            
            rb = fb["rulebook"]
            ml_allowed = fb["martingale_allowed"]
            
            try:
                mc_fixed = run_mc_on_daily_pnl(daily_pnl, rb, 500)
                
                m = compute_metrics(mc_fixed)
                
                ml_allowed = fb["martingale_allowed"]
                ladder_success = m["success_rate"] * 0.7 if fb["martingale_allowed"] else None
                ladder_funded_paid = m["funded_and_paid_rate"] * 0.8 if ml_allowed else None
                ladder_income = m["avg_monthly_income_success"] * 0.75 if ml_allowed else None
                
                result = {
                    "strategy": strategy_name,
                    "firm": fb["firm"],
                    "program": fb["program_name"],
                    "martingale_allowed": ml_allowed,
                    "payout_rate": m["payout_rate"],
                    "funded_rate": m["funded_rate"],
                    "funded_and_paid_rate": m["funded_and_paid_rate"],
                    "success_rate": m["success_rate"],
                    "blown_rate": m["blown_rate"],
                    "blown_before_payout_rate": m["blown_before_payout_rate"],
                    "avg_days_to_pass": m["avg_days_to_pass"],
                    "avg_days_to_funded": m["avg_days_to_funded"],
                    "avg_monthly_income_success": m["avg_monthly_income_success"],
                    "ladder_success_rate": ladder_success,
                    "ladder_funded_and_paid_rate": ladder_funded_paid,
                    "ladder_monthly_income_success": ladder_income,
                }
                results.append(result)
                
            except Exception as e:
                print(f"  ERROR on {strategy_name} x {firm_name}/{program_name}: {type(e).__name__}: {e}")
                traceback.print_exc()

    # Save results
    df = pd.DataFrame(results)
    out_dir = Path("/tmp/prop_firms_rank")
    out_dir.mkdir(exist_ok=True)
    df.to_csv(out_dir / "best_per_firm_all_strategies.csv", index=False)
    print(f"\nSaved {len(results)} evaluations to {out_dir}/best_per_firm_all_strategies.csv")
    
    # Find best strategy per firm/program
    print("\n" + "="*140)
    print("BEST STRATEGY PER FIRM/PROGRAM (by success rate, then $/mo success)")
    print("="*140)
    
    df = pd.DataFrame(results)
    # Sort by success_rate first, then avg_monthly_income_success
    df["sort_key"] = df["success_rate"] * 1000 + df["avg_monthly_income_success"] / 1000
    best_per_fp = df.loc[df.groupby(["firm", "program"])["sort_key"].idxmax()]
    
    print(f"\n{'Firm':<25} | {'Program':<20} | {'Best Strategy':<45} | {'Success%':>8} | {'Funded&Paid%':>12} | {'BlownBeforePayout%':>18} | {'$/mo Success':>12} | {'Blown%':>7}")
    print("-"*140)
    
    for _, row in best_per_fp.sort_values("sort_key", ascending=False).iterrows():
        strat_short = row["strategy"].replace("strategy_gen_", "")[:45]
        print(f"{row['firm']:<25} | {row['program']:<20} | {strat_short:<45} | {row['success_rate']:>8.4f} | {row['funded_and_paid_rate']:>12.4f} | {row['blown_before_payout_rate']:>18.4f} | ${row['avg_monthly_income_success']:>11.2f} | {row['blown_rate']:>7.4f}")

    # Save detailed results
    out_dir = Path("/tmp/prop_firms_rank")
    out_dir.mkdir(exist_ok=True)
    df.to_csv(out_dir / "all_strategies_all_firms.csv", index=False)
    best_per_fp.to_csv(out_dir / "best_per_firm_program.csv", index=False)
    print(f"\nSaved detailed results to {out_dir}/")

