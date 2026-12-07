"""Promote a book-derived campaign winner to the contract's one-shot TEST.

Strict AGENTS.md order:
  1. finalists = campaign top 10 by LEARNING Calmar (already prefiltered).
  2. selection MC on LEARNING only, per firm, weighted score -> one winner.
  3. freeze manifest written BEFORE any TEST access.
  4. exactly one TEST evaluation of that winner (section 11.7).

No ranking, filtering or feedback happens on TEST.
"""

from __future__ import annotations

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

FIELDS = ["strategy", "sl_label", "sl_mode", "sl_value", "trail_mult",
          "partial_r", "tp_r", "calmar", "n_long", "n_short"]


def _latest_campaign() -> Path:
    runs = sorted(paths.RUNS.glob("*_contract"))
    if not runs:
        raise SystemExit("no campaign run found; run src/run_campaign.py first")
    return runs[-1]


def _finalists(run_dir: Path) -> pd.DataFrame:
    df = pd.read_csv(run_dir / "leaderboard.csv")
    # the campaign's pre-declared rule treats M15 as a hard gate; enforce it here
    df = df[(df["dataset"] == "h1") & (df["h1_pass"].astype(bool))
            & (df["m15_pass"].astype(bool))]
    df = df.sort_values("calmar", ascending=False)
    # identical behaviour (rule trees + exit config) is one candidate; citations
    # and book names do not change the trades.
    key = ("rule_key" if "rule_key" in df.columns
           else ["brief_fp", "sl_mode", "sl_value", "trail_mult", "partial_r", "tp_r"])
    df = df.drop_duplicates(subset=key, keep="first").head(10).reset_index(drop=True)
    if len(df) == 0:
        raise SystemExit("no campaign config survived the H1 gate")
    df["rank"] = np.arange(1, len(df) + 1)
    df["config"] = df.apply(rcp.config_identity, axis=1)
    return df[FIELDS + ["config", "rank"]]


def _metrics(df: pd.DataFrame, winner: pd.Series) -> dict:
    op, hi, lo, cl = btcore.as_arrays(df)
    is_eod = btcore.is_eod_mask(df)
    swap_mult = btcore.swap_multiplier(df, is_eod)
    sig, atr = run_grid.build_signals(df, winner["strategy"],
                                      paths.sha256_file(paths.H1_CSV))
    t10 = btcore.simulate_single(
        op, hi, lo, cl, sig, atr, is_eod, swap_mult,
        int(winner["sl_mode"]), float(winner["sl_value"]),
        float(winner["trail_mult"]), float(winner["partial_r"]),
        float(winner["tp_r"]), run_grid.RISK_CASH,
        run_grid.DEFAULT_COSTS["spread"], -run_grid.DEFAULT_COSTS["swap"],
        run_grid.DEFAULT_COSTS["slippage"],
        run_grid.DEFAULT_COSTS["commission"] / 100.0,
    )
    return run_grid.metrics_from_t10(t10)


def main(argv: list[str]) -> int:
    campaign = Path(argv[1]) if len(argv) > 1 else _latest_campaign()
    finalists = _finalists(campaign)
    run_dir = paths.new_run_dir("test_final")

    manifest = {
        "run_id": run_dir.name,
        "created_at": run_grid._now(),
        "sweep": "test_final",
        "status": "pre_selection",
        "campaign_run": str(campaign),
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
        "ranking_metric": "learning_calmar",
        "ranking_weights": {"n_payouts": 0.50, "net_profit": 0.30,
                            "avg_days_to_pass": 0.20},
        "firm_aggregation": "mean_of_three_firm_scores",
        "finalists": finalists.drop(columns=["config"]).to_dict(orient="records"),
        "decision_log": ["finalists = campaign top10 by LEARNING Calmar"],
        "test_rows_used": 0,
    }
    (run_dir / "config.json").write_text(json.dumps(manifest, indent=2, default=str))

    df = btcore.load_data(paths.H1_CSV)
    learning = run_grid.slice_learning(df)
    test = run_grid.slice_test(df)

    mc = rcp.selection_mc(finalists, learning, manifest["data_sha256"])
    scores = rcp.weighted_score(mc)
    mc.to_csv(run_dir / "selection_mc.csv", index=False)
    scores.to_csv(run_dir / "weighted_scores.csv", index=False)
    best = scores.iloc[0]
    winner = finalists[finalists["config"] == best["config"]].iloc[0]

    manifest.update({
        "status": "frozen",
        "locked_winner": best["config"],
        "winner": winner.to_dict(),
        "selection_summary": best.to_dict(),
        "decision_log": manifest["decision_log"] + [
            f"winner = {best['config']} (firm-mean weighted score {best['final_score']:.4f})"],
    })
    (run_dir / "config.json").write_text(json.dumps(manifest, indent=2, default=str))
    freeze = run_dir / "freeze_manifest.json"
    freeze.write_text(json.dumps({
        "locked_winner": best["config"], "run_id": run_dir.name,
        "data_sha256": manifest["data_sha256"], "seed": rcp.SEED,
        "mc": manifest["mc"],
    }, indent=2))

    t0 = time.time()
    report = rcp.run_one_shot_test(df, winner.to_dict(), None, freeze)
    report["test_metrics"] = _metrics(test, winner)
    report["test_rows_used"] = int(len(test))
    report["test_window"] = [str(test["Date"].iloc[0]), str(test["Date"].iloc[-1])]
    report["elapsed_sec"] = round(time.time() - t0, 2)
    (run_dir / "test_report.json").write_text(json.dumps(report, indent=2, default=str))

    manifest["status"] = "test_complete"
    manifest["test_rows_used"] = int(len(test))
    manifest["test_metrics"] = report["test_metrics"]
    manifest["per_firm_test"] = report["per_firm"]
    (run_dir / "config.json").write_text(json.dumps(manifest, indent=2, default=str))

    print(f"run: {run_dir}")
    print(json.dumps({"winner": best["config"],
                      "test_metrics": report["test_metrics"],
                      "per_firm": report["per_firm"]}, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
