"""Firm rulebook evaluator (AGENTS.md sections 11, 14).

One evaluator, three rulebooks. Two kernels:

- simulate_account: bar-level single-account simulation with margin guard,
  balance/equity tracking, daily-DD (max(balance, equity) reference at EOD,
  conservative min(initial, daily_ref) denominator), STATIC max-DD floor,
  P1 -> P2 -> funded chain, min-trading-days rule and funded payouts.
  Used for historical replay (LEARNING gate, section 15) and the one-shot
  TEST report (section 11.7).

- mc_paths: daily-granularity Monte Carlo chain over bootstrapped daily PnL
  paths (section 11.3). Chained P1 -> P2 -> funded within the 180-day cap.

UNVERIFIED rulebook fields (reset offset, daily denominator, refund timing,
FP funded leverage, funded min days) are carried with verified flags from
config/firms/*.yaml; defaults are declared conservative (section 14).
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import yaml
from numba import njit

# ---------------------------------------------------------------------------
# Cost model defaults (section 5) — declared assumptions, not measurements
# ---------------------------------------------------------------------------

DEFAULT_COSTS = {
    "spread": 0.35,          # USD/oz round trip, half charged at entry and exit
    "swap": -0.05,           # USD/oz/night, 3x Wednesday (sign: cost to trader)
    "slippage": 0.10,        # USD/oz per side, applied adversarially
    "commission": 0.00,      # USD/lot round turn, UNVERIFIED
}

SL_FIXED, SL_ATR, SL_TRAIL, SL_BE_TRAIL, SL_PARTIAL_BE = 0, 1, 2, 3, 4


def load_rulebook(path: str | Path) -> dict:
    with open(path) as f:
        rb = yaml.safe_load(f)
    required = (
        "firm", "initial_balance", "p1_target_pct", "p2_target_pct",
        "daily_dd_pct", "max_dd_pct", "min_trading_days", "profit_split",
        "payout_days", "leverage_eval", "leverage_funded", "fee_usd",
        "contract_oz_per_lot", "lot_step", "min_lot",
    )
    missing = [k for k in required if k not in rb]
    if missing:
        raise ValueError(f"rulebook {path} missing fields: {missing}")
    return rb


def unverified_fields(rb: dict) -> list[str]:
    return [k[:-9] for k in rb if k.endswith("_verified") and not rb[k]]


# ---------------------------------------------------------------------------
# Bar-level account kernel
# ---------------------------------------------------------------------------

@njit(cache=True)
def simulate_account(
    op, hi, lo, cl, sig, atr, is_eod, swap_mult, day_idx,
    sl_mode, sl_value, trail_mult, partial_r, tp_r,
    risk_cash, spread, swap_per_oz, slippage, commission_per_oz,
    rb_initial, rb_p1_target, rb_p2_target, rb_daily_dd, rb_max_dd,
    rb_min_days, rb_lev_eval, rb_lev_funded, rb_split, rb_payout_days,
    rb_fee, rb_contract_oz, rb_lot_step, rb_min_lot,
    day_seen,
):
    """One full P1 -> P2 -> funded chain over the bar slice.

    day_idx[t] is the trading-day number of bar t (0,0,0,1,1,...);
    day_seen is an int8 scratch array of length > max(day_idx), reused across
    phases (reset on phase change). Exports a flat tuple; see
    run_account() for the readable wrapper.
    """
    n = op.shape[0]
    max_days = day_seen.shape[0]

    phase = 1
    balance = rb_initial
    entry_eff = 0.0
    entry_i = -1
    stop = 0.0
    target = 0.0
    oz = 0.0
    d = 0.0
    pos = 0
    partial_pending = False
    be_active = False

    phase_start_bar = 0
    phase_start_day = 0
    n_traded_days = 0
    daily_ref = rb_initial
    floor = rb_initial * (1.0 - rb_max_dd)
    funded_start_day = -1
    payout_anchor_bal = rb_initial
    net_profit = -rb_fee

    n_trades = 0
    n_long = 0
    n_short = 0
    n_wins = 0
    n_payouts = 0
    n_daily_breaches = 0
    n_max_breaches = 0
    n_skipped_margin = 0
    n_skipped_lots = 0
    pass_bar = -1
    funded_bar = -1
    end_bar = -1
    end_reason = 0  # 0=window end, 1=daily dd, 2=max dd
    # fee is charged at each P1 start: once here (one cycle per bar-level run)

    eq = balance
    t = 0
    while t < n:
        # -- swap on first bar after an overnight hold -------------------
        if pos != 0 and t > 0 and is_eod[t - 1] == 1:
            swap_cost = swap_per_oz * swap_mult[t] * oz
            balance -= swap_cost

        # -- entries first: fill at open[t], margin-guarded sizing -------
        if pos == 0 and sig[t] != 0 and not np.isnan(atr[t]) and atr[t] > 0.0:
            if sig[t] > 0:
                fill = op[t] + spread / 2.0 + slippage
            else:
                fill = op[t] - spread / 2.0 - slippage
            if sl_mode == 0:
                dist = sl_value
            else:
                dist = sl_value * atr[t]
            if dist <= 0.0:
                dist = 1e-9
            stop = fill - sig[t] * dist
            d = dist + spread + 2.0 * slippage + commission_per_oz
            oz_target = risk_cash / d
            lots = oz_target / rb_contract_oz
            lots = np.floor(lots / rb_lot_step) * rb_lot_step
            if lots < rb_min_lot:
                n_skipped_lots += 1
            else:
                oz = lots * rb_contract_oz
                lev = rb_lev_funded if phase == 3 else rb_lev_eval
                notional = fill * oz
                free = balance
                required = notional / lev
                if required > 0.9 * free:
                    n_skipped_margin += 1
                    oz = 0.0
                else:
                    if tp_r > 0.0:
                        target = fill + sig[t] * tp_r * d
                    elif sig[t] > 0:
                        target = 1.0e18
                    else:
                        target = -1.0e18
                    pos = 1 if sig[t] > 0 else -1
                    entry_eff = fill
                    entry_i = t
                    partial_pending = False
                    be_active = False
                    if pos > 0:
                        n_long += 1
                    else:
                        n_short += 1
                    di = day_idx[t]
                    if di < max_days and day_seen[di] == 0:
                        day_seen[di] = 1
                        n_traded_days += 1
                    n_trades += 1

        # -- exit handling for a held position ----------------------------
        if pos != 0:
            hit = False
            exit_px = 0.0
            if (pos > 0 and op[t] <= stop) or (pos < 0 and op[t] >= stop):
                exit_px = op[t]
                hit = True
            else:
                if partial_pending:
                    partial_pending = False
                    if pos > 0:
                        pxf = op[t] - spread / 2.0 - slippage
                    else:
                        pxf = op[t] + spread / 2.0 + slippage
                    balance += pos * (pxf - entry_eff) * (oz * 0.5)
                    oz *= 0.5
                if pos > 0:
                    if lo[t] <= stop:
                        exit_px = stop
                        hit = True
                    elif hi[t] >= target:
                        exit_px = target
                        hit = True
                else:
                    if hi[t] >= stop:
                        exit_px = stop
                        hit = True
                    elif lo[t] <= target:
                        exit_px = target
                        hit = True
            if hit:
                if pos > 0:
                    exit_eff = exit_px - spread / 2.0 - slippage
                else:
                    exit_eff = exit_px + spread / 2.0 + slippage
                pnl = pos * (exit_eff - entry_eff) * oz
                balance += pnl
                if pnl > 0.0:
                    n_wins += 1
                pos = 0
                oz = 0.0
                partial_pending = False
                be_active = False

        # -- close-based updates: affect later bars only ------------------
        if pos != 0 and not np.isnan(atr[t]) and atr[t] > 0.0:
            close_profit = pos * (cl[t] - entry_eff)
            if sl_mode == SL_TRAIL:
                if pos > 0:
                    cand = cl[t] - trail_mult * atr[t]
                    if cand > stop:
                        stop = cand
                else:
                    cand = cl[t] + trail_mult * atr[t]
                    if cand < stop:
                        stop = cand
            elif sl_mode == SL_BE_TRAIL:
                if not be_active and close_profit >= partial_r * d:
                    be_active = True
                    stop = entry_eff
                if be_active:
                    if pos > 0:
                        cand = cl[t] - trail_mult * atr[t]
                        if cand > stop:
                            stop = cand
                    else:
                        cand = cl[t] + trail_mult * atr[t]
                        if cand < stop:
                            stop = cand
            elif sl_mode == SL_PARTIAL_BE:
                if not partial_pending and not be_active and close_profit >= partial_r * d:
                    partial_pending = True
                    be_active = True
                    stop = entry_eff

        # -- equity, daily-DD and static max-DD checks --------------------
        eq = balance
        if pos != 0:
            eq += pos * (cl[t] - entry_eff) * oz

        if eq <= floor:
            n_max_breaches += 1
            end_bar = t
            end_reason = 2
            break

        if daily_ref - eq >= rb_daily_dd * (rb_initial if rb_initial < daily_ref else daily_ref):
            n_daily_breaches += 1
            end_bar = t
            end_reason = 1
            break

        # -- EOD: set next-day reference; pass checks ---------------------
        if is_eod[t] == 1:
            daily_ref = balance if balance > eq else eq

        # -- phase progression --------------------------------------------
        target_pct = rb_p1_target if phase == 1 else rb_p2_target
        if phase < 3:
            if eq >= rb_initial * (1.0 + target_pct) and n_traded_days >= rb_min_days:
                if phase == 1:
                    phase = 2
                    pass_bar = t
                else:
                    phase = 3
                    pass_bar = t
                    funded_bar = t
                    funded_start_day = day_idx[t] + 1
                balance = rb_initial
                eq = balance
                pos = 0
                oz = 0.0
                phase_start_bar = t + 1
                phase_start_day = day_idx[t] + 1
                n_traded_days = 0
                daily_ref = rb_initial
                floor = rb_initial * (1.0 - rb_max_dd)
                payout_anchor_bal = rb_initial
                for k in range(max_days):
                    day_seen[k] = 0
                t += 1
                continue
        else:
            if day_idx[t] >= funded_start_day and (day_idx[t] - funded_start_day) % rb_payout_days == rb_payout_days - 1 and is_eod[t] == 1:
                profit = balance - payout_anchor_bal
                if profit > 0.0:
                    pay = profit * rb_split
                    if n_payouts == 0:
                        pay += rb_fee  # refundable fee back at first payout
                    net_profit += pay
                    n_payouts += 1
                    balance -= pay
                    eq -= pay
                payout_anchor_bal = balance

        t += 1

    # calendar days from day_idx
    start_day = day_idx[0] if n > 0 else 0
    end_day = day_idx[end_bar] if end_bar >= 0 else (day_idx[n - 1] if n > 0 else 0)
    if pass_bar >= 0:
        pass_day = day_idx[pass_bar] - start_day
    else:
        pass_day = end_day - start_day  # never passed: contributes full span
    if funded_bar >= 0:
        funded_day = day_idx[funded_bar] - start_day
    else:
        funded_day = end_day - start_day

    return (
        phase, balance, net_profit, n_trades, n_long, n_short, n_wins,
        n_payouts, n_daily_breaches, n_max_breaches, n_skipped_margin,
        n_skipped_lots, pass_bar, pass_day, funded_bar, funded_day,
        end_bar, end_reason, end_day - start_day, n_traded_days,
    )


def run_account(df, sig, atr, rulebook: dict, costs: dict, sl_cfg: dict,
                risk_cash: float, reset_offset_hours: int | None = None):
    """Readable wrapper around simulate_account.

    sl_cfg: {mode, value, trail_mult, partial_r, tp_r}
    Returns a dict of the account-level exports (section 11.4 / 15).
    """
    from btcore import as_arrays, is_eod_mask, swap_multiplier

    op, hi, lo, cl = as_arrays(df)
    n = len(df)
    if reset_offset_hours is None:
        reset_offset_hours = int(rulebook.get("reset_offset_hours", 0))
    is_eod = is_eod_mask(df.index, reset_offset_hours)
    swap_mult = swap_multiplier(df, is_eod)
    day_idx = np.concatenate(([0], np.cumsum(is_eod[:-1]))).astype(np.int32)
    day_seen = np.zeros(int(day_idx.max()) + 2, dtype=np.int8)

    res = simulate_account(
        op, hi, lo, cl,
        np.ascontiguousarray(sig, dtype=np.int8),
        np.ascontiguousarray(atr, dtype=np.float64),
        is_eod, swap_mult, day_idx,
        sl_cfg["mode"], sl_cfg["value"], sl_cfg.get("trail_mult", 0.0),
        sl_cfg.get("partial_r", 0.0), sl_cfg["tp_r"],
        risk_cash,
        costs["spread"], -costs["swap"], costs["slippage"],
        costs["commission"] / rulebook["contract_oz_per_lot"],
        rulebook["initial_balance"], rulebook["p1_target_pct"],
        rulebook["p2_target_pct"], rulebook["daily_dd_pct"],
        rulebook["max_dd_pct"], rulebook["min_trading_days"],
        rulebook["leverage_eval"], rulebook["leverage_funded"],
        rulebook["profit_split"], rulebook["payout_days"],
        rulebook["fee_usd"], rulebook["contract_oz_per_lot"],
        rulebook["lot_step"], rulebook["min_lot"],
        day_seen,
    )
    keys = (
        "phase", "balance", "net_profit", "n_trades", "n_long", "n_short",
        "n_wins", "n_payouts", "n_daily_breaches", "n_max_breaches",
        "n_skipped_margin", "n_skipped_lots", "pass_bar", "pass_day",
        "funded_bar", "funded_day", "end_bar", "end_reason",
        "calendar_days", "n_traded_days",
    )
    out = dict(zip(keys, res))
    out["firm"] = rulebook["firm"]
    out["unverified_fields"] = unverified_fields(rulebook)
    return out


# ---------------------------------------------------------------------------
# Daily-granularity Monte Carlo chain (section 11.3)
# ---------------------------------------------------------------------------

@njit(cache=True)
def mc_paths(
    pnl,   # (N, D) float64 bootstrapped daily PnL paths
    rb_initial, rb_p1_target, rb_p2_target, rb_daily_dd, rb_max_dd,
    rb_min_days, rb_split, rb_payout_days, rb_fee, window_days,
    out_payouts, out_net, out_days_pass, out_days_funded,
    out_breaches,
):
    """Chained P1 -> P2 -> funded over each bootstrapped daily-PnL path.

    Daily-granularity checks per section 11.3: EOD reference
    max(balance, equity), conservative min(initial, ref) denominator, static
    max-DD floor. Payouts every payout_days in funded; fee charged at each
    P1 start; refund added back at first payout. A path that never passes P1
    contributes the window cap to days-to-pass (no NaNs).
    """
    n_paths = pnl.shape[0]
    D = pnl.shape[1]
    floor = rb_initial * (1.0 - rb_max_dd)

    for p in range(n_paths):
        phase = 1
        bal = rb_initial
        net = -rb_fee  # fee charged at the first P1 start
        n_payouts = 0
        days_in_phase = 0
        traded_days = 0
        n_breaches = 0
        days_pass = window_days
        days_funded = window_days
        ref = rb_initial
        anchor = rb_initial
        funded_start = -1

        for d in range(D):
            eq = bal + pnl[p, d]
            days_in_phase += 1
            if eq != bal:
                traded_days += 1

            # daily breach: ref from prior EOD max(balance, equity)
            if ref - eq >= rb_daily_dd * (rb_initial if rb_initial < ref else ref):
                n_breaches += 1
                if eq <= floor:
                    n_breaches += 1
                # cycle fails; fresh P1 starts, fee charged, window keeps running
                phase = 1
                bal = rb_initial
                net -= rb_fee
                days_in_phase = 0
                traded_days = 0
                ref = rb_initial
                anchor = rb_initial
                funded_start = -1
                continue

            # static max-DD floor
            if eq <= floor:
                n_breaches += 1
                phase = 1
                bal = rb_initial
                net -= rb_fee
                days_in_phase = 0
                traded_days = 0
                ref = rb_initial
                anchor = rb_initial
                funded_start = -1
                continue

            bal = eq

            if phase < 3:
                target_pct = rb_p1_target if phase == 1 else rb_p2_target
                if bal >= rb_initial * (1.0 + target_pct) and traded_days >= rb_min_days:
                    if phase == 1:
                        days_pass = days_in_phase
                        phase = 2
                    else:
                        days_funded = d
                        phase = 3
                        funded_start = d + 1
                    # fresh account for the next phase; no fee (fee is per P1 start)
                    bal = rb_initial
                    days_in_phase = 0
                    traded_days = 0
                    ref = rb_initial
                    anchor = rb_initial
            else:
                if d >= funded_start and (d - funded_start) % rb_payout_days == rb_payout_days - 1:
                    profit = bal - anchor
                    if profit > 0.0:
                        pay = profit * rb_split
                        if n_payouts == 0:
                            pay += rb_fee  # refundable fee back at first payout
                        net += pay
                        n_payouts += 1
                        bal -= pay
                    anchor = bal

            # EOD reference: daily MC books each day's MTM pnl as realized,
            # so equity == balance at EOD (declared approximation, section 11.3)
            ref = bal

        out_payouts[p] = n_payouts
        out_net[p] = net
        out_days_pass[p] = days_pass
        out_days_funded[p] = days_funded
        out_breaches[p] = n_breaches


def run_mc(daily_pnl_paths: np.ndarray, rulebook: dict, window_days: int = 180):
    """Vectorized wrapper. daily_pnl_paths: (N, D) float64 (bootstrapped)."""
    n, _ = daily_pnl_paths.shape
    out = {
        "n_payouts": np.zeros(n, dtype=np.int64),
        "net_profit": np.zeros(n, dtype=np.float64),
        "days_to_pass": np.zeros(n, dtype=np.int64),
        "days_to_funded": np.zeros(n, dtype=np.int64),
        "n_breaches": np.zeros(n, dtype=np.int64),
    }
    mc_paths(
        np.ascontiguousarray(daily_pnl_paths, dtype=np.float64),
        rulebook["initial_balance"], rulebook["p1_target_pct"],
        rulebook["p2_target_pct"], rulebook["daily_dd_pct"],
        rulebook["max_dd_pct"], rulebook["min_trading_days"],
        rulebook["profit_split"], rulebook["payout_days"], rulebook["fee_usd"],
        window_days,
        out["n_payouts"], out["net_profit"], out["days_to_pass"],
        out["days_to_funded"], out["n_breaches"],
    )
    out["firm"] = rulebook["firm"]
    return out
