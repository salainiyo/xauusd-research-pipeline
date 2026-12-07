# City Traders Imperium (CTI) — $10,000 EA + News Rulebook

> **Entity:** City Traders Imperium (Comoros Union, est. 2018).
> **Rules last checked:** official program pages + EA rules, 2026-12-05.
> **EAs:** 1-Step accepts **any** EA, including bought/third-party; the
> 2-Step/Instant/Direct accept **your own** EA (source code on request).
> **News:** allowed on every program with **no time-window restrictions**.
> Anything marked `UNVERIFIED` below is a declared modelling assumption.

## 1. Firm snapshot

| Item | Value |
|------|-------|
| Platforms | MT5, cTrader (+$10), Match-Trader; US clients TradingView only |
| Instruments | FX, metals, indices, energies, crypto |
| $10K programs | **Instant**, **Direct Funding**, **1-Step Challenge**, **2-Step Challenge** |
| Scaling cap | $200K per account, $400K total |
| Hedging | Cross-account and opposite positions on correlated symbols **banned**; same-account hedging **not expressly allowed** → model as prohibited |

### Account lineup at $10,000

| Program | Type | Target | Daily DD | Max DD | Min profitable days | Consistency | Fee (10K) |
|---------|------|--------|----------|--------|---------------------|-------------|-----------|
| **Instant** | Instant funding | None | **None** | **6% static from starting balance** | `UNVERIFIED` | 20% (scaling) | **$259** |
| **Direct Funding** | Instant-style | None | **None** | **6% static from initial** | `UNVERIFIED` | 20% (scaling) | **$399** |
| **1-Step** | 1 phase | **8%** | **None** | **5% trailing (balance)** | **3** | **None** | **$79** |
| **2-Step** | 2 phases | **10% / 5%** | **5%** | **10% static** | **3 per phase** | **None** | **$99** |

> **Instant / Direct size mechanics (important).** The $10K Instant product
> starts at a **$5,000** balance and is **fully funded at $10,000** (the headline
> size is the funded balance). Its **6% static max loss is $300 = 6% of the
> $5,000 starting balance**. The $10K **Direct** product runs on the full
> **$10,000** initial balance and its 6% max loss is **$600**. Do not use the same
> floor for both.
>
> **Leverage (secondary sources).** The official CTI program pages do not
> publish a leverage table. Independent trackers (truebroker, LuxAlgo, prop
> firm listings) and CTI's own blog agree on: **FX 1:30** (1-Step and 2-Step),
> **metals / indices / energy 1:10** (a few trackers show 1:20 for older
> cohorts), **crypto 1:2** (a few trackers say 1:1). Instant / Direct are
> covered by the same table. Tagged `ESTIMATE`; confirm in the dashboard.

## 2. Official sources

- `citytradersimperium.com/1-step-challenge/`
- `citytradersimperium.com/2-step-challenge/`
- `citytradersimperium.com/instant-funding/`
- `citytradersimperium.com/direct-funding/`
- `citytradersimperium.com/ea-trading-rules/`
- CTI help centre: drawdown, stop-loss, news, prohibited practices, payouts

## 3. Common rules (all programs)

### 3.1 EA / automation

| Program | EAs accepted | Martingale | Source code |
|---------|--------------|-----------|-------------|
| 1-Step | Any EA, incl. bought/third-party | **Allowed** | Not needed |
| 2-Step | Your own EA | Not allowed | On request |
| Instant | Your own EA | Not allowed | On request |
| Direct | Your own EA | Not allowed | On request |

**House rules on every account:**

- **Visible stop-loss within 60 seconds** of opening; otherwise the system
  closes the trade (soft breach) and the account continues. Stealth
  stop-losses banned.
- Strategies must make money from **market moves, not the feed**.
- **Banned:** price-feed delay/error exploitation, rollover scalping, news-gap
  arbitrage, HFT/tick scalping, emulators, latency/reverse/hedge arbitrage,
  **grid** (official EA article bans it on all programs), **bracketing**,
  cross-account hedging, opposite positions on correlated symbols, and putting
  the whole drawdown on one idea.
- Third-party EA: email support before starting; keep it to your own accounts.

### 3.2 News, holding, conduct

- **News trading:** allowed with **no time-window restrictions** on 1-Step,
  2-Step, Instant and Direct.
