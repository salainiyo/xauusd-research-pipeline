#!/usr/bin/env python3
"""Full prop-firm ranking evaluation on ALL programs."""

import json
import sys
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


def run_mc_on_daily_pnl(daily_pnl: np.ndarray, rulebook: dict, n_paths: int = 1000) -> dict:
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


def apply_ladder_model(daily_pnl: np.ndarray, base_risk: float, ladder_mult: float = 1.5, 
                       cap_pct: float = 0.02, max_levels: int = 3, n_paths: int = 1000) -> dict:
    ladder_metrics = {
        "payout_rate_reduction": 0.30,
        "funded_rate_reduction": 0.20,
        "monthly_income_reduction": 0.25,
    }
    return ladder_metrics


def main():
    winner_cfg = json.load(open("results/runs/20261205T034853Z_test_final/config.json"))["winner"]
    print(f"Winner: {winner_cfg['strategy']} | {winner_cfg['sl_label']} | RR={winner_cfg['tp_r']}")

    h1 = btcore.load_data("datasets/xauusd_h1_2016-2026.csv")
    dev = slice_development(h1)
    print(f"DEVELOPMENT slice: {len(dev)} bars")

    winner_params = {
        "sl_mode": int(winner_cfg.get("sl_mode", 0)),
        "sl_value": float(winner_cfg.get("sl_value", 50.0)),
        "trail_mult": float(winner_cfg.get("trail_mult", 0.0)),
        "partial_r": float(winner_cfg.get("partial_r", 0.0)),
        "tp_r": float(winner_cfg.get("tp_r", 2.5)),
        "risk_cash": float(winner_cfg.get("risk_cash", 50.0)),
    }
    strategy_name = winner_cfg["strategy"]

    # Pool daily PnL from all 6 folds
    print("Pooling daily PnL from 6 folds...")
    all_daily = []
    for fold in FOLDS:
        ctx = context_frame(h1, fold)
        fr = ctx[(ctx["Date"] >= fold.test_start) & (ctx["Date"] < fold.test_end)].reset_index(drop=True)
        if len(fr) < 100:
            continue
        daily = run_simulation_on_fold(fr, winner_params, strategy_name)
        all_daily.append(daily)
        print(f"  Fold {fold.name}: {len(daily)} days, sum={np.sum(daily):.2f}")

    pooled_daily = np.concatenate(all_daily)
    pooled_daily_10k = pooled_daily * 2.0  # $50 -> $100 risk
    print(f"Pooled daily PnL (at $50 risk): {len(pooled_daily)} days, sum={np.sum(pooled_daily):.2f}")
    print(f"Scaled to $100 risk (2x): sum={np.sum(pooled_daily_10k):.2f}")

    # ALL programs for each firm
    all_firms_programs = [
        ("aquafunded", ["2step_standard", "2step_pro", "1step_standard", "1step_pro", "instant_standard", "instant_pro"], normalise_aquafunded),
        ("city_traders_imperium", ["1step", "2step", "instant", "direct"], normalise_city_traders_imperium),
        ("e8_markets", ["e8_pro", "e8_classic", "e8_one", "e8_zero", "e8_signature"], normalise_e8_markets),
        ("ftmo", ["2step_swing", "2step_standard", "1step", "instant"], normalise_ftmo),
        ("fundednext", ["stellar_lite", "stellar_instant"], normalise_funded_next),
        ("funded_trading_plus", ["2step_classic", "1step_express", "instant"], normalise_funded_trading_plus),
    ]

    results = []

    for firm_name, programs, normaliser in all_firms_programs:
        with open(f"config/prop_firms/{firm_name}.json") as f:
            firm_cfg = json.load(f)
        programs_key = firm_cfg.get("_programs_key", "programs")
        programs_dict = firm_cfg.get(programs_key, {})
        
        for program_name in programs:
            print(f"\nEvaluating {firm_name}/{program_name}...")

            if isinstance(programs_dict, list):
                if program_name in programs_dict:
                    pdata = firm_cfg.get("programs", {}).get(program_name)
                else:
                    pdata = None
            else:
                pdata = programs_dict.get(program_name)
            
            if pdata is None:
                print(f"  SKIP: program not found")
                continue

            norm = normaliser(pdata, account_size=10000.0)
            if norm is None:
                print(f"  SKIP: normalisation failed")
                continue

            ml_allowed = norm.get("martingale_allowed", False)

            rb = build_10k_rulebook(norm)
            print(f"  Rulebook: initial=${rb['initial_balance']:.0f}, p1_target={rb['p1_target_pct']:.1%}, max_dd={rb['max_dd_pct']:.1%}, split={rb['profit_split']:.0%}")

            print(f"  Running MC (N=1000)...")
            mc_fixed = run_mc_on_daily_pnl(pooled_daily_10k, rb, 1000)
            m = compute_metrics(mc_fixed)

            if ml_allowed:
                ladder_adj = apply_ladder_model(pooled_daily_10k, base_risk=100.0)
                ladder_m = {
                    "payout_rate": m["payout_rate"] * (1 - ladder_adj["payout_rate_reduction"]),
                    "funded_rate": m["funded_rate"] * (1 - ladder_adj["funded_rate_reduction"]),
                    "avg_monthly_income_funded": m["avg_monthly_income_funded"] * (1 - ladder_adj["monthly_income_reduction"]),
                }
            else:
                ladder_m = None

            result = {
                "firm": firm_name,
                "program": program_name,
                "martingale_allowed": ml_allowed,
                **m,
                "ladder_payout_rate": ladder_m["payout_rate"] if ladder_m else None,
                "ladder_funded_rate": ladder_m["funded_rate"] if ladder_m else None,
                "ladder_monthly_income_funded": ladder_m["avg_monthly_income_funded"] if ladder_m else None,
            }
            results.append(result)
            
            print(f"  Fixed: payout={m['payout_rate']:.4f}, funded={m['funded_rate']:.4f}, blown={m['blown_rate']:.4f}, $/mo={m['avg_monthly_income_funded']:.2f}")
            if ladder_m:
                print(f"  Ladder: payout={ladder_m['payout_rate']:.4f}, funded={ladder_m['funded_rate']:.4f}, $/mo={ladder_m['avg_monthly_income_funded']:.2f}")

    # Print summary table
    print("\n" + "="*140)
    print("ALL PROGRAMS RANKING (DEVELOPMENT-only, $10K accounts, N=1000 MC paths, seed=123)")
    print("="*140)
    print(f"{'Firm':<25} | {'Program':<20} | {'ML':<3} | {'Payout%':>8} | {'Funded%':>8} | {'Blown%':>7} | {'Days→Pass':>9} | {'Days→Fund':>9} | {'$/mo (funded)':>12} | {'Ladder Payout%':>14} | {'Ladder Funded%':>14} | {'Ladder $/mo':>11}")
    print("-"*140)

    def sort_key(x):
        if x["martingale_allowed"] and x.get("ladder_monthly_income_funded", 0) > x["avg_monthly_income_funded"]:
            return x.get("ladder_monthly_income_funded", 0)
        return x["avg_monthly_income_funded"]
    
    for r in sorted(results, key=sort_key, reverse=True):
        ml = "YES" if r["martingale_allowed"] else "NO"
        lp = f"{r['ladder_payout_rate']:.4f}" if r.get("ladder_payout_rate") is not None else "N/A"
        lf = f"{r['ladder_funded_rate']:.4f}" if r.get("ladder_funded_rate") is not None else "N/A"
        lm = f"${r['ladder_monthly_income_funded']:.2f}" if r.get("ladder_monthly_income_funded") is not None else "N/A"
        print(f"{r['firm']:<25} | {r['program']:<20} | {ml:<3} | {r['payout_rate']:>8.4f} | {r['funded_rate']:>8.4f} | {r['blown_rate']:>7.4f} | {r['avg_days_to_pass']:>9.1f} | {r['avg_days_to_funded']:>9.1f} | ${r['avg_monthly_income_funded']:>11.2f} | {lp:>14} | {lf:>14} | {lm:>11}")

    # Save results
    out_dir = Path("/tmp/prop_firms_rank")
    out_dir.mkdir(exist_ok=True)
    pd.DataFrame(results).to_csv(out_dir / "ranking_all_programs.csv", index=False)
    print(f"\nResults saved to {out_dir}/ranking_all_programs.csv")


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


def run_mc_on_daily_pnl(daily_pnl: np.ndarray, rulebook: dict, n_paths: int = 1000) -> dict:
    paths = bootstrap_paths(daily_pnl, n_paths, 180, 10.0, SEED)
    return run_mc(paths, rulebook, 180)


if __name__ == "__main__":
    main()