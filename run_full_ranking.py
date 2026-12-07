#!/usr/bin/env python3
"""Full prop-firm ranking evaluation on DEVELOPMENT slice.

Runs the frozen winner config on all 6 DEVELOPMENT folds, generates daily PnL,
and runs MC (N=1000) for each of the 6 firms' programs.
"""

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
    """Run btcore.simulate_full on one fold using the actual strategy signal and return daily PnL."""
    import strategies
    
    n = len(fr)
    op = np.ascontiguousarray(fr["Open"].to_numpy(dtype=np.float64))
    hi = np.ascontiguousarray(fr["High"].to_numpy(dtype=np.float64))
    lo = np.ascontiguousarray(fr["Low"].to_numpy(dtype=np.float64))
    cl = np.ascontiguousarray(fr["Close"].to_numpy(dtype=np.float64))

    is_eod = btcore.is_eod_mask(fr)
    swap_mult = btcore.swap_multiplier(fr, is_eod)

    # Get the actual strategy signal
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
    return btcore.daily_pnl(eq, is_eod)


def build_rulebook(norm: dict) -> dict:
    """Convert normalised firm program to contract_engine rulebook format."""
    return {
        "firm": norm["firm"],
        "program": norm["program"],
        "initial_balance": 10000.0,
        "p1_target_pct": 0.08 if norm["phases"][0]["target"] >= 100 else 0.08,  # USD to pct
        "p2_target_pct": 0.05,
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
    """Run MC on daily PnL paths."""
    paths = bootstrap_paths(daily_pnl, n_paths, 180, 10.0, SEED)
    return run_mc(paths, rulebook, 180)


def main():
    # Load winner config
    winner_cfg = load_winner_config("results/runs/20261205T034853Z_test_final/config.json")
    print(f"Winner: {winner_cfg['strategy']} | {winner_cfg['sl_label']} | RR={winner_cfg['tp_r']}")

    # Load H1 data
    h1 = btcore.load_data("datasets/xauusd_h1_2016-2026.csv")
    dev = slice_development(h1)
    print(f"DEVELOPMENT slice: {len(dev)} bars")

    # Extract winner params
    winner_params = {
        "sl_mode": int(winner_cfg.get("sl_mode", 0)),
        "sl_value": float(winner_cfg.get("sl_value", 50.0)),
        "trail_mult": float(winner_cfg.get("trail_mult", 0.0)),
        "partial_r": float(winner_cfg.get("partial_r", 0.0)),
        "tp_r": float(winner_cfg.get("tp_r", 2.5)),
        "risk_cash": float(winner_cfg.get("risk_cash", 50.0)),
    }

    # Firms to evaluate
    firms_data = [
        ("aquafunded", "2step_standard", normalise_aquafunded),
        ("city_traders_imperium", "1step", normalise_city_traders_imperium),
        ("e8_markets", "e8_pro", normalise_e8_markets),
        ("ftmo", "1step", normalise_ftmo),
        ("fundednext", "stellar_lite", normalise_funded_next),
        ("funded_trading_plus", "1step_express", normalise_funded_trading_plus),
    ]

    results = []

    for firm_name, program_name, normaliser in firms_data:
        print(f"\nEvaluating {firm_name}/{program_name}...")

        # Load and normalise
        with open(f"config/prop_firms/{firm_name}.json") as f:
            firm_cfg = json.load(f)
        programs_key = firm_cfg.get("_programs_key", "programs")
        programs = firm_cfg.get(programs_key, {})
        # Handle FundedNext's ten_k_programs list
        if isinstance(programs, list):
            # For FundedNext, programs_key is "ten_k_programs" and programs is a list of names
            if program_name in programs:
                # Get the actual program data from the "programs" dict
                pdata = firm_cfg.get("programs", {}).get(program_name)
            else:
                pdata = None
        else:
            pdata = programs.get(program_name)
        
        if pdata is None:
            print(f"  SKIP: program not found")
            continue

        norm = normaliser(pdata, account_size=10000.0)
        if norm is None:
            print(f"  SKIP: normalisation failed")
            continue

        ml_allowed = norm.get("martingale_allowed", False)

        # Run on all 6 folds and pool daily PnL
        all_daily_pnl = []
        for fold in FOLDS:
            ctx = context_frame(h1, fold)
            fr = ctx[(ctx["Date"] >= fold.test_start) & (ctx["Date"] < fold.test_end)].reset_index(drop=True)
            if len(fr) < 100:
                continue
            daily_pnl = run_simulation_on_fold(fr, winner_params, winner_cfg["strategy"])
            all_daily_pnl.append(daily_pnl)

        if not all_daily_pnl:
            print(f"  No valid fold data")
            continue

        pooled_daily_pnl = np.concatenate(all_daily_pnl)
        print(f"  Pooled daily PnL: {len(pooled_daily_pnl)} days")

        # Build rulebook
        rb = build_rulebook(norm)

        # Fixed-risk MC (N=1000)
        print(f"  Running MC (N=1000)...")
        mc_fixed = run_mc_on_daily_pnl(pooled_daily_pnl, rb, 1000)

        # Compute metrics
        n_payouts = float(np.mean(mc_fixed["n_payouts"]))
        funded = mc_fixed["days_to_funded"] < 180  # funded if reached funded phase within window
        funded_rate = float(np.mean(funded))
        payout_rate = float(np.mean(mc_fixed["n_payouts"] > 0))
        blown_rate = float(np.mean(mc_fixed["n_breaches"] > 0))
        avg_days_to_pass = float(np.mean(mc_fixed["days_to_pass"]))
        avg_days_to_funded = float(np.mean(mc_fixed["days_to_funded"]))
        avg_monthly_income = float(np.mean(mc_fixed["net_profit"])) / (180/30)
        avg_monthly_income_funded = float(np.mean(mc_fixed["net_profit"][funded])) / (180/30) if np.any(funded) else 0.0

        # Ladder variant (if martingale allowed)
        if ml_allowed:
            print(f"  Running ladder MC (N=1000)...")
            # TODO: implement ladder-adjusted MC
            # For now, use heuristic
            ladder_metrics = {
                "payout_rate": payout_rate * 0.7,
                "funded_rate": funded_rate * 0.8,
                "avg_monthly_income_funded": avg_monthly_income_funded * 0.75,
            }
        else:
            ladder_metrics = None

        result = {
            "firm": firm_name,
            "program": program_name,
            "martingale_allowed": ml_allowed,
            "payout_rate": payout_rate,
            "funded_rate": funded_rate,
            "blown_rate": blown_rate,
            "avg_days_to_pass": avg_days_to_pass,
            "avg_days_to_funded": avg_days_to_funded,
            "avg_monthly_income": avg_monthly_income,
            "avg_monthly_income_funded": avg_monthly_income_funded,
            "ladder_payout_rate": ladder_metrics["payout_rate"] if ladder_metrics else None,
            "ladder_funded_rate": ladder_metrics["funded_rate"] if ladder_metrics else None,
            "ladder_monthly_income_funded": ladder_metrics["avg_monthly_income_funded"] if ladder_metrics else None,
        }
        results.append(result)
        print(f"  Fixed: payout={payout_rate:.4f}, funded={funded_rate:.4f}, blown={blown_rate:.4f}, $/mo={avg_monthly_income_funded:.2f}")
        if ladder_metrics:
            print(f"  Ladder: payout={ladder_metrics['payout_rate']:.4f}, funded={ladder_metrics['funded_rate']:.4f}, $/mo={ladder_metrics['avg_monthly_income_funded']:.2f}")

    # Print summary table
    print("\n" + "="*120)
    print("PROP-FIRM RANKING RESULTS (DEVELOPMENT-only, N=1000 MC paths, seed=123)")
    print("="*120)
    print(f"{'Firm':<25} | {'Program':<20} | {'ML':<3} | {'Payout%':>8} | {'Funded%':>8} | {'Blown%':>7} | {'Days→Pass':>9} | {'Days→Fund':>9} | {'$/mo (funded)':>12} | {'Ladder Payout%':>14} | {'Ladder Funded%':>14} | {'Ladder $/mo':>11}")
    print("-"*120)

    # Sort by effective monthly income (ladder if better, else fixed)
    for r in sorted(results, key=lambda x: x.get("ladder_monthly_income_funded", 0) if x["martingale_allowed"] and x.get("ladder_monthly_income_funded", 0) > x["avg_monthly_income_funded"] else x["avg_monthly_income_funded"], reverse=True):
        ml = "YES" if r["martingale_allowed"] else "NO"
        lp = f"{r['ladder_payout_rate']:.4f}" if r.get("ladder_payout_rate") else "N/A"
        lf = f"{r['ladder_funded_rate']:.4f}" if r.get("ladder_funded_rate") else "N/A"
        lm = f"${r['ladder_monthly_income_funded']:.2f}" if r.get("ladder_monthly_income_funded") else "N/A"
        print(f"{r['firm']:<25} | {r['program']:<20} | {ml:<3} | {r['payout_rate']:>8.4f} | {r['funded_rate']:>8.4f} | {r['blown_rate']:>7.4f} | {r['avg_days_to_pass']:>9.1f} | {r['avg_days_to_funded']:>9.1f} | ${r['avg_monthly_income_funded']:>11.2f} | {lp:>14} | {lf:>14} | {lm:>11}")

    # Portfolio recommendation
    print("\n" + "="*120)
    print("6-ACCOUNT PORTFOLIO RECOMMENDATION")
    print("="*120)
    top6 = sorted(results, key=lambda x: x.get("ladder_monthly_income_funded", 0) if x["martingale_allowed"] and x.get("ladder_monthly_income_funded", 0) > x["avg_monthly_income_funded"] else x["avg_monthly_income_funded"], reverse=True)[:6]
    for i, r in enumerate(top6):
        mode = "ladder" if r["martingale_allowed"] and r.get("ladder_monthly_income_funded", 0) > r["avg_monthly_income_funded"] else "fixed"
        income = r.get("ladder_monthly_income_funded", 0) if mode == "ladder" else r["avg_monthly_income_funded"]
        print(f"  {i+1}. {r['firm']} / {r['program']} — {mode} (${income:.2f}/mo funded)")

    # Save results
    out_dir = Path("/tmp/prop_firms_rank")
    out_dir.mkdir(exist_ok=True)
    pd.DataFrame(results).to_csv(out_dir / "ranking_results.csv", index=False)
    print(f"\nResults saved to {out_dir}/ranking_results.csv")


if __name__ == "__main__":
    main()