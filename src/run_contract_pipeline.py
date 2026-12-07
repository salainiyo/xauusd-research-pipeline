"""End-to-end contract pipeline (AGENTS.md sections 7, 11).

LEARNING sweeps -> prefilter -> top 10 -> selection Monte Carlo per firm ->
weighted score -> single locked winner. The one-shot TEST evaluation is a
separate, gated entry point (section 11.7 / 12).

Selection is always on the LEARNING slice. TEST is never used for ranking.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import btcore
import paths
import run_grid
from contract_engine import load_rulebook, run_mc

FIRM_FILES = ["goatfunded.yaml", "fundingpips.yaml", "aquafunded.yaml"]
SEED = 123


# ---------------------------------------------------------------------------
# Bootstrapping (section 11.3) — circular block bootstrap of daily PnL
# ---------------------------------------------------------------------------

def bootstrap_paths(daily_pnl: np.ndarray, n_paths: int = 1000,
                    window_days: int = 180, block_mean: float = 10.0,
                    seed: int = SEED) -> np.ndarray:
    """Circular block bootstrap. Mean block 10 days preserves loss clustering.

    i.i.d. trade-order shuffling is forbidden by the contract.
    """
    pnl = np.ascontiguousarray(daily_pnl, dtype=np.float64)
    D = len(pnl)
    if D == 0:
        return np.zeros((n_paths, window_days), dtype=np.float64)
    rng = np.random.default_rng(seed)
    out = np.empty((n_paths, window_days), dtype=np.float64)
    for p in range(n_paths):
        filled = 0
        while filled < window_days:
            blen = int(rng.geometric(1.0 / block_mean))
            start = int(rng.integers(0, D))
            for k in range(blen):
                if filled >= window_days:
                    break
                out[p, filled] = pnl[(start + k) % D]
                filled += 1
    return out


# ---------------------------------------------------------------------------
# Prefilter and ranking (section 11.1 / 11.2)
# ---------------------------------------------------------------------------

def prefilter(results: pd.DataFrame) -> pd.DataFrame:
    ok = (
        (results["return_pct"] > 0)
        & (results["n_trades"] >= run_grid.MIN_TRADES)
        & (results["long_share"] >= run_grid.MIN_DIR_SHARE)
        & (results["short_share"] >= run_grid.MIN_DIR_SHARE)
    )
    return results[ok].copy()


def rank_top10(results: pd.DataFrame) -> pd.DataFrame:
    df = prefilter(results)
    df = df[df["max_dd_pct"] <= run_grid.DD_GUARD]
    df = df.sort_values("calmar", ascending=False).head(10).reset_index(drop=True)
    df["rank"] = np.arange(1, len(df) + 1)
    return df


def config_identity(row: pd.Series) -> str:
    fields = ["strategy", "sl_label", "sl_mode", "sl_value", "trail_mult",
              "partial_r", "tp_r"]
    return "|".join(f"{f}={row[f]}" for f in fields if f in row)


# ---------------------------------------------------------------------------
# Selection Monte Carlo per firm (section 11.3 / 11.4)
# ---------------------------------------------------------------------------

def daily_pnl_for_config(df: pd.DataFrame, data_sha: str, row: pd.Series) -> np.ndarray:
    op, hi, lo, cl = btcore.as_arrays(df)
    is_eod = btcore.is_eod_mask(df)
    swap_mult = btcore.swap_multiplier(df, is_eod)
    sig, atr = run_grid.build_signals(df, row["strategy"], data_sha)
    res = btcore.simulate_full(
        op, hi, lo, cl, sig, atr, is_eod, swap_mult,
        int(row["sl_mode"]), float(row["sl_value"]), float(row["trail_mult"]),
        float(row["partial_r"]), float(row["tp_r"]), run_grid.RISK_CASH,
        run_grid.DEFAULT_COSTS["spread"], -run_grid.DEFAULT_COSTS["swap"],
        run_grid.DEFAULT_COSTS["slippage"],
        run_grid.DEFAULT_COSTS["commission"] / 100.0,
    )
    eq = res[1]
    return btcore.daily_pnl(eq, is_eod)


def selection_mc(finalists: pd.DataFrame, learning: pd.DataFrame, data_sha: str,
                 n_paths: int = 1000, window_days: int = 180,
                 block_mean: float = 10.0, seed: int = SEED) -> pd.DataFrame:
    """Run one MC pass over exactly the 10 finalists under each firm rulebook."""
    rulebooks = {f: load_rulebook(paths.FIRMS / f) for f in FIRM_FILES}
    rows = []
    for _, cfg in finalists.iterrows():
        dp = daily_pnl_for_config(learning, data_sha, cfg)
        paths_matrix = bootstrap_paths(dp, n_paths, window_days, block_mean, seed)
        identity = config_identity(cfg)
        for fname, rb in rulebooks.items():
            mc = run_mc(paths_matrix, rb, window_days)
            rows.append({
                "firm": rb["firm"],
                "config": identity,
                "rank": int(cfg["rank"]),
                "strategy": cfg["strategy"],
                "learning_calmar": float(cfg["calmar"]),
                "n_payouts": float(np.mean(mc["n_payouts"])),
                "net_profit": float(np.mean(mc["net_profit"])),
                "avg_days_to_pass": float(np.mean(mc["days_to_pass"])),
                "avg_days_to_funded": float(np.mean(mc["days_to_funded"])),
                "n_breaches": float(np.mean(mc["n_breaches"])),
                "n_long_trades": int(cfg["n_long"]),
                "n_short_trades": int(cfg["n_short"]),
            })
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# Weighted score (section 11.6)
# ---------------------------------------------------------------------------

def _norm(series: pd.Series) -> pd.Series:
    lo, hi = series.min(), series.max()
    if hi - lo <= 1e-15:
        return pd.Series(0.5, index=series.index)
    return (series - lo) / (hi - lo)


def weighted_score(mc: pd.DataFrame) -> pd.DataFrame:
    """score_firm per finalist, then final = mean across the three firms."""
    scored = []
    for firm, grp in mc.groupby("firm", sort=False):
        g = grp.copy()
        g["score_firm"] = (
            0.50 * _norm(g["n_payouts"])
            + 0.30 * _norm(g["net_profit"])
            + 0.20 * (1.0 - _norm(g["avg_days_to_pass"]))
        )
        scored.append(g)
    allf = pd.concat(scored, ignore_index=True)
    agg = (
        allf.groupby("config", sort=False)
        .agg(
            final_score=("score_firm", "mean"),
            firm_payouts=("n_payouts", "mean"),
            firm_profit=("net_profit", "mean"),
            firm_days=("avg_days_to_pass", "mean"),
            strategy=("strategy", "first"),
            learning_calmar=("learning_calmar", "first"),
        )
        .reset_index()
    )
    # tie-breaks: payouts desc, profit desc, days asc, config hash asc
    agg["config_hash"] = agg["config"].map(lambda s: str(s))
    agg = agg.sort_values(
        ["final_score", "firm_payouts", "firm_profit", "firm_days", "config_hash"],
        ascending=[False, False, False, True, True],
    ).reset_index(drop=True)
    return agg


# ---------------------------------------------------------------------------
# One-shot TEST (section 11.7) — gated on a signed freeze manifest
# ---------------------------------------------------------------------------

def run_one_shot_test(df_full: pd.DataFrame, winner: dict, winner_mc_paths: np.ndarray,
                      freeze_manifest: Path) -> dict:
    """The only TEST-slice touch: one frozen MC report of the single winner.

    Refuses to run unless a freeze manifest exists and records the winner.
    """
    if not freeze_manifest.exists():
        raise RuntimeError("freeze manifest required before any TEST touch (section 3)")
    fm = json.loads(freeze_manifest.read_text())
    if fm.get("locked_winner") != winner["config"]:
        raise RuntimeError("winner does not match the frozen manifest")

    test = run_grid.slice_test(df_full)
    data_sha = paths.sha256_file(paths.H1_CSV)
    dp = daily_pnl_for_config(test, data_sha, pd.Series(winner))
    paths_matrix = bootstrap_paths(dp, 1000, 180, 10.0, SEED)
    rulebooks = [load_rulebook(paths.FIRMS / f) for f in FIRM_FILES]
    report = {"frozen_manifest": str(freeze_manifest), "winner": winner["config"],
              "chronology_caveat": "TEST (2016-2025) precedes LEARNING (2026); see AGENTS.md section 3",
              "per_firm": []}
    for rb in rulebooks:
        mc = run_mc(paths_matrix, rb, 180)
        report["per_firm"].append({
            "firm": rb["firm"],
            "n_payouts": float(np.mean(mc["n_payouts"])),
            "net_profit": float(np.mean(mc["net_profit"])),
            "avg_days_to_pass": float(np.mean(mc["days_to_pass"])),
            "avg_days_to_funded": float(np.mean(mc["days_to_funded"])),
            "n_breaches": float(np.mean(mc["n_breaches"])),
        })
    return report


# ---------------------------------------------------------------------------
# Orchestrator
# ---------------------------------------------------------------------------

def run_full_pipeline(data_path: Path, n_paths: int = 1000) -> dict:
    df = btcore.load_data(data_path)
    data_sha = paths.sha256_file(data_path)
    learning = run_grid.slice_learning(df)
    if len(learning) == 0:
        raise RuntimeError(f"no LEARNING bars in {data_path}")

    stage_a_frames = []
    for mode in ("sl_fixed", "sl_atr", "sl_trail", "sl_be", "sl_be_trail"):
        stage_a_frames.append(run_grid.run_stage_a(learning, data_sha, mode))
    stage_a = pd.concat(stage_a_frames, ignore_index=True)

    finalists = rank_top10(stage_a)
    if len(finalists) == 0:
        raise RuntimeError("no configuration survived the prefilter/direction gate")

    mc = selection_mc(finalists, learning, data_sha, n_paths=n_paths)
    scores = weighted_score(mc)

    run_dir = paths.new_run_dir("select_mc")
    mc.to_csv(run_dir / "selection_mc.csv", index=False)
    scores.to_csv(run_dir / "weighted_scores.csv", index=False)
    winner = scores.iloc[0].to_dict()
    (run_dir / "winner.json").write_text(json.dumps(winner, indent=2, default=str))

    # freeze manifest for the one-shot TEST
    freeze = {
        "run_id": run_dir.name,
        "locked_winner": winner["config"],
        "seed": SEED,
        "mc": {"N": n_paths, "block_mean_days": 10, "window_cap_days": 180},
        "data_sha256": data_sha,
    }
    (run_dir / "freeze_manifest.json").write_text(json.dumps(freeze, indent=2))

    return {"run_dir": str(run_dir), "winner": winner,
            "finalists": finalists.to_dict(orient="records"),
            "scores": scores.to_dict(orient="records")}


def _main(argv: list[str]) -> int:
    data_path = Path(argv[1]) if len(argv) > 1 else paths.H1_CSV
    if not data_path.exists():
        print(f"data not found: {data_path} — run scripts/build_datasets.py")
        return 2
    n = int(argv[2]) if len(argv) > 2 else 1000
    out = run_full_pipeline(data_path, n_paths=n)
    print(f"run: {out['run_dir']}")
    print(json.dumps(out["winner"], indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(_main(sys.argv))
