# Funded Trading Plus (FT+) — $10,000 EA + News Rulebook

> **Entity:** Funded Trading Plus (UK, est. 2021).
> **Rules last checked:** official help centre, 2026-12-05.
> **EAs:** allowed (no grid / arbitrage / tick-scalping).
> **News:** allowed in evaluation and funded, with **no fixed time window**;
> a discretionary risk-policy review can still penalise abusive sub-minute,
> very-high-margin news trades.
> Anything marked `ESTIMATE` comes from a named independent tracker (the firm's
> pricing page was unavailable); anything marked `UNVERIFIED` is a declared
> modelling assumption, not a settled firm rule.

## 1. Firm snapshot

| Item | Value |
|------|-------|
| Platforms | MT5, Match-Trader |
| Instruments | FX, metals, indices, energies, crypto CFDs |
| $10K programs | **Instant**, **1-Step Express**, **2-Step Classic** |
| Swap | Swap-free on the Classic program |
| Allocation cap | 1 active account, capped at $100K (Classic) |

### Account lineup at $10,000

| Program | Type | Target | Daily DD | Max DD | Min days | Consistency | Fee (10K) |
|---------|------|--------|----------|--------|----------|-------------|-----------|
| **Instant** | Instant funding | None | 6% | 6% fixed-$ trail, capped at initial | `UNVERIFIED` | `UNVERIFIED` | ~$429 `ESTIMATE` |
| **1-Step Express** | 1 phase | 10% | 4% | 6% fixed-$ trail, capped at initial | **None** | `UNVERIFIED` | ~$99 `ESTIMATE` |
| **2-Step Classic** | 2 phases | 7% / 7% | 4% | 8% static | None | 35% eval / 50% funded | ~$89 `ESTIMATE` |

> **Trailing-DD convention.** FT+ "relative" trailing is modelled as a
> **fixed-dollar trail floored at the initial balance**:
> `floor = min(HWM − rate × initial_balance, initial_balance)`. At $10K:
> `floor = min(HWM − $600, $10,000)` for the 6% products. The floor never moves
> down and stops at $10,000 once the account is $600 in profit.
>
> **Fee caveat.** The official compare-challenges and instant-funding pricing
> pages returned **HTTP 403** on 2026-12-05. The 10K fees above are from
> independent trackers (propanalyse and others, cross-checked 31 Oct 2026) and
> are marked `ESTIMATE`; confirm at checkout.

## 2. Official sources

- `help.fundedtradingplus.com/2-step-classic-program-information/`
- `help.fundedtradingplus.com/1-step-express-program-information/`
- `help.fundedtradingplus.com/instant-program-information/`
- `help.fundedtradingplus.com/ft-leverage/`
- `help.fundedtradingplus.com/consistency-rule/`
- `help.fundedtradingplus.com/risk-review-policy/`
- `fundedtradingplus.com/prop-trading-challenges/` (403 on 2026-12-05)

## 3. Common rules (all programs)

### 3.1 EA / automation

- **Allowed**, including third-party EAs, provided the strategy is your own.
- **Forbidden:** arbitrage, **grid**, **tick scalping**, and using EAs to
  **copy or hedge across FT+ accounts**.
- Copying is allowed **only between your own accounts**.
- No published EA add-on fee and no pre-approval stated.

### 3.2 News, holding, conduct

- **News trading:** allowed in challenge and funded. **No fixed window.**
- **Risk-policy review:** a very short, very-high-margin news trade can be
  penalised (firm example: ~90% margin held 10 seconds is not acceptable; a
  modest position held ~30 minutes is fine).
- **Weekend / overnight holding:** allowed (except Instant, see §6).
- **Hedging:** allowed **inside one account**; banned **across accounts**.
- **Stop-loss:** not required.
- **Inactivity:** at least one opened **and closed** trade every **30 days** or
  the account is hard-breached; email warning 7 days before.
- **Scalping:** normal scalping allowed; tick scalping banned.

### 3.3 Payouts

