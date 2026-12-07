"""Firm-MC outcome report: funding rate, blow-ups, income.

Read-only reporting. It replays the exact bootstrapped path matrix used by the
frozen evaluation (same seed, same config, same rulebook) and computes
per-path outcomes that `run_mc` only aggregates to means. It asserts exact
parity with `run_mc` on the five exported arrays before reporting.

No selection is performed here: TEST metrics are produced only for the single
already-frozen winner. The top-10 table is LEARNING-only (section 11).
"""

from __future__ import annotations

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
import run_contract_pipeline as rcp
from contract_engine import load_rulebook, run_mc

FIRMS = ["goatfunded.yaml", "fundingpips.yaml", "aquafunded.yaml"]
OUT = _ROOT / "research" / "reports"


def detailed_mc(pnl: np.ndarray, rb: dict, window_days: int = 180) -> dict:
    n, D = pnl.shape
    init = float(rb["initial_balance"])
    p1 = float(rb["p1_target_pct"])
    p2 = float(rb["p2_target_pct"])
    daily = float(rb["daily_dd_pct"])
    maxdd = float(rb["max_dd_pct"])
    min_days = int(rb["min_trading_days"])
    split = float(rb["profit_split"])
    payout_days = int(rb["payout_days"])
    fee = float(rb["fee_usd"])
    floor = init * (1.0 - maxdd)

    payouts = np.zeros(n, np.int64)
    net = np.zeros(n, np.float64)
    days_pass = np.full(n, window_days, np.int64)
    days_funded = np.full(n, window_days, np.int64)
    breaches = np.zeros(n, np.int64)
    funded = np.zeros(n, np.int8)
    payout_any = np.zeros(n, np.int8)
    bafnp = np.zeros(n, np.int8)  # blown after funded, before any payout

    for i in range(n):
        phase, bal, npay = 1, init, 0
        np_net = -fee
        dip = 0
        traded = 0
        nbr = 0
        dpass, dfund = window_days, window_days
        ref, anchor, fstart = init, init, -1
        in_funded = False
        paid_since_fund = False
        for d in range(D):
            x = pnl[i, d]
            eq = bal + x
            dip += 1
            if x != 0.0:
                traded += 1
            denom = init if init < ref else ref
            if ref - eq >= daily * denom:
                nbr += 1
                if eq <= floor:
                    nbr += 1
                if in_funded and not paid_since_fund:
                    bafnp[i] = 1
                phase, bal, np_net = 1, init, np_net - fee
                dip, traded, ref, anchor, fstart = 0, 0, init, init, -1
                in_funded, paid_since_fund = False, False
                continue
            if eq <= floor:
                nbr += 1
                if in_funded and not paid_since_fund:
                    bafnp[i] = 1
                phase, bal, np_net = 1, init, np_net - fee
                dip, traded, ref, anchor, fstart = 0, 0, init, init, -1
                in_funded, paid_since_fund = False, False
                continue
            bal = eq
            if phase < 3:
                tgt = p1 if phase == 1 else p2
                if bal >= init * (1.0 + tgt) and traded >= min_days:
                    if phase == 1:
                        dpass = dip
                        phase = 2
                    else:
                        dfund = d
                        phase = 3
                        fstart = d + 1
                        funded[i] = 1
                        in_funded, paid_since_fund = True, False
                    bal, dip, traded, ref, anchor = init, 0, 0, init, init
            else:
                if d >= fstart and (d - fstart) % payout_days == payout_days - 1:
                    profit = bal - anchor
                    if profit > 0.0:
                        pay = profit * split
                        if npay == 0:
                            pay += fee
                        np_net += pay
                        npay += 1
                        payout_any[i] = 1
                        paid_since_fund = True
                        bal -= pay
                    anchor = bal
            ref = bal
        payouts[i], net[i] = npay, np_net
        days_pass[i], days_funded[i], breaches[i] = dpass, dfund, nbr

    return {"n_payouts": payouts, "net_profit": net, "days_to_pass": days_pass,
            "days_to_funded": days_funded, "n_breaches": breaches,
            "funded": funded, "payout_any": payout_any, "bafnp": bafnp}