- **Overnight / weekend:** allowed on every program.
- **Hedging:** cross-account and opposite-correlated banned; same-account not
  expressly permitted.
- **Inactivity:** accounts close after **30 days** without a trade.
- **KYC:** required after passing, or at the first payout milestone.
- **Devices:** up to **2** (1 PC/laptop + 1 mobile); VPS must be pre-approved;
  no VPN/proxy/IP-masking.

### 3.3 Payouts (1-Step / 2-Step)

| Item | Value |
|------|-------|
| First payout | **after 7 days** |
| Subsequent | last 5 days of each month; immediately once cumulative net profit ≥10%; weekly at VIP Bronze; anytime at Silver |
| Eligibility | **7 winning days** of $12.50–$500+ |
| Minimum request | **$100** |
| Net profit condition | **2% or $100**, whichever is higher |
| Split | **80%**, up to **100%** via VIP ladder |
| Processing | 1–3 days; target within 24 h of approval |
| Commission | **$5/lot** FX & metals; $0.50 indices; $0.05 oil; $0 crypto |
| Crypto withdrawal fee | 5% |

## 4. 1-Step Challenge ($10,000)

The EA-friendliest CTI program.

### 4.1 Parameters

| Parameter | Value |
|-----------|-------|
| Evaluation | 1 phase |
| Profit target | **8% = $800** |
| Daily loss | **None** |
| Max loss | **5% = $500 trailing, balance-based** |
| Drawdown formula | `highest_balance − 0.05 × initial_balance` |
| Withdrawal effect | **`floor -= W`** (confirmed by the official 1-Step page FAQ: the floor drops by the withdrawal amount, keeping the same room) |
| Min profitable days | **3** (day net ≥ 0.5% = $50) |
| Time limit | None |
| Leverage | **FX 1:30**, metals/indices/energy **1:10**, crypto **1:2** (`ESTIMATE`) |
| Consistency | **None** |
| Stop-loss | Required within 60 seconds, visible |
| Martingale | **Allowed** (total risk per trade idea ≤2%) |
| Grid | **Banned** |
| Inactivity | 30 days |

### 4.2 Formulas

```text
# Trailing max drawdown (balance-based, fixed $500)
floor        = highest_balance_ever - 0.05 * 10_000   # -$500
max_breach   = balance <= floor
# No daily drawdown limit.

# Withdrawal effect (resolved): balance -= W; floor -= W
# (the floor drops by the withdrawn amount, so the room is preserved).

# Pass condition
pass = (balance >= 10_000 + 800) AND (profitable_days >= 3)
```

> **`Withdrawal rule` RESOLVED.** The official 1-Step page FAQ says a
> withdrawal lowers both the balance and the floor by the withdrawn amount, so
> the room is preserved. Model `floor -= W`.

> **Leverage.** Not published on the official 1-Step page; the values below
> come from secondary trackers and are tagged `ESTIMATE`. Confirm in the
> dashboard.

## 5. 2-Step Challenge ($10,000)

### 5.1 Parameters

| Parameter | P1 | P2 | Funded |
|-----------|----|----|--------|
| Fee | **$99** | — | — |
| Target | **10% = $1,000** | **5% = $500** | None |
| Daily loss | **5% = $500** | 5% = $500 | 5% = $500 |
| Daily basis | day-start balance; floating counts | same | same |
| Max loss | **10% = $1,000 static** | 10% static | 10% static |
| Min profitable days | **3** | **3** | — |
| Leverage | **FX 1:30**, metals/indices/energy **1:10**, crypto **1:2** (`ESTIMATE`) | same | same |
| EA | Own EA only (source code on request) | Own EA only | Own EA only |
| Martingale / grid | **Prohibited** | Prohibited | Prohibited |
| Consistency | None | None | None |

### 5.2 Formulas

```text
# Daily drawdown (5% of initial, measured on equity, from day-start reference)
daily_ref    = day_start_balance
daily_breach = (daily_ref - equity) >= 0.05 * 10_000   # $500

max_floor    = 10_000 * (1 - 0.10) = 9_000
max_breach   = equity <= 9_000
pass         = (equity >= 10_000 + target) AND (profitable_days >= 3)
```

## 6. Instant ($10,000)

### 6.1 Parameters