| Item | Value |
|------|-------|
| Classic first withdrawal | **10 calendar days** after funded-account creation |
| Classic subsequent | every **10 days** |
| Classic minimum | **1% of initial = $100** |
| Split | **80%** standard; **90%** after 20% funded profit or with checkout add-on |
| Classic consistency at payout | **50%**; resets after each withdrawal |
| Fee refund | Not refundable |
| Scaling | At **20%** profit: $10K → $12K (balance required $12,000) |
| 1-Step Express payout | **Day 0 (immediately)**, then every **7 days**, min **$50**, 80% split |
| Instant payout | every **7 days**, min **$50**, 80% split, profit required |

## 4. 2-Step Classic ($10,000)

The most rule-stable of the three; model this if you need a static floor.

### 4.1 Parameters

| Parameter | Phase 1 | Phase 2 | Funded |
|-----------|---------|---------|--------|
| Profit target | **7% = $700** | **7% = $700** | None |
| Daily loss | **4% = $400** | 4% = $400 | 4% = $400 |
| Daily basis | prior day's **closed balance** | prior day's closed balance | prior day's closed balance |
| Daily reset | **23:59 server** | 23:59 server | 23:59 server |
| Max loss | **8% = $800 static** | 8% = $800 static | 8% = $800 static |
| Drawdown floor | $9,200 | $9,200 | $9,200 |
| Per-symbol loss | **3% = $300 hard breach** | $300 hard breach | $300 hard breach |
| Consistency | **35%** | **35%** | **50%** |
| Min trading days | None | None | None |
| Time limit | None | None | None |

**Leverage (Classic):** FX 1:50; gold/silver 1:20; indices 1:20; energy 1:5;
crypto 1:2.

### 4.2 Formulas

```text
# Daily drawdown (Classic)
daily_ref    = balance_at_previous_23:59_server
daily_breach = (daily_ref - equity) >= 0.04 * 10_000   # $400

# Max drawdown (static)
max_floor    = 10_000 * (1 - 0.08) = 9_200
max_breach   = equity <= 9_200

# Per-symbol loss (hard breach, every phase)
symbol_loss   = balance_at_16:59_EST_prev_day - equity_of_that_symbol
symbol_breach = symbol_loss >= 0.03 * 10_000 = $300
# Multiple simultaneous trades on the same instrument count as ONE.

# Consistency
best_day_share = best_day_profit / total_profit
consistency_ok = best_day_share <= (0.35 in eval, 0.50 funded)
```

**Per-symbol note:** measured on **equity**, based on the **balance at 16:59
EST the prior day**, and it is a **hard breach** in **every** phase. Aggregate
all open+closed exposure per instrument per day.

### 4.3 Backtest notes

- Daily loss is from **prior-day closed balance**, reset 23:59 server.
- The 3% per-symbol limit is the rule most likely to break a multi-position
  gold EA; aggregate same-symbol trades.
- Consistency **blocks passing/payout**, not the account.
- No news window; apply a discretionary haircut only to sub-minute news scalps.

## 5. 1-Step Express ($10,000)

### 5.1 Parameters

| Parameter | Value |
|-----------|-------|
| Evaluation | 1 phase |
| Profit target | **10% = $1,000** |
| Daily loss | **4% = $400** |
| Daily basis | prior day's **closed balance**, reset 23:59 server |
| Max loss | **6% fixed-$ trailing, capped at initial** |
| Trail amount | **$600** (`floor = min(HWM − 600, 10_000)`) |
| Min trading days | **None** (official: "no minimum trading days required") |
| Time limit | None |
| Consistency | `UNVERIFIED` |
| Stop-loss required | **No** |
| Leverage (FX) | **1:30** |
| First payout | **Day 0**, then every **7 days**, min **$50** |
| Inactivity | 30 days (open + close) |

### 5.2 Drawdown formulas

```text
hwm          = max(initial, highest balance)        # balance-based
max_floor    = min(hwm - 0.06 * 10_000, 10_000)     # floor never below 9,400
max_breach   = equity <= max_floor

daily_ref    = balance at previous 23:59 server
daily_breach = (daily_ref - equity) >= 0.04 * 10_000   # $400
```

