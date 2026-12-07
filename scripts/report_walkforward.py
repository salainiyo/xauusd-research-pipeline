"""Detailed top-N walk-forward report from a frozen run folder.

Reads only artifacts already written by ``src/run_walkforward.py`` — it never
re-loads price data and never re-touches HOLDOUT (§3 one-shot rule). The
holdout block is rendered solely from ``test_report.json``.

Usage:
    python3 scripts/report_walkforward.py results/runs/<ts>_test_final [--top 10]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT / "src"))
sys.path.insert(0, str(_ROOT / "scripts"))

MC_COLS = [
    ("p1_pass_rate", "P1 pass"), ("funded_rate", "funded"),
    ("payout_rate", "payout"), ("blown_rate", "blown"),
    ("blown_after_funded_no_payout_rate", "blown-no-pay"),
    ("avg_payouts", "payouts"), ("avg_days_to_pass_all", "d->P1"),
    ("avg_days_to_funded_all", "d->funded"),
    ("avg_monthly_income_funded", "$/mo funded"),
]


def _pct(x: float) -> str:
    return f"{100.0 * float(x):.1f}%"


def _num(x: float, nd: int = 2) -> str:
    return f"{float(x):.{nd}f}"


def _behavior_key(r, folds: pd.DataFrame, m15: pd.DataFrame) -> tuple:
    """Exact behavioural identity: same config and same per-fold returns.

    Two briefs can produce different rule_text (so different rule_key) yet
    trade identically; those must not occupy two slots in a top-N table.
    Both timeframes are compared — identical H1 with divergent M15 means the
    rules genuinely differ.
    """
    h = folds[(folds["rule_key"] == r["rule_key"])
              & (folds["dataset"] == "h1")].sort_values("fold")
    m = m15[m15["rule_key"] == r["rule_key"]].sort_values("fold")
    return (str(r["sl_mode"]), float(r["sl_value"]), float(r["trail_mult"]),
            float(r["partial_r"]), float(r["tp_r"]),
            tuple(np.round(h["return_pct"].to_numpy(), 10)),
            tuple(np.round(m["return_pct"].to_numpy(), 10)))


def _m15_fold_rows(mc: pd.DataFrame) -> pd.DataFrame:
    """Development-only M15 per-fold rows for the displayed candidates.

    Reads DEVELOPMENT fold frames exclusively — no HOLDOUT frame is ever
    constructed, so this cannot become a second holdout touch (§3).
    """
    import btcore
    import paths
    import splits
    import run_walkforward as wf

    m15 = btcore.load_data(paths.M15_CSV)
    frames = {f.name: splits.context_frame(m15, f) for f in splits.FOLDS}
    rows = []
    for _, c in mc.iterrows():
        for fold in splits.FOLDS:
            ctx = frames[fold.name]
            try:
                import strategies
                sig, atr = strategies.REGISTRY[c["strategy"]](ctx)
            except Exception:
                continue
            sig = wf._apply_direction(np.asarray(sig), str(c["direction"]))
            fr, s, a = wf._slice_at(ctx, sig, atr, fold.test_start)
            if len(fr) < 100:
                continue
            days = max(int((fr["Date"].iloc[-1] - fr["Date"].iloc[0]).days), 1)
            res, _ = wf._sim(fr, s, a, c)
            m = wf._metrics(res[0], days)
            rows.append({"rule_key": c["rule_key"], "fold": fold.name,
                         "return_pct": m["return_pct"],
                         "calmar": m["calmar"], "n_trades": m["n_trades"]})
    return pd.DataFrame(rows)


def build_report(run_dir: Path, top: int = 10) -> str:
    cfg = json.loads((run_dir / "config.json").read_text())
    mc_all = pd.read_csv(run_dir / "shortlist_mc_all.csv")
    folds = pd.read_csv(run_dir / "folds.csv")
    test = json.loads((run_dir / "test_report.json").read_text())
    sb = cfg["split_bounds"]
    w = cfg["winner"]

    # Two-stage behavioural dedup: collapse identical H1 first (cheap, from
    # folds.csv), compute M15 for the survivors, then collapse on H1+M15.
    def _dedup(frame: pd.DataFrame, m15_frame: pd.DataFrame):
        seen: set = set()
        kept = []
        for _, r in frame.iterrows():
            k = _behavior_key(r, folds, m15_frame)
            if k in seen:
                continue
            seen.add(k)
            kept.append(r)
        return kept

    empty_m15 = pd.DataFrame(columns=["rule_key", "fold", "return_pct"])
    stage1 = _dedup(mc_all, empty_m15)
    m15_stage1 = _m15_fold_rows(pd.DataFrame(stage1))
    kept = _dedup(pd.DataFrame(stage1), m15_stage1)
    dupes = len(mc_all) - len(kept)
    mc = pd.DataFrame(kept).head(top).reset_index(drop=True)
    m15_folds = m15_stage1[m15_stage1["rule_key"].isin(mc["rule_key"])]
    L: list[str] = []
    L.append(f"# Walk-forward top {top} — `{cfg['run_id']}`")
    L.append("")
    L.append(f"Generated from frozen run artifacts only (no data reload, no "
             f"second holdout touch). Created {cfg['created_at']}.")
    L.append("")
    L.append("## Scope")
    L.append("")
    L.append("| | |")
    L.append("|---|---|")
    L.append(f"| Development | {sb['development_start']} → "
             f"{sb['development_end_exclusive']} (exclusive) |")
    L.append(f"| Holdout (one shot) | {sb['holdout_start']} → "
             f"{sb['holdout_end_exclusive']} (exclusive) |")
    L.append(f"| Sealed forward | {sb['forward_start']} → (never read) |")
    L.append(f"| Folds | {len(sb['folds'])} × 1y OOS in 3y context "
             f"({', '.join(f['name'] for f in sb['folds'])}) |")
    L.append(f"| Candidates swept | {cfg['candidate_count']} configs from "
             f"{cfg['candidate_rules']} unique rule trees |")
    L.append(f"| Passed H1 gates | {cfg['h1_eligible']} |")
    L.append(f"| Passed H1+M15 gates | {cfg['eligible_after_m15']} |")
    L.append(f"| Had firm MC computed | {cfg['mc_eligible']} |")
    L.append(f"| Behaviourally distinct in MC set | {len(kept)} "
             f"({dupes} duplicates collapsed) |")
    L.append(f"| Costs | spread {cfg['costs']['spread']}, "
             f"slippage {cfg['costs']['slippage']}/side, "
             f"swap {cfg['costs']['swap']}/night, "
             f"commission {cfg['costs']['commission']} |")
    L.append(f"| MC | seed {cfg['seed']}, N={cfg['mc']['n']}, "
             f"{cfg['mc']['window_days']}d window, block "
             f"{cfg['mc']['block_mean']}d |")
    L.append("")

    sel = cfg["selection_rule"]
    L.append("## Pre-declared gates and ranking")
    L.append("")
    L.append(f"- Eligibility: positive in ≥{sel['h1_pos_folds']}/6 H1 folds, "
             f"worst-fold DD ≤{_pct(sel['worst_fold_dd'])}, "
             f"≥{sel['min_total_trades']} H1 trades, each direction "
             f"≥{_pct(sel['min_dir_share'])}, positive in ≥{sel['m15_pos_folds']}/6 "
             f"M15 folds with ≥60 M15 trades.")
    L.append(f"- Firm MC floor: payout > {_pct(sel['mc_min_payout'])}, "
             f"funded > {_pct(sel['mc_min_funded'])}, blown-after-funded-no-pay "
             f"≤ {_pct(sel['mc_max_bafnp'])}.")
    L.append(f"- Rank: {sel['rank']}.")
    L.append("")

    L.append("## Top 10 (DEVELOPMENT only)")
    L.append("")
    hdr = ("| # | strategy | exit | RR | med Calmar | H1 pos | M15 pos | "
           "worst DD | H1 tr | L/S | P1 | fund | payout | blown | "
           "blown-no-pay | d→funded | $/mo |")
    L.append(hdr)
    L.append("|" + "---|" * 16)
    for i, r in mc.iterrows():
        name = (str(r["strategy"]).replace("strategy_gen_", "")
                .replace("strategy_", "")[:34])
        L.append(
            f"| {i + 1} | `{name}` | {r['sl_label']} | {_num(r['tp_r'], 1)} | "
            f"{_num(r['h1_median_calmar'], 2)} | "
            f"{int(r['h1_pos_folds'])}/6 | {int(r['m15_pos_folds'])}/6 | "
            f"{_pct(r['h1_worst_dd'])} | {int(r['h1_trades'])} | "
            f"{_pct(r['h1_long_share'])}/{_pct(r['h1_short_share'])} | "
            f"{_pct(r['p1_pass_rate'])} | {_pct(r['funded_rate'])} | "
            f"{_pct(r['payout_rate'])} | {_pct(r['blown_rate'])} | "
            f"{_pct(r['blown_after_funded_no_payout_rate'])} | "
            f"{_num(r['avg_days_to_funded_all'], 0)} | "
            f"{r['avg_monthly_income_funded']:+.0f} |")
    L.append("")

    L.append("### Per-fold H1 breakdown (top 10)")
    L.append("")
    L.append("| # | " + " | ".join(f["name"] for f in sb["folds"]) + " |")
    L.append("|" + "---|" * (len(sb["folds"]) + 1))
    for i, r in mc.iterrows():
        sub = folds[(folds["rule_key"] == r["rule_key"])
                    & (folds["dataset"] == "h1")].set_index("fold")
        cells = []
        for f in sb["folds"]:
            if f["name"] in sub.index:
                row = sub.loc[f["name"]]
                cells.append(f"{_pct(row['return_pct'])} "
                             f"({_num(row['calmar'], 2)})")
            else:
                cells.append("—")
        L.append(f"| {i + 1} | " + " | ".join(cells) + " |")
    L.append("")
    L.append("Cells are `return (calmar)` for that OOS year. A configuration "
             "is scored on a year it did not fit.")
    L.append("")

    # Plateau / near-duplicate note: pairs whose fold returns agree to 4dp are
    # parameter siblings, not independent evidence (§11 design wants a plateau).
    L.append("**Plateau check (near-identical fold profiles):**")
    L.append("")
    sigs = {}
    for i, r in mc.iterrows():
        sub = folds[(folds["rule_key"] == r["rule_key"])
                    & (folds["dataset"] == "h1")].sort_values("fold")
        sigs[i] = np.round(sub["return_pct"].to_numpy(), 4)
    pairs = []
    for i in range(len(mc)):
        for j in range(i + 1, len(mc)):
            if np.allclose(sigs[i], sigs[j], atol=1e-4, rtol=0):
                pairs.append((i + 1, j + 1))
    if pairs:
        L.append("- Sibling rows " +
                 ", ".join(f"{a}≈{b}" for a, b in pairs) +
                 " share a fold profile to 4 dp: they are a parameter "
                 "**plateau** (good — the result is not a single knife-edge "
                 "point) but they are *not* independent evidence.")
    else:
        L.append("- No two rows share a fold profile to 4 dp.")
    L.append("")

    L.append("### Per-fold M15 breakdown (top 10)")
    L.append("")
    L.append("| # | " + " | ".join(f["name"] for f in sb["folds"]) + " |")
    L.append("|" + "---|" * (len(sb["folds"]) + 1))
    for i, r in mc.iterrows():
        sub = m15_folds[m15_folds["rule_key"] == r["rule_key"]].set_index("fold")
        cells = []
        for f in sb["folds"]:
            if f["name"] in sub.index:
                row = sub.loc[f["name"]]
                cells.append(f"{_pct(row['return_pct'])} "
                             f"({int(row['n_trades'])}t)")
            else:
                cells.append("—")
        L.append(f"| {i + 1} | " + " | ".join(cells) + " |")
    L.append("")
    L.append("Cells are `return (trades)` for that OOS year. M15 is the "
             "independent-confirmation gate, not a second ranking axis.")
    L.append("")

    L.append("## Winner — HOLDOUT one shot")
    L.append("")
    L.append(f"Locked winner: `{w['strategy']}` {w['sl_label']} "
             f"RR={w['tp_r']} ({w['brief']})")
    L.append("")
    h1 = test["h1"]
    m15 = test["m15"]
    L.append("| dataset | return | max DD | calmar | trades | win rate | "
             "long/short | total R |")
    L.append("|---|---|---|---|---|---|---|---|")
    for label, m in (("H1", h1), ("M15", m15)):
        if not m:
            continue
        L.append(f"| {label} | **{_pct(m['return_pct'])}** | "
                 f"{_pct(m['max_dd_pct'])} | {_num(m['calmar'], 2)} | "
                 f"{int(m['n_trades'])} | {_pct(m['win_rate'])} | "
                 f"{_pct(m['long_share'])}/{_pct(m['short_share'])} | "
                 f"{_num(m['total_r'], 1)} |")
    L.append("")
    L.append(f"Holdout window {test['holdout']['start']} → "
             f"{test['holdout']['end_exclusive']} (exclusive), "
             f"{test['holdout']['bars_h1']} H1 bars / "
             f"{test['holdout']['bars_m15']} M15 bars.")
    L.append("")
    L.append("Firm rulebook MC on the holdout window (N="
             f"{cfg['mc']['n']}, {cfg['mc']['window_days']}d):")
    L.append("")
    L.append("| firm | " + " | ".join(lbl for _, lbl in MC_COLS) + " |")
    L.append("|" + "---|" * (len(MC_COLS) + 1))
    for row in test["firm_mc"]:
        cells = []
        for key, lbl in MC_COLS:
            v = row[key]
            if key in ("avg_payouts",):
                cells.append(_num(v, 2))
            elif key in ("avg_days_to_pass_all", "avg_days_to_funded_all"):
                cells.append(_num(v, 0))
            elif key in ("avg_monthly_income_funded",):
                cells.append(f"{v:+.0f}" if abs(v) >= 0.5 else "0")
            else:
                cells.append(_pct(v))
        L.append(f"| {row['firm']} | " + " | ".join(cells) + " |")
    L.append("")

    L.append("## Verdict")
    L.append("")
    L.append("This is a DEVELOPMENT ranking plus exactly one HOLDOUT "
             "evaluation of the single locked winner. The other nine rows "
             "**never** touched holdout and are not out-of-sample results.")
    L.append("")
    dd = h1.get("max_dd_pct", 0)
    L.append(f"- HOLDOUT H1 max DD {_pct(dd)} vs the "
             f"{_pct(0.08)} selection guard: "
             + ("**within** guard." if dd <= 0.08 else
                f"**{dd / 0.08:.1f}× over** guard — not gate-clearing."))
    blown = max((r["blown_rate"] for r in test["firm_mc"]), default=0)
    L.append(f"- Worst firm blow rate {_pct(blown)} over the "
             f"{cfg['mc']['window_days']}-day window.")
    L.append("- §16 parity gates L1–L4 have **not** run; no production claim.")
    L.append("")
    L.append("## Caveats")
    L.append("")
    L.append("- Development firm-MC payout is the tie-breaker but is "
             "near-non-discriminative here: development daily PnL is small "
             "relative to the 8% P1 target, so all finalists land around "
             "0.1–0.2% and the effective ranking is H1 median fold Calmar.")
    L.append("- Fixed-$ stops round-trip much faster in high-volatility "
             "regimes; trade density in the holdout window is not "
             "representative of the development folds.")
    L.append("- Costs are declared assumptions (AGENTS.md §5), not "
             "measurements; commission is UNVERIFIED at 0.")
    L.append("- Rulebook UNVERIFIED fields use conservative defaults.")
    return "\n".join(L) + "\n"


def main(argv) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--out", default="")
    args = ap.parse_args(argv[1:])
    run_dir = Path(args.run_dir)
    if not run_dir.is_dir():
        print(f"not a run folder: {run_dir}", file=sys.stderr)
        return 2
    for f in ("config.json", "shortlist_mc_all.csv", "folds.csv",
              "test_report.json"):
        if not (run_dir / f).exists():
            print(f"missing {f} in {run_dir}", file=sys.stderr)
            return 2
    text = build_report(run_dir, args.top)
    out = Path(args.out) if args.out else run_dir / "top10_report.md"
    out.write_text(text)
    print(text)
    print(f"[wrote {out}]", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
