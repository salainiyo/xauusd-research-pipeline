# E8 Markets — $10,000 EA + News Rulebook

> **Entity:** E8 Markets (USA, est. 2021).
> **Rules last checked:** official help centre + base price table, 2026-12-05.
> **EAs:** allowed, including third-party, subject to a **one-strategy-per-user**
> rule (not on futures).
> **News:** unrestricted on **E8 Pro** in both stages; the One and Classic
> products impose their own news conditions (below).
>
> **Lineup caveat.** As of 2026-12-05 E8's current products are **single-phase**.
> There is **no Instant or 2-Step product** in the current lineup. This file
> therefore covers the single-phase family (Pro, Classic, One, Zero, Signature)
> instead of the Instant/1-Step/2-Step split used for the other firms.

## 1. Firm snapshot

| Item | Value |
|------|-------|
| Platforms | MT5, cTrader, Match-Trader, TradeLocker — **no MT4** |
| Instruments | FX, metals, indices, energies, crypto (and perpetual futures) |
| Current products | **E8 Pro**, **E8 Classic**, **E8 One**, **E8 Zero**, **E8 Signature** |
| Product type | **Single-phase** (challenge → funded); no 2-Step/Instant currently |
| Activation fee | **None** on all products |
| Inactivity | One trade placed and closed every **60 days** |

### Product lineup at $10,000

| Product | Type | Target | Daily DD | Max DD | Daily profit cap | Fee (10K) |
|---------|------|--------|----------|--------|------------------|-----------|
| **E8 Pro** | 1 phase | **8%** | **2.5%** | **8% static → initial after first payout** | **2%/day** | **$68** (8%/2.5%/80%) |
| **E8 Classic** | 1 phase | **8%** | **2% (or none)** | **4% static** | — | **$119** (2% daily) / **$129** (no daily) |
| **E8 One** | 1 phase | **6%** | **3%** | **4% dynamic** | — | **$88** (6%/4% DD/80%) |
| **E8 Zero** | Futures-style | `UNVERIFIED` | **None** | **EOD dynamic** | — | `UNVERIFIED` |
| **E8 Signature** | Futures-style | `UNVERIFIED` | **Daily pause (soft, performance)** | **EOD dynamic** | — | `UNVERIFIED` |

> **Zero / Signature availability.** These are futures products; no $10K tier
> is published (sizes start at $25K). Their parameter tables in §7 carry
> `ESTIMATE` secondary values.

> **Fee note.** These are the official **base price table** figures for a
> standard 80%-payout configuration with no discount. Higher payout (90/100%),
> larger drawdown, or swap-free adds cost. A $59 E8 Pro listing appears for a
> smaller 6% variant, so treat fees as `VARIES` and confirm at checkout.

## 2. Official sources

- `help.e8markets.com/en/articles/13106558-all-product-overviews-e8-one-vs-e8-zero-vs-e8-pro-vs-e8-signature-vs-e8-classic`
- `help.e8markets.com/en/articles/8880316-what-is-the-custom-account` (base price table)
- `help.e8markets.com/en/articles/15274219-e8-pro`
- `help.e8markets.com/en/articles/18310577-e8-classic-v-2`
- `help.e8markets.com/en/articles/11775980-e8-one`
- `help.e8markets.com/en/articles/9185497-can-i-trade-news`
- `help.e8markets.com/en/articles/15319043-daily-profit-cap`
- `help.e8markets.com/en/articles/13653464-payout-request-from-e8-pro`
- `e8markets.com/e8-pro`

## 3. Common rules (all products)

### 3.1 EA / automation

- **Allowed**, including third-party EAs, **one strategy per user**.
- Accounts can be closed if several users run **identical trades/strategies**.
- **Limits:** 50 lots per ticket (**20 lots on XAUUSD**), **100** open + pending
  orders, **2,000 server requests/day**, **2,000 positions/day**.
- **Not allowed** on futures products.
- Copy trading **between your own accounts** is allowed.
- **Martingale:** addressed for **E8 Pro** (allowed; no hard per-trade risk
  cap stated — trackers recommend 1–1.5% per trade idea). The **grid** is not
  published for any product.
- **Banned:** HFT, tick scalping, latency/arbitrage, plus the one-strategy rule.