> The official 1-Step page confirms the trail locks at the starting balance
> once the account is $600 in profit, so the capped fixed-$ form above is
> correct; no further confirmation is needed for the trail form.

### 5.3 Backtest notes

- 1 phase only; no Phase 2.
- Trailing floor is non-decreasing and caps at $10,000.
- No stop-loss requirement, but the kernel still attaches one per repository
  convention.
- Min trading days = **none** (official). `UNVERIFIED` consistency: run both
  "none" and a conservative 50% variant and record which was used.
- Max loss trails then locks at the starting balance once the account is $600
  in profit (confirms the capped fixed-$ form).

## 6. Instant ($10,000)

### 6.1 Parameters

| Parameter | Value |
|-----------|-------|
| Type | Instant funding (no evaluation) |
| Profit target | None |
| Daily loss | **6% = $600** |
| Daily basis | **higher of prior-day closed balance or equity at 17:00 EST** |
| Max loss | **6% fixed-$ trailing, capped at initial** |
| Trail amount | **$600** (`floor = min(HWM − 600, 10_000)`) |
| Min trading days | `UNVERIFIED` |
| Consistency | `UNVERIFIED` |
| Minimum withdrawal | **$50** |
| First payout | day 1 (profit required), every **7 days** |
| Leverage (FX) | **1:30** |
| Fee (10K) | ~$429 `ESTIMATE` |
| Weekend holding | **Not allowed** — close by **16:30 EST Friday**; auto-closed |
| Swap | Swap-free |

### 6.2 Drawdown model

```text
hwm          = max(initial, highest balance)
max_floor    = min(hwm - 0.06 * 10_000, 10_000)     # floor never below 9,400
max_breach   = equity <= max_floor

# Daily reset is 17:00 EST (not 23:59 server as on Classic)
daily_ref    = max(prior_day_closed_balance, equity_at_17:00_EST)
daily_breach = (daily_ref - equity) >= 0.06 * 10_000   # $600
```

### 6.3 Backtest notes

- No profit target; this is a funded-only simulation.
- **Force-flat before 16:30 EST Friday**; do not carry the weekend.
- Use the 17:00 EST daily reset for the daily-loss reference.
- Model the $50 minimum withdrawal, 7-day cycle, 80% split.
- Traders keep the same 6% trailing envelope; do not add a target.

## 7. Verification status

| Field | Status | Action |
|-------|--------|--------|
| Classic targets/DD/consistency | `RESOLVED` | Official 2-Step Classic help page. |
| Classic leverage by asset | `RESOLVED` | Official FT leverage page. |
| 1-Step Express target / daily / max | `RESOLVED` | Official 1-Step Express help page (10% / 4% / 6% trailing). |
| 1-Step Express fixed-$ cap form | `RESOLVED` | Official page: trail locks at starting balance after $600 profit. |
| 1-Step Express min trading days | `RESOLVED` | Official: none required. |
| 1-Step Express first payout + leverage | `RESOLVED` | Official page: Day 0 then 7-day cycle; FX 1:30. |
| 1-Step Express consistency | `UNVERIFIED` | Confirm in dashboard/support. |
| Instant daily / max / min withdrawal | `RESOLVED` | Official Instant help page (6% / 6% trailing / $50). |
| Instant daily reset 17:00 EST | `RESOLVED` | Official Instant page. |
| Instant no weekend holding | `RESOLVED` | Official Instant page (16:30 EST Friday). |
| Instant first-payout timing / consistency | `UNVERIFIED` | Confirm in dashboard/support. |
| All 10K fees | `ESTIMATE` | Official compare page 403; independent trackers only. |
| Relative-trailing exact reference | `RESOLVED` | Official page: locks at starting balance. |
| Inactivity (1-Step/Instant) | `UNVERIFIED` | Classic = 30 days; others confirm. |

## 8. Backtest preset (JSON)