def _assert_parity(a: dict, ref: dict) -> None:
    for k in ("n_payouts", "net_profit", "days_to_pass", "days_to_funded",
              "n_breaches"):
        if not np.array_equal(a[k], ref[k]):
            raise RuntimeError(f"MC report parity failure on {k}")


def summarize(a: dict, rb: dict, window_days: int = 180) -> dict:
    n = len(a["n_payouts"])
    passed = a["days_to_pass"] < window_days
    fund = a["funded"] == 1
    pay = a["payout_any"] == 1
    blow = a["n_breaches"] > 0
    bafnp = a["bafnp"] == 1
    months = window_days / 30.0
    net = a["net_profit"]
    return {
        "firm": rb["firm"],
        "paths": n,
        "p1_pass_rate": float(passed.mean()),
        "funded_rate": float(fund.mean()),
        "funded_given_p1": float(fund[passed].mean()) if passed.any() else 0.0,
        "payout_rate": float(pay.mean()),
        "payout_given_funded": float(pay[fund].mean()) if fund.any() else 0.0,
        "blown_rate": float(blow.mean()),
        "blown_after_funded_no_payout_rate": float(bafnp.mean()),
        "avg_breaches": float(a["n_breaches"].mean()),
        "avg_days_to_pass_all": float(a["days_to_pass"].mean()),
        "avg_days_to_pass_passers": float(a["days_to_pass"][passed].mean()) if passed.any() else 0.0,
        "avg_days_to_funded_all": float(a["days_to_funded"].mean()),
        "avg_days_to_funded_funded": float(a["days_to_funded"][fund].mean()) if fund.any() else 0.0,
        "avg_payouts": float(a["n_payouts"].mean()),
        "avg_net_profit": float(net.mean()),
        "avg_monthly_income": float(net.mean() / months),
        "avg_monthly_income_funded": float(net[fund].mean() / months) if fund.any() else 0.0,
    }


def _paths_for(learning_or_test, sha, row) -> np.ndarray:
    dp = rcp.daily_pnl_for_config(learning_or_test, sha, row)
    return rcp.bootstrap_paths(dp, 1000, 180, 10.0, rcp.SEED)