| Parameter | Value |
|-----------|-------|
| Type | Instant funding |
| Starting balance | **$5,000**; fully funded at **$10,000** |
| Profit target | None |
| Scale-up target | **$500** (10% of starting) to become fully funded |
| Daily loss | **None** |
| Max loss | **6% static from starting balance = $300** |
| First payout | **5 days** |
| Consistency | **20%** (for scaling) |
| Fee (10K) | **$259** |
| Split | **50%** starting → **70–100%** when funded |
| Leverage | **FX 1:30**, metals/indices/energy **1:10**, crypto **1:2** (`ESTIMATE`) |
| Min trading days | `UNVERIFIED` |
| EA | Own EA only; no martingale |
| Inactivity | 30 days |

### 6.2 Formulas

```text
# Static floor pinned to the $5,000 starting balance
max_floor    = 5_000 * (1 - 0.06) = 4_700     # i.e. -$300
max_breach   = equity <= max_floor
# No daily loss limit.
# Scale-up: equity >= 5_000 + 500 = 5_500
# Scaling consistency: best_day_profit / total_profit <= 0.20.
```

> **Note.** Because the start balance is $5,000 and the funded balance is
> $10,000, pin the drawdown floor to the **$5,000 starting balance** (−$300),
> not the $10,000 headline. Confirm the exact floor reference before modelling.

## 7. Direct Funding ($10,000)

A separate instant-style product on the full $10,000 initial balance.

| Parameter | Value |
|-----------|-------|
| Type | Instant-style direct funding |
| Starting / funded balance | **$10,000** |
| Target | None |
| Scale-up target | **$1,000** (10%) |
| Daily loss | **None** |
| Max loss | **6% static from initial = $600** |
| Consistency | **20%** (for scaling) |
| First payout | on demand from **day 5** |
| Split | **70%** share from day 1, up to **100%** |
| Fee (10K) | **$399** |
| Leverage | **FX 1:30**, metals/indices/energy **1:10**, crypto **1:2** (`ESTIMATE`) |
| EA | Own EA only; no martingale |
| Inactivity | 30 days |

```text
max_floor    = 10_000 * (1 - 0.06) = 9_400     # -$600
max_breach   = equity <= 9_400
# No daily limit. Scale-up: equity >= 11_000.
```

> Direct uses the full $10,000 base (−$600 floor), unlike Instant (−$300 floor on
> $5,000). Do not copy Instant's floor into Direct.

## 8. Verification status

| Field | Status | Action |
|-------|--------|--------|
| 1-Step target / trailing DD / no daily / 3 days | `RESOLVED` | Official 1-Step page. |
| 1-Step withdrawal floor effect | `RESOLVED` | Official 1-Step page FAQ: `floor -= W`. |
| 1-Step leverage | `ESTIMATE` | FX 1:30, metals/indices/energy 1:10, crypto 1:2 (secondary trackers). |
| 2-Step targets / daily / static / 3 days | `RESOLVED` | Official 2-Step page. |
| 2-Step leverage | `ESTIMATE` | FX 1:30, metals/indices/energy 1:10, crypto 1:2 (secondary trackers). |
| EA / grid / martingale / SL / devices | `RESOLVED` | Official EA rules article. |
| Instant max DD ($300 on $5K) / no daily / 20% / 5-day payout / $259 | `RESOLVED` | Official Instant page. |
| Instant scale target $500 / split ramp | `RESOLVED` | Official Instant page. |
| Instant leverage | `ESTIMATE` | Same secondary table (FX 1:30, metals/indices/energy 1:10, crypto 1:2). |
| Instant min days | `UNVERIFIED` | Confirm. |
| Direct max DD ($600 on $10K) / $1,000 scale / no daily / $399 | `RESOLVED` | Official Direct page. |
| Direct leverage | `ESTIMATE` | Same secondary table (FX 1:30, metals/indices/energy 1:10, crypto 1:2). |
| All 10K fees | `PARTIAL` | $79 / $99 / $259 / $399 captured; confirm at checkout. |

## 9. Backtest preset (JSON)