```json
{
  "firm": "funded_trading_plus",
  "as_of": "2026-12-05",
  "account_size": 10000,
  "profitable_day_threshold": 50,
  "programs": {
    "2step_classic": {
      "fee": 89,
      "fee_verified": "ESTIMATE",
      "phases": [
        {"name": "P1", "target": 700, "daily_dd": 400, "daily_basis": "prior_day_closed_balance", "reset": "23:59_server", "max_dd": 800, "max_dd_type": "static", "min_profitable_days": 0, "consistency": 0.35, "symbol_loss_limit": 300},
        {"name": "P2", "target": 700, "daily_dd": 400, "daily_basis": "prior_day_closed_balance", "reset": "23:59_server", "max_dd": 800, "max_dd_type": "static", "min_profitable_days": 0, "consistency": 0.35, "symbol_loss_limit": 300},
        {"name": "FUNDED", "target": 0, "daily_dd": 400, "daily_basis": "prior_day_closed_balance", "reset": "23:59_server", "max_dd": 800, "max_dd_type": "static", "min_profitable_days": 0, "consistency": 0.50, "symbol_loss_limit": 300}
      ],
      "leverage": {"fx": 50, "metals": 20, "indices": 20, "energies": 5, "crypto": 2},
      "news": {"eval": "allowed", "funded": "allowed", "window_min": 0},
      "ea": {"eval": "allowed", "funded": "allowed", "addon": false},
      "payout": {"split": 0.80, "first_day": 10, "cycle_days": 10, "min": 100, "refund": false},
      "inactivity_days": 30
    },
    "1step_express": {
      "fee": 99,
      "fee_verified": "ESTIMATE",
      "phases": [
        {"name": "P1", "target": 1000, "daily_dd": 400, "daily_basis": "prior_day_closed_balance", "reset": "23:59_server", "max_dd": 600, "max_dd_type": "trail_fixed_amount_capped_at_initial", "trail_amount": 600, "min_profitable_days": 0, "min_days_verified": "RESOLVED_none", "consistency": null, "consistency_verified": "UNVERIFIED"}
      ],
      "leverage": {"fx": 30},
      "news": {"eval": "allowed", "funded": "allowed", "window_min": 0},
      "ea": {"eval": "allowed", "funded": "allowed", "addon": false},
      "payout": {"split": 0.80, "first_day": 0, "cycle_days": 7, "min": 50, "refund": false},
      "inactivity_days": 30
    },
    "instant": {
      "fee": 429,
      "fee_verified": "ESTIMATE",
      "phases": [
        {"name": "FUNDED", "target": 0, "daily_dd": 600, "daily_basis": "max_prior_close_and_1700_EST_equity", "reset": "17:00_EST", "max_dd": 600, "max_dd_type": "trail_fixed_amount_capped_at_initial", "trail_amount": 600, "min_profitable_days": 0, "consistency": null}
      ],
      "leverage": {"fx": 30},
      "news": {"eval": "allowed", "funded": "allowed", "window_min": 0},
      "ea": {"eval": "allowed", "funded": "allowed", "addon": false},
      "payout": {"split": 0.80, "first_day": 0, "cycle_days": 7, "min": 50, "refund": false},
      "weekend_hold": false,
      "weekend_flat_by": "16:30_EST_Friday",
      "swap_free": true
    }
  }
}
```

## 9. Backtest implementation checklist

- [ ] Model daily loss from **prior-day closed balance**, reset 23:59 server
      (Instant: 17:00 EST, higher of prior close/equity).
- [ ] Model **3% per-symbol equity loss** as a hard breach (Classic); aggregate
      same-symbol trades.
- [ ] Apply **35% consistency** in P1/P2 and **50%** funded (Classic).
- [ ] Classic: static **$9,200** floor.
- [ ] 1-Step Express: **10% target / 4% daily / $600 capped trail**.
- [ ] Instant: **6% daily / $600 capped trail / no target / $50 min**.
- [ ] Instant: force-flat by **16:30 EST Friday**; no weekend holding.
- [ ] Enforce 30-day inactivity (open + close).
- [ ] Do **not** add a news window; apply a discretionary risk haircut only for
      sub-minute news scalpers.
- [ ] Record all `UNVERIFIED` fields in the run manifest.