def _md(rows: list[dict], title: str, subtitle: str) -> str:
    cols = ["firm", "p1_pass_rate", "funded_rate", "payout_rate", "blown_rate",
            "blown_after_funded_no_payout_rate", "avg_days_to_pass_passers",
            "avg_days_to_funded_funded", "avg_days_to_funded_all",
            "avg_payouts", "avg_monthly_income", "avg_monthly_income_funded"]
    head = ("| Firm | P1 pass | Funded | Payout | Blown | Blown after funded, no payout | "
            "Days→P1 (passers) | Days→funded (funded) | Days→funded (all, capped) | "
            "Avg payouts | Avg $/month | Avg $/month (funded) |")
    sep = "|" + "|".join("---" for _ in range(len(cols) + 1)) + "|"
    body = []
    for r in rows:
        body.append("| " + " | ".join([
            str(r["firm"]),
            f'{r["p1_pass_rate"]*100:.1f}%',
            f'{r["funded_rate"]*100:.1f}%',
            f'{r["payout_rate"]*100:.1f}%',
            f'{r["blown_rate"]*100:.1f}%',
            f'{r["blown_after_funded_no_payout_rate"]*100:.1f}%',
            f'{r["avg_days_to_pass_passers"]:.1f}',
            f'{r["avg_days_to_funded_funded"]:.1f}',
            f'{r["avg_days_to_funded_all"]:.1f}',
            f'{r["avg_payouts"]:.2f}',
            f'{r["avg_monthly_income"]:.1f}',
            f'{r["avg_monthly_income_funded"]:.1f}',
        ]) + " |")
    return "\n".join([f"# {title}", "", subtitle, "", head, sep] + body + [""])


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    campaign = sorted(paths.RUNS.glob("*_contract"))[-1]
    testrun = sorted(paths.RUNS.glob("*_test_final"))[-1]
    cfg = json.loads((testrun / "config.json").read_text())
    winner = cfg["winner"]

    h1 = btcore.load_data(paths.H1_CSV)
    sha = paths.sha256_file(paths.H1_CSV)
    test = run_grid.slice_test(h1)
    learning = run_grid.slice_learning(h1)

    # ---- single frozen winner on TEST -----------------------------------
    paths_test = _paths_for(test, sha, pd.Series(winner))
    rows = []
    for f in FIRMS:
        rb = load_rulebook(paths.FIRMS / f)
        ref = run_mc(paths_test, rb, 180)
        det = detailed_mc(paths_test, rb, 180)
        _assert_parity(det, ref)
        rows.append(summarize(det, rb))
    sub = (f"- Run: `{testrun.name}`; frozen winner: `{winner['strategy']}` "
           f"({winner['sl_label']}, RR {winner['tp_r']:g}).\n"
           f"- TEST slice 2016-01-01 → 2025-12-31, N=1000 bootstrap paths, 180-day cap.\n"
           "- Blown = at least one daily-DD or static max-DD breach. 'Blown after "
           "funded, no payout' = a funded phase breached before its first payout.")
    (OUT / "mc_metrics_TEST.md").write_text(_md(rows, "TEST firm outcomes — frozen winner", sub))
    pd.DataFrame(rows).to_csv(OUT / "mc_metrics_TEST.csv", index=False)

    # ---- top-10 finalists on LEARNING (section 11, in-sample) -----------
    lb = pd.read_csv(campaign / "leaderboard.csv")
    sel = lb[(lb.dataset == "h1") & (lb.h1_pass.astype(bool)) & (lb.m15_pass.astype(bool))]
    sel = (sel.drop_duplicates("rule_key", keep="first")
              .sort_values("calmar", ascending=False).head(10).reset_index(drop=True))
    lrows = []
    for _, r in sel.iterrows():
        pt = _paths_for(learning, sha, r)
        for f in FIRMS:
            rb = load_rulebook(paths.FIRMS / f)
            ref = run_mc(pt, rb, 180)
            det = detailed_mc(pt, rb, 180)
            _assert_parity(det, ref)
            s = summarize(det, rb)
            s["learning_calmar"] = float(r["calmar"])
            s["strategy"] = r["strategy"]
            s["exit"] = f'{r["sl_label"]}/RR{r["tp_r"]:g}'
            s["rank"] = int(r.name) + 1
            lrows.append(s)
    ldf = pd.DataFrame(lrows)
    ldf.to_csv(OUT / "mc_metrics_LEARNING_top10.csv", index=False)

    print("TEST (frozen winner):")
    print(pd.DataFrame(rows)[["firm", "p1_pass_rate", "funded_rate", "payout_rate",
                              "blown_rate", "blown_after_funded_no_payout_rate",
                              "avg_days_to_funded_funded", "avg_monthly_income"]]
          .to_string(index=False))
    print("\nLEARNING top-10, mean across firms:")
    g = (ldf.groupby(["rank", "strategy", "exit"], sort=True)
         .agg(p1=("p1_pass_rate", "mean"), funded=("funded_rate", "mean"),
              payout=("payout_rate", "mean"), blown=("blown_rate", "mean"),
              bafnp=("blown_after_funded_no_payout_rate", "mean"),
              days_fund=("avg_days_to_funded_funded", "mean"),
              monthly=("avg_monthly_income", "mean"))
         .reset_index())
    g.columns = ["#", "strategy", "exit", "p1%", "funded%", "payout%", "blown%",
                 "blown_after_funded_no_pay%", "days_to_funded", "$/month"]
    for c in ("p1%", "funded%", "payout%", "blown%", "blown_after_funded_no_pay%"):
        g[c] = (g[c] * 100).round(1)
    g["strategy"] = g["strategy"].str.replace("strategy_gen_", "", regex=False).str[:42]
    print(g.to_string(index=False))
    print(f"\nwrote {OUT}/mc_metrics_TEST.md and mc_metrics_LEARNING_top10.csv")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
