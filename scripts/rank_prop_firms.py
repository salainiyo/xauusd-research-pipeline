#!/usr/bin/env python3
"""Prop-firm ranking driver (AGENTS.md sections 3, 5, 11, 14, 17).

DEVELOPMENT-only evaluation of fixed strategy configurations across the six
prop firms and their programs.  The heavy lifting lives in
``src/prop_ranking.py``; this file is a thin, runnable CLI.

Usage:
    python3 scripts/rank_prop_firms.py [winner_manifest.json] [h1.csv] [output_dir]
        [--mode auto|winner] [--top N] [--paths N] [--risk-pct 0.01] [--no-ladder]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import paths  # noqa: E402
from prop_ranking import run_ranking  # noqa: E402

DEFAULT_WINNER = ROOT / "results/runs/20261205T034853Z_test_final/config.json"


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("winner", nargs="?", default=str(DEFAULT_WINNER),
                    help="frozen run manifest/config.json (default: latest frozen run)")
    ap.add_argument("h1", nargs="?", default=str(paths.H1_CSV))
    ap.add_argument("output_dir", nargs="?", default=str(paths.RUNS))
    ap.add_argument("--mode", choices=["auto", "winner"], default="auto",
                    help="auto: best exit per strategy from the frozen leaderboard; "
                         "winner: the single frozen configuration")
    ap.add_argument("--top", type=int, default=12, help="max strategies in auto mode")
    ap.add_argument("--paths", type=int, default=500, help="Monte Carlo paths")
    ap.add_argument("--risk-pct", type=float, default=0.01,
                    help="risk per trade as a fraction of the 10K account")
    ap.add_argument("--risk-levels", default="",
                    help="comma-separated risk fractions, e.g. 0.01,0.02,0.03")
    ap.add_argument("--portfolios", default="2,4,8",
                    help="sleeve counts for equal-weight diversified portfolios")
    ap.add_argument("--max-risk", type=float, default=None,
                    help="cap risk per trade (e.g. 0.02 for the strictest firm)")
    ap.add_argument("--no-ladder", action="store_true",
                    help="disable the AGENTS section 17 ladder variant")
    args = ap.parse_args(argv)

    risk_levels = ([float(x) for x in args.risk_levels.split(",") if x.strip()]
                   if args.risk_levels else None)
    sizes = tuple(int(x) for x in args.portfolios.split(",") if x.strip())
    result = run_ranking(
        args.winner, args.h1, args.output_dir, mode=args.mode, top=args.top,
        n_paths=args.paths, risk_pct=args.risk_pct,
        include_ladder=not args.no_ladder,
        risk_pcts=risk_levels, portfolio_sizes=sizes,
        max_risk=args.max_risk,
    )

    best = result["best"]
    print("\n=== Best per firm / program ===")
    for _, r in best.iterrows():
        print(f"{r['firm']:<24} {r['program']:<18} {r['strategy'][:48]:<48} "
              f"{r['effective_mode']:<7} ${r['effective_monthly']:>8.2f}/mo  "
              f"payout {r['effective_payout_rate']:.3f}  funded {r['effective_funded_rate']:.3f}")

    print("\n=== Portfolio ===")
    for _, r in result["portfolio"].iterrows():
        print(f"{r['firm']:<24} {r['program']:<18} ${r['effective_monthly']:>8.2f}/mo ({r['effective_mode']})")
    pb = result.get("portfolio_best")
    if pb is not None and not pb.empty:
        pb = pb[pb["p1_target_pct"] > 0] if "p1_target_pct" in pb.columns else pb
        print("\n=== Diversified sleeves ===")
        for _, r in pb.iterrows():
            print(f"{r['firm']:<24} {r['program']:<18} top{int(r['sleeves'])} "
                  f"risk {r['risk_pct']*100:.1f}% ${r['effective_monthly']:>8.2f}/mo "
                  f"funded {r['effective_funded_rate']:.3f}")
    print(f"\nOutput: {result['run_dir']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