### 3.2 News, holding, conduct

| Product | Challenge news | Funded / Performance news |
|---------|----------------|----------------------------|
| **E8 Pro** | **Unrestricted** | **Unrestricted** |
| **E8 One** | **Unrestricted** | **Orders banned ±5 min** of high-impact news |
| **E8 Classic** | **Unrestricted** | **News profit capped at 40%** |
| **E8 Zero** | Allowed | Allowed |
| **E8 Signature** | Allowed | Allowed |

- **E8 One funded window:** no opening/closing, no SL/TP changes, no buy/sell
  stops within **5 minutes either side**.
- **Overnight / weekend:** allowed on Classic Markets; **not** on futures
  (Zero/Signature force-flat at session close).
- **Hedging:** not expressly addressed; cross-account identical trades banned.
- **Inactivity:** at least one trade placed and closed every **60 days**.

## 4. E8 Pro ($10,000) — the primary program

### 4.1 Parameters

| Parameter | Challenge (SimFi) | Performance (Funded) |
|-----------|-------------------|----------------------|
| Profit target | **8% = $800** | None |
| Daily loss | **2.5% = $250** of initial balance | **2.5% = $250** |
| Max loss | **8% = $800 static** | **8% static**, then floor moves to **initial balance** after first payout |
| Daily profit cap | **2% = $200/day** counts toward target | **2% = $200/day** counts toward profit |
| Min trading days | None (min **4** days possible due to cap) | None |
| Time limit | None; trade every **60 days** | None; trade every **60 days** |
| Leverage (Classic Markets) | **FX 1:30 · indices 1:15 · metals 1:15** | same |
| Consistency | **None** | **None** |
| Payout | — | **Daily**, min **1% = $100** since last payout |

### 4.2 Formulas

```text
# Daily loss (from initial balance, not start-of-day)
daily_breach  = (10_000 - equity) >= 0.025 * 10_000   # $250 from initial
# Equivalent guard: equity <= 9_750 (intraday, from initial)
# The daily guard re-bases each day and is measured against initial balance.

# Daily profit cap
day_start_balance = balance at 00:00 server
cap_limit         = day_start_balance + 0.02 * 10_000   # +$200
counted_day_pnl   = min(day_pnl, 200)        # excess removed at rollover 00:00–01:00

# Max loss (static, before first payout)
max_floor        = 10_000 * (1 - 0.08) = 9_200
max_breach       = equity <= max_floor
# After first payout: floor = initial balance = 10,000

# Payout
profits          = balance - initial_balance   # or since last cycle
eligible         = profits >= 0.01 * 10_000 = $100
payout_portion   = 0.50 * profits       # paid out
buffer_portion   = 0.50 * profits       # stays in account
trader_receives  = payout_portion * split   # split 80/90/100%
```

> **Martingale (E8 Pro).** Allowed (official "Which trading strategies can I
> use?" article); no hard per-trade risk cap is published (trackers recommend
> 1–1.5% per trade idea).
>
> **Leverage note.** E8 Pro Classic Markets: Forex **1:30**, Indices **1:15**,
> Metals **1:15**. Perpetual Futures has its own table (crypto 1:2–1:15,
> stocks 1:5, indices/metals/energy 1:15, FX 1:25). Model the Classic Markets
> row for the $10K retail product.

> **Daily profit cap mechanics (critical).** Only **2% of initial ($200)** counts
> toward target/profit each day; excess is **removed at rollover**. Splitting a
> large winner across days to bypass the cap is a violation.

> **Max-loss nuance.** Static 8% floor ($9,200) until the first payout; after
> the first payout the floor is **moved up to the initial balance ($10,000)**.
> Model this as a phase change, not a permanent static floor.

### 4.3 Payout mechanics (unique)

- **No payout caps**, **no consistency**, **no minimum trading days**.
- Payouts can be requested **every day**.
- 50% of profit is paid out, 50% stays as buffer and counts toward the next
  cycle.
- Minimum payout **1% of initial = $100**.

### 4.4 Backtest notes

- Enforce the **2% daily profit cap**: truncate counted daily PnL at $200 and
  remove the excess at rollover; minimum 4 days to pass.
