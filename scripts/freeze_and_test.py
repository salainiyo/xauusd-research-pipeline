"""Freeze one pre-declared LEARNING candidate and run its single TEST.

This is a *new hypothesis* cycle: the candidate and the selection rule are
declared from LEARNING only, before any TEST access. It is explicitly not the
section-11 official weighted-score winner (that family already had its one
TEST); the manifest records `official_section11: false`.

Order:
  1. read the LEARNING campaign row (no TEST).
  2. write config.json + freeze_manifest.json with the locked winner.
  3. only then load data and run exactly one TEST evaluation.
  4. export readable firm-MC outcomes (funded / payout / blow-up).
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT))
sys.path.insert(0, str(_ROOT / "src"))

import numpy as np
import pandas as pd

import btcore
import paths
import run_grid
import run_contract_pipeline as rcp
from contract_engine import load_rulebook, run_mc
from report_mc_metrics import detailed_mc, summarize, _md

FIRMS = ["goatfunded.yaml", "fundingpips.yaml", "aquafunded.yaml"]
COMBOS = _ROOT / "research" / "reports" / "combinations_LEARNING.csv"


def _test_metrics(df: pd.DataFrame, row: pd.Series, sha: str) -> dict:
    op, hi, lo, cl = btcore.as_arrays(df)
    is_eod = btcore.is_eod_mask(df)
    swap_mult = btcore.swap_multiplier(df, is_eod)
    sig, atr = run_grid.build_signals(df, row["strategy"], sha)
    t10 = btcore.simulate_single(
        op, hi, lo, cl, sig, atr, is_eod, swap_mult,
        int(row["sl_mode"]), float(row["sl_value"]), float(row["trail_mult"]),
        float(row["partial_r"]), float(row["tp_r"]), run_grid.RISK_CASH,
        run_grid.DEFAULT_COSTS["spread"], -run_grid.DEFAULT_COSTS["swap"],
        run_grid.DEFAULT_COSTS["slippage"],
        run_grid.DEFAULT_COSTS["commission"] / 100.0,
    )
    return run_grid.metrics_from_t10(t10)


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--campaign", default=None)
    ap.add_argument("--strategy",
                    default="strategy_gen_tools_and_tactics_for_daytrading_range_fade_0_e445247a")
    ap.add_argument("--sl-label", default="atr_3")
    ap.add_argument("--tp-r", type=float, default=6.0)
    args = ap.parse_args(argv[1:])

    campaign = (Path(args.campaign) if args.campaign
               else sorted(paths.RUNS.glob("*_contract"))[-1])
    lb = pd.read_csv(campaign / "leaderboard.csv")
    hit = lb[(lb.dataset == "h1") & (lb.strategy == args.strategy)
             & (lb.sl_label == args.sl_label) & (np.isclose(lb.tp_r, args.tp_r))]
    if len(hit) != 1:
        raise SystemExit(f"expected one row, got {len(hit)}")
    row = hit.iloc[0]
    locked = rcp.config_identity(row)

    pre = {}
    if COMBOS.exists():
        c = pd.read_csv(COMBOS)
        c = c[c.strategy == args.strategy.replace("strategy_gen_", "")[:50]]
        if len(c):
            r0 = c.iloc[0]
            pre = {k: float(r0[k]) for k in c.columns
                   if k != "#" and pd.api.types.is_numeric_dtype(c[k])}

    run_dir = paths.new_run_dir("test_final")
    manifest = {
        "run_id": run_dir.name,
        "created_at": run_grid._now(),
        "sweep": "test_final",
        "status": "pre_test",
        "experiment": "robustness_first_v1",
        "official_section11": False,
        "campaign_run": str(campaign),
        "selection_rule": (
            "Pre-declared on LEARNING only, before this TEST: among the 89 robust "
            "gated candidates (H1+M15 pass, both LEARNING halves positive, 2x-cost "
            "PnL > 0), require funded>=50%, payout>=45%, funded-then-blow-no-payout "
            "<=3%, blown<25%; rank by payout then monthly income. Lowest blow-up "
            "with strongest M15 and 2x-cost survival chosen over the raw-Calmar "
            "leader. TEST was not used to choose this configuration."),
        "predeclared_learning_metrics": pre,
        "locked_winner": locked,
        "code_hashes": run_grid._code_hashes(),
        "data_sha256": paths.sha256_file(paths.H1_CSV),
        "split_bounds": {
            "learning_start": run_grid.LEARNING_START,
            "learning_end_exclusive": run_grid.LEARNING_END,
            "test_start": run_grid.TEST_START,
            "test_end_exclusive": run_grid.TEST_END,
        },
        "costs": dict(run_grid.DEFAULT_COSTS),
        "firm_rulebook_hashes": run_grid._rulebook_hashes(),
        "seed": rcp.SEED,
        "mc": {"method": "circular_block_bootstrap", "block_mean_days": 10,
               "N": 1000, "window_cap_days": 180},
        "balance": run_grid.BALANCE,
        "risk_cash": run_grid.RISK_CASH,
        "decision_log": ["candidate frozen from LEARNING robust-candidate screen"],
        "test_rows_used": 0,
    }
    (run_dir / "config.json").write_text(json.dumps(manifest, indent=2, default=str))
    (run_dir / "freeze_manifest.json").write_text(json.dumps({
        "locked_winner": locked, "run_id": run_dir.name,
        "data_sha256": manifest["data_sha256"], "seed": rcp.SEED,
        "mc": manifest["mc"], "experiment": manifest["experiment"],
    }, indent=2))

    df = btcore.load_data(paths.H1_CSV)
    test = run_grid.slice_test(df)
    sha = manifest["data_sha256"]
    dp = rcp.daily_pnl_for_config(test, sha, row)
    pm = rcp.bootstrap_paths(dp, 1000, 180, 10.0, rcp.SEED)

    rows, report_per_firm = [], []
    for f in FIRMS:
        rb = load_rulebook(paths.FIRMS / f)
        ref = run_mc(pm, rb, 180)
        det = detailed_mc(pm, rb, 180)
        for k in ("n_payouts", "net_profit", "days_to_pass", "days_to_funded",
                  "n_breaches"):
            if not np.array_equal(det[k], ref[k]):
                raise RuntimeError(f"MC parity failure {k}")
        s = summarize(det, rb)
        rows.append(s)
        report_per_firm.append({
            "firm": rb["firm"], "n_payouts": s["avg_payouts"],
            "net_profit": s["avg_net_profit"],
            "avg_days_to_pass": s["avg_days_to_pass_all"],
            "avg_days_to_funded": s["avg_days_to_funded_all"],
            "n_breaches": s["avg_breaches"],
        })

    metrics = _test_metrics(test, row, sha)
    report = {
        "frozen_manifest": str(run_dir / "freeze_manifest.json"),
        "experiment": manifest["experiment"],
        "official_section11": False,
        "winner": locked,
        "chronology_caveat": "TEST (2016-2025) precedes LEARNING (2026); AGENTS.md section 3",
        "test_metrics": metrics,
        "test_rows_used": int(len(test)),
        "test_window": [str(test["Date"].iloc[0]), str(test["Date"].iloc[-1])],
        "per_firm": report_per_firm,
    }
    (run_dir / "test_report.json").write_text(json.dumps(report, indent=2, default=str))
    pd.DataFrame(rows).to_csv(run_dir / "mc_metrics.csv", index=False)
    subtitle = (f"- Run: `{run_dir.name}`; experiment: `{manifest['experiment']}` "
                f"(not the §11 official winner).\n"
                f"- Locked: `{locked}`.\n"
                "- TEST 2016-2025, N=1000, 180-day cap. Blown = any daily/static-DD breach.")
    (run_dir / "mc_metrics.md").write_text(_md(rows, "TEST firm outcomes — robustness-first winner", subtitle))

    manifest["status"] = "test_complete"
    manifest["test_rows_used"] = int(len(test))
    manifest["test_metrics"] = metrics
    manifest["per_firm_test"] = rows
    (run_dir / "config.json").write_text(json.dumps(manifest, indent=2, default=str))

    print(f"run: {run_dir}")
    print(json.dumps({"winner": locked, "test_metrics": metrics}, indent=2, default=str))
    print(pd.DataFrame(rows)[["firm", "p1_pass_rate", "funded_rate", "payout_rate",
                              "blown_rate", "blown_after_funded_no_payout_rate",
                              "avg_days_to_funded_funded", "avg_monthly_income",
                              "avg_monthly_income_funded"]].to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
