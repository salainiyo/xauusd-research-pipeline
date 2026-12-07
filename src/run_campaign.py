"""Campaign runner: many briefs -> causal strategies -> LEARNING leaderboard.

Every strategy is compiled from a StrategyBrief (knowledge/compiler.py) and
evaluated on the LEARNING slice of H1 and M15 only. TEST is never loaded here;
promotion is a separate, freeze-gated step (run_contract_pipeline.run_one_shot_test).

Pre-declared selection rule (recorded in the manifest before running):
  * H1 is primary (LEARNING Calmar).
  * M15 is a robustness gate: n_trades >= 20 and pnl > 0.
  * Standard prefilter: return > 0, >= 20 trades, each direction >= 20%,
    max drawdown <= 8%.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT))
sys.path.insert(0, str(_ROOT / "src"))

import numpy as np
import pandas as pd

import btcore
import paths
import run_grid
import strategies
from contract_engine import DEFAULT_COSTS
from knowledge.brief import load_briefs, save_brief
from knowledge import compiler
from robustness import robustness_report

M15_MIN_TRADES = 20


def assert_learning(df: pd.DataFrame) -> None:
    if len(df) == 0:
        raise RuntimeError("empty LEARNING frame")
    lo = pd.Timestamp(run_grid.LEARNING_START, tz="UTC")
    hi = pd.Timestamp(run_grid.LEARNING_END, tz="UTC")
    dates = pd.DatetimeIndex(df["Date"])
    if dates.min() < lo or dates.max() >= hi:
        raise RuntimeError(
            f"frame outside LEARNING bounds: {dates.min()} .. {dates.max()} "
            f"(must be within [{lo}, {hi}))"
        )


def dataset_map() -> dict[str, Path]:
    return {"h1": paths.H1_CSV, "m15": paths.M15_CSV}


def _sl_values(brief) -> list[float]:
    base = float(brief.sl_value) if brief.sl_value else 2.0
    vals = [round(base * 0.75, 4), round(base, 4), round(base * 1.25, 4)]
    return sorted({v for v in vals if v > 0})


def _rr_values(brief) -> list[float]:
    return sorted(set(run_grid.RR_GRID) | {float(brief.rr)})


EXIT_MODES = ("sl_fixed", "sl_atr", "sl_trail", "sl_be", "sl_be_trail")


def _variants_for(brief, exit_modes: str = "brief") -> list[dict]:
    if exit_modes == "full":
        out = []
        for mode in EXIT_MODES:
            for v in run_grid._sl_variants(mode):
                out.append({"sl_mode": int(v["mode"]), "sl_value": float(v["value"]),
                            "trail_mult": float(v["trail_mult"]),
                            "partial_r": float(v["partial_r"]),
                            "label": v["label"]})
        return out
    return [{"sl_mode": brief.kernel_sl_mode(), "sl_value": v,
             "trail_mult": brief.trail_mult, "partial_r": brief.partial_r,
             "label": f"brief_{v:g}"} for v in _sl_values(brief)]


def _apply_direction(sig: np.ndarray, direction: str) -> np.ndarray:
    if direction == "long":
        out = sig.copy()
        out[out < 0] = 0
        return out
    if direction == "short":
        out = sig.copy()
        out[out > 0] = 0
        return out
    return sig


def _config_key(row) -> str:
    return (f"{row['strategy']}|{row['sl_mode']}|{float(row['sl_value']):.6g}|"
            f"{float(row['trail_mult']):.6g}|{float(row['partial_r']):.6g}|"
            f"{float(row['tp_r']):.6g}")


def _rule_key(brief, cfg) -> str:
    """Behavioural identity: same rule trees + same exit config = one candidate.

    Citation/book text is deliberately excluded (it does not change the trades).
    """
    payload = (brief.rule_text()
               + f"|{cfg['sl_mode']}|{float(cfg['sl_value']):.6g}"
               + f"|{float(cfg['trail_mult']):.6g}|{float(cfg['partial_r']):.6g}"
               + f"|{float(cfg['tp_r']):.6g}")
    return hashlib.sha256(payload.encode()).hexdigest()[:16]


def _simulate(df, sig, atr, cfg, costs):
    op, hi, lo, cl = btcore.as_arrays(df)
    is_eod = btcore.is_eod_mask(df)
    swap_mult = btcore.swap_multiplier(df, is_eod)
    return btcore.simulate_single(
        op, hi, lo, cl, sig, atr, is_eod, swap_mult,
        int(cfg["sl_mode"]), float(cfg["sl_value"]), float(cfg["trail_mult"]),
        float(cfg["partial_r"]), float(cfg["tp_r"]), float(cfg["risk_cash"]),
        costs["spread"], -costs["swap"], costs["slippage"],
        costs["commission"] / 100.0,
    )


def evaluate(learning: pd.DataFrame, data_sha: str, entries: list[dict],
             dataset: str, exit_modes: str = "brief") -> pd.DataFrame:
    assert_learning(learning)
    rows = []
    for entry in entries:
        brief = entry["brief"]
        name = entry["strategy"]
        sig, atr = run_grid.build_signals(learning, name, data_sha)
        sig = _apply_direction(sig, brief.direction)
        for variant in _variants_for(brief, exit_modes):
            for rr in _rr_values(brief):
                cfg = {
                    "sl_mode": variant["sl_mode"], "sl_value": variant["sl_value"],
                    "trail_mult": variant["trail_mult"],
                    "partial_r": variant["partial_r"],
                    "tp_r": rr, "risk_cash": brief.risk_cash,
                }
                t10 = _simulate(learning, sig, atr, cfg, DEFAULT_COSTS)
                m = run_grid.metrics_from_t10(t10)
                rows.append({
                    "dataset": dataset,
                    "brief": brief.name,
                    "brief_fp": brief.fingerprint(),
                    "strategy": name,
                    "source_book": brief.source_book,
                    "derived": brief.derived,
                    "sl_label": variant.get("label", ""),
                    "rule_key": _rule_key(brief, cfg),
                    **cfg,
                    **m,
                })
    return pd.DataFrame(rows)


def _leaderboard(combined: pd.DataFrame) -> pd.DataFrame:
    h1 = combined[combined["dataset"] == "h1"].copy()
    m15 = combined[combined["dataset"] == "m15"].copy()
    h1["config_key"] = h1.apply(_config_key, axis=1)
    m15["config_key"] = m15.apply(_config_key, axis=1)
    m15g = m15.set_index("config_key")[["pnl", "return_pct", "n_trades", "calmar"]]
    m15g.columns = ["m15_pnl", "m15_return_pct", "m15_n_trades", "m15_calmar"]
    lb = h1.join(m15g, on="config_key")
    lb["m15_pass"] = (lb["m15_return_pct"].fillna(-1) > 0) & (
        lb["m15_n_trades"].fillna(0) >= M15_MIN_TRADES
    )
    ok = (
        (lb["return_pct"] > 0)
        & (lb["n_trades"] >= run_grid.MIN_TRADES)
        & (lb["long_share"] >= run_grid.MIN_DIR_SHARE)
        & (lb["short_share"] >= run_grid.MIN_DIR_SHARE)
        & (lb["max_dd_pct"] <= run_grid.DD_GUARD)
    )
    lb["h1_pass"] = ok
    lb = lb.sort_values(["m15_pass", "h1_pass", "calmar"],
                        ascending=[False, False, False]).reset_index(drop=True)
    return lb


def _md_table(df: pd.DataFrame, cols: list[str]) -> str:
    cols = [c for c in cols if c in df.columns]
    if not len(df):
        return "_empty_"
    head = "| " + " | ".join(cols) + " |"
    sep = "|" + "|".join("---" for _ in cols) + "|"
    body = []
    for _, r in df.iterrows():
        vals = []
        for c in cols:
            v = r[c]
            if isinstance(v, float):
                vals.append(f"{v:.4g}")
            else:
                vals.append(str(v))
        body.append("| " + " | ".join(vals) + " |")
    return "\n".join([head, sep] + body)


def _write_dossiers(run_dir: Path, entries: list[dict], lb: pd.DataFrame) -> None:
    for entry in entries:
        brief = entry["brief"]
        name = entry["strategy"]
        sub = lb[lb["strategy"] == name]
        lines = [
            f"# {brief.title or brief.name}",
            "",
            f"- **Strategy**: `{name}`",
            f"- **Brief**: `{brief.name}` (fingerprint `{brief.fingerprint()}`)",
            f"- **Source book**: {brief.source_book or 'n/a'}",
            f"- **Derived from mechanism (not an explicit book rule)**: {brief.derived}",
            f"- **Regime / premise**: {brief.regime or 'n/a'} — {brief.premise}",
            f"- **Edge hypothesis**: {brief.edge_hypothesis}",
            f"- **Rules**: {brief.rule_text()}",
            f"- **SL**: {brief.sl_mode} {brief.sl_value}; partial_r={brief.partial_r}; "
            f"trail_mult={brief.trail_mult}; RR swept over {_rr_values(brief)}",
            "",
            "## Citations",
        ]
        lines += [f"- {c}" for c in brief.citations]
        lines += ["", "## LEARNING results (top 5 by H1 Calmar)", ""]
        if len(sub):
            cols = ["sl_value", "tp_r", "calmar", "return_pct", "max_dd_pct",
                    "n_trades", "n_long", "n_short", "m15_return_pct",
                    "m15_n_trades", "m15_pass"]
            lines.append(_md_table(sub.head(5), cols))
        else:
            lines.append("_No configurations survived._")
        lines += ["", "> Not a holdout result. TEST was not used. See AGENTS.md."]
        (run_dir / f"dossier_{compiler.slug(brief.name)}.md").write_text(
            "\n".join(lines) + "\n"
        )


def run_campaign(briefs_dir: Path | None = None, datasets=("h1", "m15"),
                 robustness_top: int = 3, exit_modes: str = "brief") -> dict:
    briefs = load_briefs(briefs_dir or paths.BRIEFS)
    if not briefs:
        raise RuntimeError(f"no briefs in {briefs_dir or paths.BRIEFS}")
    entries = []
    for b in briefs:
        name = compiler.compile_brief(b)
        entries.append({"brief": b, "strategy": name})
    compiler.refresh_registry()

    ds_paths = dataset_map()
    missing = [d for d in datasets if d not in ds_paths or not ds_paths[d].exists()]
    if missing:
        raise RuntimeError(f"datasets not found: {missing}")

    frames = {}
    shas = {}
    for d in datasets:
        df = btcore.load_data(ds_paths[d])
        learning = run_grid.slice_learning(df)
        assert_learning(learning)
        frames[d] = learning
        shas[d] = paths.sha256_file(ds_paths[d])

    trial_count = sum(
        len(_variants_for(e["brief"], exit_modes)) * len(_rr_values(e["brief"]))
        for e in entries
    ) * len(datasets)
    run_dir = run_grid.prepare_run(
        "contract", frames[datasets[0]], shas[datasets[0]],
        candidate_grid={"campaign": "book_derived_dsl",
                        "briefs": [{"name": e["brief"].name,
                                    "strategy": e["strategy"],
                                    "fingerprint": e["brief"].fingerprint()}
                                   for e in entries],
                        "rr_grid": run_grid.RR_GRID,
                        "exit_modes": exit_modes,
                        "sl_neighborhood": ([0.75, 1.0, 1.25]
                                            if exit_modes == "brief" else None)},
        extra={
            "datasets": {d: {"path": str(ds_paths[d]), "sha256": shas[d],
                             "n_learning_bars": int(len(frames[d]))} for d in datasets},
            "ranking_metric": "h1_learning_calmar",
            "robustness_gate": {"dataset": "m15", "min_trades": M15_MIN_TRADES,
                                "require_positive_pnl": True},
            "trial_count": int(trial_count),
            "test_rows_used": 0,
        },
    )

    combined = pd.concat([evaluate(frames[d], shas[d], entries, d, exit_modes)
                          for d in datasets], ignore_index=True)
    combined.to_csv(run_dir / "variants.csv", index=False)

    lb = _leaderboard(combined)
    lb.to_csv(run_dir / "leaderboard.csv", index=False)

    # robustness for top configs that passed both gates
    top = lb[(lb["m15_pass"]) & (lb["h1_pass"])].head(robustness_top)
    rob_rows = []
    for _, row in top.iterrows():
        d = "h1"
        entry = next(e for e in entries if e["strategy"] == row["strategy"])
        sig, atr = run_grid.build_signals(frames[d], row["strategy"], shas[d])
        sig = _apply_direction(sig, entry["brief"].direction)
        cfg = {"sl_mode": int(row["sl_mode"]), "sl_value": float(row["sl_value"]),
               "trail_mult": float(row["trail_mult"]),
               "partial_r": float(row["partial_r"]), "tp_r": float(row["tp_r"]),
               "risk_cash": float(row["risk_cash"])}
        rep = robustness_report(frames[d], sig, atr, cfg)
        rob_rows.append({"strategy": row["strategy"], **rep})
    rob = pd.DataFrame(rob_rows)
    rob.to_csv(run_dir / "robustness.csv", index=False)

    _write_dossiers(run_dir, entries, lb)

    summary = [
        "# Campaign summary — book-derived strategies",
        "",
        f"- Run: `{run_dir.name}`",
        f"- Briefs: {len(entries)}; configurations evaluated: {len(combined)}",
        f"- Datasets: {', '.join(datasets)} (LEARNING only, 2026 slice)",
        f"- Pre-declared rule: H1 Calmar primary; M15 gate "
        f"(pnl>0, n_trades>={M15_MIN_TRADES}); DD<={run_grid.DD_GUARD:.0%}; "
        f">= {run_grid.MIN_TRADES} trades; each direction >= 20%.",
        f"- Configs passing H1 gate: {int(lb['h1_pass'].sum())}; "
        f"passing both: {int((lb['h1_pass'] & lb['m15_pass']).sum())}",
        "",
        "## Top 15",
        "",
    ]
    cols = ["strategy", "brief", "sl_value", "tp_r", "calmar", "return_pct",
            "max_dd_pct", "n_trades", "m15_return_pct", "m15_pass"]
    summary.append(_md_table(lb.head(15), cols))
    summary += ["", "> Not a holdout result. TEST (2016-2025) was NOT used. "
                "Promotion requires a frozen manifest and a single one-shot TEST.",
                ""]
    (run_dir / "campaign_summary.md").write_text("\n".join(summary))
    (run_dir / "execution.json").write_text(json.dumps({
        "planned_trials": int(trial_count),
        "executed_configurations": int(len(combined)),
        "test_rows_used": 0,
    }, indent=2))

    return {
        "run_dir": str(run_dir),
        "n_briefs": len(entries),
        "n_configs": int(len(combined)),
        "h1_pass": int(lb["h1_pass"].sum()),
        "both_pass": int((lb["h1_pass"] & lb["m15_pass"]).sum()),
        "top": lb.head(10)[["strategy", "brief", "calmar", "n_trades",
                            "m15_pass"]].to_dict(orient="records"),
    }


def _main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--briefs", default=str(paths.BRIEFS))
    ap.add_argument("--datasets", nargs="+", default=["h1", "m15"])
    ap.add_argument("--robustness-top", type=int, default=3)
    ap.add_argument("--exit-modes", choices=["brief", "full"], default="brief")
    args = ap.parse_args(argv)
    out = run_campaign(Path(args.briefs), tuple(args.datasets),
                       args.robustness_top, args.exit_modes)
    print(json.dumps(out, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