- Daily DD **$250 from initial balance** (not from start-of-day).
- Static **$800** floor; **move floor to $10,000 after first payout**.
- Payout: 50% out / 50% buffer, split applied to the 50%; min $100.
- No news window for E8 Pro.

## 5. E8 Classic ($10,000)

### 5.1 Parameters

| Parameter | Value |
|-----------|-------|
| Type | Single phase |
| Profit target | **8% = $800** |
| Daily loss | **2% = $200** of higher of start balance/equity; **or "no daily" variant** |
| Max loss | **4% = $400 static, never moves** |
| Consistency | **None** |
| Min trading days | None |
| Fee (10K) | **$119** (2% daily) / **$129** (no daily) |
| News (funded) | **News-window profit capped at 40%**; challenge unrestricted |
| Payout | Daily, min **$100**; split 80/90 |
| Leverage | BTC 1:15 · ETH 1:15 · other crypto 1:3 · stocks 1:5 · indices 1:30 · metals 1:20 · FX 1:25 · energy 1:10 |

```text
# With daily DD (2% variant)
daily_ref    = max(balance, equity) at day start
daily_breach = (daily_ref - equity) >= 0.02 * 10_000   # $200

# No-daily variant: skip the daily guard entirely
max_floor    = 10_000 * (1 - 0.04) = 9_600
max_breach   = equity <= 9_600

# Funded news haircut (window ±5 min)
counted_profit = 0.40 * news_window_profit
```

## 6. E8 One ($10,000)

### 6.1 Parameters

| Parameter | Value |
|-----------|-------|
| Type | Single phase |
| Profit target | **6% = $600** |
| Daily loss | **3% = $300** from the day's starting balance |
| Max loss | **4% dynamic** from **highest closed balance**, locks permanently at initial |
| Performance consistency | **40% best-day rule** (funded only) |
| Payout gate | net profit must exceed **50% of the daily drawdown** |
| Leverage | FX 1:30 · indices 1:15 · metals 1:15 · crypto 1:1 |
| Fee (10K) | **$88** (6% target / 4% DD / 80%) |
| Challenge news | **Unrestricted** |
| Funded news | **Orders banned ±5 min** |
| Min trading days | None |
| Inactivity | 60 days |

```text
# Daily loss (from day's starting balance)
daily_ref    = balance at 00:00 server
daily_breach = (daily_ref - equity) >= 0.03 * 10_000   # $300

# Dynamic (trailing) max loss, based on highest CLOSED balance
hwm_closed   = max(initial, highest closed balance)    # only rises
raw_floor    = hwm_closed - 0.04 * 10_000              # -$400
max_floor    = min(raw_floor, 10_000)                  # locks at initial
max_breach   = equity <= max_floor

# Funded payout gate (example: 4% DD → min $200 on 10K)
eligible = (net_profit > 0.50 * daily_dd_amount) AND (best_day <= 0.40 * total_profit)
```

> "Dynamic" trails from the **highest closed balance** and **locks at the
> starting balance**; do not reuse the Pro static floor. The 40% best-day rule
> is a payout gate, not an account breach.

## 7. E8 Zero / E8 Signature (no $10K tier)

Futures-focused products. Not usable for the gold/FX EA backtest set; listed for
completeness.

### 7.1 E8 Zero

| Parameter | Value |
|-----------|-------|
| Market | Futures |
| Available at $10K? | **No $10K tier** (sizes start at $25K) — `ESTIMATE` |
| Profit targets (size ladder) | $1,500 / $3,000 / $6,500 / $9,000 / $13,500 on $25K / $50K / $100K / $150K / $200K |
| Max loss | **EOD dynamic** (moves at end of day on closed profit; static once at start) |
| Daily DD | **None** |
| EOD dynamic DD (size ladder) | $1,000 / $1,500 / $3,000 / $3,990 / $6,000 on $25K / $50K / $100K / $150K / $200K |
| Consistency | **40% best-day in challenge only**; none in performance |
| Payout caps | **Maximum of 4 payouts per account** (current; 5 legacy) |
| Inactivity | One trade placed and closed every **7 days** |
| Weekend / overnight | **Not allowed** (session close) |
| EAs | **Not allowed** |
| News | Allowed |
| Split | 80% / 100% |

### 7.2 E8 Signature