```json
{
  "firm": "city_traders_imperium",
  "as_of": "2026-12-05",
  "account_size": 10000,
  "profitable_day_threshold": 50,
  "programs": {
    "1step": {
      "fee": 79,
      "phases": [
        {"name": "P1", "target": 800, "daily_dd": null, "max_dd": 500, "max_dd_type": "trail_fixed_amount_balance", "trail_amount": 500, "min_profitable_days": 3, "consistency": null}
      ],
      "leverage": {"fx": 30, "metals": 10, "indices": 10, "energies": 10, "crypto": 2, "verified": "ESTIMATE"},
      "news": {"eval": "allowed", "funded": "allowed", "window_min": 0},
      "ea": {"eval": "any", "funded": "any", "addon": false},
      "payout": {"split": 0.80, "first_day": 7, "cycle": "monthly_then_vip", "min": 100, "conditions": "7 winning days; 2% or $100", "refund": false, "withdrawal_floor_drop": "floor_minus_withdrawal"},
      "stop_loss_seconds": 60,
      "hedging": "cross_account_and_correlated_symbols_banned",
      "martingale": "allowed_1step_max_2pct_risk_per_idea",
      "inactivity_days": 30
    },
    "2step": {
      "fee": 99,
      "phases": [
        {"name": "P1", "target": 1000, "daily_dd": 500, "daily_basis": "day_start_balance", "max_dd": 1000, "max_dd_type": "static", "min_profitable_days": 3, "consistency": null},
        {"name": "P2", "target": 500, "daily_dd": 500, "daily_basis": "day_start_balance", "max_dd": 1000, "max_dd_type": "static", "min_profitable_days": 3, "consistency": null},
        {"name": "FUNDED", "target": 0, "daily_dd": 500, "daily_basis": "day_start_balance", "max_dd": 1000, "max_dd_type": "static", "min_profitable_days": 0, "consistency": null}
      ],
      "leverage": {"fx": 30, "metals": 10, "indices": 10, "energies": 10, "crypto": 2, "verified": "ESTIMATE"},
      "ea": {"eval": "own", "funded": "own", "source_code_on_request": true},
      "martingale": "prohibited",
      "grid": "prohibited",
      "min_profitable_days": 3
    },
    "instant": {
      "fee": 259,
      "starting_balance": 5000,
      "funded_balance": 10000,
      "phases": [
        {"name": "FUNDED", "target": 0, "daily_dd": null, "max_dd": 300, "max_dd_type": "static_on_starting_balance", "min_profitable_days": 0, "consistency": 0.20}
      ],
      "payout": {"first_day": 5, "split_start": 0.50, "split_funded_max": 1.00},
      "leverage": {"fx": 30, "metals": 10, "indices": 10, "energies": 10, "crypto": 2, "verified": "ESTIMATE"},
      "ea": {"eval": "own", "funded": "own"},
      "inactivity_days": 30
    },
    "direct": {
      "fee": 399,
      "starting_balance": 10000,
      "phases": [
        {"name": "FUNDED", "target": 0, "daily_dd": null, "max_dd": 600, "max_dd_type": "static", "min_profitable_days": 0, "consistency": 0.20}
      ],
      "payout": {"first_day": 5, "cycle": "on_demand", "split": 0.70, "split_max": 1.00},
      "leverage": {"fx": 30, "metals": 10, "indices": 10, "energies": 10, "crypto": 2, "verified": "ESTIMATE"},
      "ea": {"eval": "own", "funded": "own"},
      "inactivity_days": 30
    }
  }
}
```

## 10. Backtest implementation checklist

- [ ] 1-Step: model 5% **trailing balance** floor (`highest_balance − $500`);
      no daily limit.
- [ ] Model the withdrawal effect as `floor -= W` (room preserved).
- [ ] Require 3 profitable days (≥$50) even if target is hit earlier.
- [ ] Enforce 60-second stop-loss (attach SL at entry in a bar kernel).
- [ ] Forbid hedging; allow martingale only on 1-Step with ≤2% total risk/idea.
- [ ] Model 7 winning days + 2%/$100 before first payout; split 80%.
- [ ] Add $5/lot commission.
- [ ] 2-Step: 10%/5% targets, 5% daily, 10% static, 3 days per phase.
- [ ] Instant: 6% static **on $5,000** (−$300), no daily, 20% consistency.
- [ ] Direct: 6% static **on $10,000** (−$600), no daily, 20% consistency.
- [ ] Do **not** add a news window.
- [ ] Record the `ESTIMATE` leverage (secondary trackers), Instant min-days,
      and the resolved withdrawal effect (`floor -= W`) in the manifest.