| Parameter | Value |
|-----------|-------|
| Market | Futures |
| Available at $10K? | **No $10K tier** (sizes start at $25K) — `ESTIMATE` |
| Profit target | **6%** (per-size targets not published) |
| Max loss | **EOD dynamic**, locks at initial |
| Daily limit | **Daily pause of 2% (soft breach)** on Performance only |
| EOD dynamic DD (size ladder) | $1,000 / $2,000 / $3,000 / $4,000 on $25K / $50K / $100K / $150K |
| Consistency | **35% best-day on Performance** |
| Payout caps | Payout-cap table applies; max **4 payouts** (current; 5 legacy) |
| Min payout | **$100 net** ($125 at 80% split) |
| Payout spacing | **5 profitable days** (≥0.3% each) between payouts |
| Weekend / overnight | **Not allowed** |
| EAs | Allowed on Classic/Perpetual Futures, **not on Futures** |
| News | Allowed |
| Split | **80%** |

> Zero/Signature targets, fees and exact DD amounts are `ESTIMATE` (secondary
> sources); keep them out of the $10K FX EA selection set until confirmed.

## 8. Verification status

| Field | Status | Action |
|-------|--------|--------|
| E8 Pro objectives / leverage / cap | `RESOLVED` | Official E8 Pro article + product page. |
| E8 Pro max-loss post-payout move | `RESOLVED` | Floor → initial balance after first payout. |
| E8 Pro martingale | `RESOLVED` | Official "Which trading strategies can I use?" article: allowed; no hard cap. |
| E8 Pro fee | `VARIES` | $68 = 8%/2.5%/80% base; $59 = 6% variant. |
| E8 Classic daily / static max / fee | `RESOLVED` | Official base price table (2%/$119, none/$129); 4% static. |
| E8 Classic leverage by asset | `RESOLVED` | Official E8 Classic article. |
| E8 One 6% / 3% / 4% dynamic / 40% / fee | `RESOLVED` | Official E8 One article + base price table ($88). |
| E8 One payout gate | `RESOLVED` | Net profit > 50% of daily drawdown. |
| E8 Zero / Signature details | `ESTIMATE` | Futures; no $10K tier; secondary-source parameters; out of FX scope. |
| News by product | `RESOLVED` | Pro unrestricted; One ±5 min; Classic 40% cap. |
| One-strategy-per-user / limits | `RESOLVED` | Official E8 Pro article. |
| No Instant / no 2-Step | `RESOLVED` | Official product overview (all single-phase). |

## 9. Backtest preset (JSON)

```json
{
  "firm": "e8_markets",
  "as_of": "2026-12-05",
  "account_size": 10000,
  "profitable_day_threshold": 50,
  "lineup_note": "all current products are single-phase; no instant/2-step",
  "programs": {
    "e8_pro": {
      "fee": 68,
      "fee_verified": "VARIES",
      "phases": [
        {"name": "P1", "target": 800, "daily_dd": 250, "daily_basis": "initial_balance", "max_dd": 800, "max_dd_type": "static", "daily_profit_cap": 200, "min_profitable_days": 0, "consistency": null},
        {"name": "FUNDED", "target": 0, "daily_dd": 250, "daily_basis": "initial_balance", "max_dd": 800, "max_dd_type": "static_then_initial_after_first_payout", "daily_profit_cap": 200, "min_profitable_days": 0, "consistency": null}
      ],
      "leverage": {"fx": 30, "indices": 15, "metals": 15},
      "news": {"eval": "unrestricted", "funded": "unrestricted", "window_min": 0},
      "ea": {"eval": "allowed", "funded": "allowed", "addon": false, "one_strategy_per_user": true},
      "payout": {"split": 0.80, "first_day": 1, "cycle_days": 1, "min": 100, "payout_fraction": 0.50, "buffer_fraction": 0.50, "refund": false},
      "martingale": "allowed",
      "inactivity_days": 60
    },
    "e8_classic": {
      "fee": 119,
      "fee_verified": "PARTIAL",
      "variants": {"with_daily": 119, "no_daily": 129},
      "phases": [
        {"name": "P1", "target": 800, "daily_dd": 200, "daily_basis": "max_balance_equity_day_start", "daily_variant": "optional_none", "max_dd": 400, "max_dd_type": "static", "min_profitable_days": 0, "consistency": null}
      ],
      "leverage": {"fx": 25, "indices": 30, "metals": 20, "energy": 10, "btc": 15, "eth": 15, "crypto_other": 3, "stocks": 5},
      "news": {"eval": "unrestricted", "funded": "profit_cap_40pct", "window_min": 5},
      "ea": {"eval": "allowed", "funded": "allowed"},
      "payout": {"split": 0.80, "cycle_days": 1, "min": 100},
      "inactivity_days": 60
    },
    "e8_one": {
      "fee": 88,
      "fee_verified": "PARTIAL",
      "phases": [
        {"name": "P1", "target": 600, "daily_dd": 300, "daily_basis": "day_start_balance", "max_dd": 400, "max_dd_type": "trail_fixed_amount_closed_balance_capped_at_initial", "trail_amount": 400, "min_profitable_days": 0, "consistency": null},
        {"name": "FUNDED", "target": 0, "daily_dd": 300, "daily_basis": "day_start_balance", "max_dd": 400, "max_dd_type": "trail_fixed_amount_closed_balance_capped_at_initial", "trail_amount": 400, "min_profitable_days": 0, "consistency": 0.40, "payout_gate": "net_profit_gt_50pct_daily_dd"}
      ],
      "leverage": {"fx": 30, "indices": 15, "metals": 15, "crypto": 1},
      "news": {"eval": "unrestricted", "funded": "window_ban_5min", "window_min": 5},
      "ea": {"eval": "allowed", "funded": "allowed"},
      "inactivity_days": 60
    },
    "e8_zero": {
      "fee": null,
      "fee_verified": "UNVERIFIED",
      "market": "futures",
      "available_at_10k": false,
      "sizes": ["25000", "50000", "100000", "150000", "200000"],
      "targets": [1500, 3000, 6500, 9000, 13500],
      "daily_dd": null,
      "max_dd_type": "trail_eod_dynamic",
      "dd_by_size": [1000, 1500, 3000, 3990, 6000],
      "consistency": {"challenge": 0.40, "performance": null},
      "max_payouts": 4,
      "weekend_hold": false,
      "overnight_hold": false,
      "ea": "not_allowed",
      "news": "allowed",
      "split": 0.80
    },
    "e8_signature": {
      "fee": null,
      "fee_verified": "UNVERIFIED",
      "market": "futures",
      "available_at_10k": false,
      "sizes": ["25000", "50000", "100000", "150000"],
      "target_pct": 0.06,
      "dd_by_size": [1000, 2000, 3000, 4000],
      "max_dd_type": "trail_eod_dynamic",
      "daily_limit": "soft_pause_performance",
      "daily_pause_pct": 0.02,
      "min_payout_net": 100,
      "payout_spacing_profitable_days": 5,
      "payout_spacing_min_pct": 0.003,
      "consistency": {"challenge": null, "performance": 0.35},
      "weekend_hold": false,
      "overnight_hold": false,
      "ea": "classic_perpetual_only",
      "news": "allowed",
      "split": 0.80
    }
  }
}
```

## 10. Backtest implementation checklist

- [ ] E8 Pro: enforce **2% daily profit cap** ($200), remove excess at rollover;
      minimum 4 days to pass.
- [ ] E8 Pro: daily DD **$250 from initial balance**.
- [ ] E8 Pro: static **$800** floor; **move floor to $10,000 after first payout**.
- [ ] E8 Pro: no consistency, no minimum days.
- [ ] E8 Pro: payout 50% out / 50% buffer, split on the 50%; min $100.
- [ ] E8 Classic: 8% target, **2% daily (or no-daily variant)**, **4% static**,
      funded news 40% cap.
- [ ] E8 One: 6% target, 3% daily, **4% closed-balance trail locking at initial**,
      40% best-day payout gate, funded ±5 min news ban.
- [ ] E8 Pro: martingale allowed; no hard per-trade risk cap (1–1.5% recommended).
- [ ] Enforce order/request/lot limits if the strategy is high-frequency.
- [ ] Do **not** add a news window for E8 Pro.
- [ ] Keep Zero/Signature out of the FX EA set; record the `ESTIMATE` parameters.
