# FTMO — $10,000 EA + News Rulebook

> **Entity:** FTMO (Czech Republic, est. 2015).
> **Rules last checked:** official objectives/FAQ pages, 2026-12-05.
> **EAs:** allowed (own and third-party) within order/request limits.
> **News:** free in evaluation and on **Swing**; the funded **Standard** and
> **Instant** accounts ban trading **±2 minutes** around affected releases.
> Anything marked `UNVERIFIED` below is a declared modelling assumption.

## 1. Firm snapshot

| Item | Value |
|------|-------|
| Platforms | MT4, MT5, cTrader |
| Instruments | FX, metals (**incl. XAUUSD**), indices, crypto, oil, stocks |
| $10K programs | **Instant**, **1-Step**, **2-Step** (Standard / Swing) |
| Allocation cap | **$400,000** per trader/strategy across accounts |
| Fee refund | Refunded with the first reward on the 2-Step |
| Order limits | 200 open orders, 2,000 positions/day, 2,000 requests/day |

### Account lineup at $10,000

| Program | Type | Target | Daily DD | Max DD | Min trading days | Consistency | Fee (10K) |
|---------|------|--------|----------|--------|------------------|-------------|-----------|
| **Instant** | Instant funding | None | **3%** | **10% intraday balance trailing** | None | **30%** | starts **€169** |
| **1-Step** | 1 phase | **10%** | **3%** | **10% EOD trailing (balance)** | None | **50%** ¹ | starts **€79** |
| **2-Step** | 2 phases | **10% / 5%** | **5%** | **10% static** | **4 per phase** | **None** | starts **€89** |

> **Fees are EUR list "starts at" prices** for the 10K tier and may differ from
> the USD checkout amount. Confirm at checkout.
>
> ¹ 1-Step uses **50% consistency** from **12 Oct 2026**; legacy accounts use a
> Best-Day rule where the best day must be ≤50% of **positive days** (not of
> total profit).

## 2. Official sources

- `ftmo.com/en/comparison-table/`
- `ftmo.com/en/1-step-challenge/`
- `ftmo.com/en/instant-account/`
- `ftmo.com/en/faq/can-i-trade-news/`
- `ftmo.com/en/trading-objectives/`
- `ftmo.com/en/forbidden-trading-practices/`

## 3. Common rules (all programs)

### 3.1 EA / automation

- **Allowed:** own and third-party EAs, discretionary/algorithmic, provided the
  trading is legitimate and replicable live.
- **Order/request limits:** **200** orders open at a time; **2,000** positions
  per day; **2,000** server requests/day (exceeding = forbidden practice).
- **Third-party EA risk:** other traders may run the same EA; combined capital
  counts toward the **$400,000** allocation cap.
- **Forbidden:** HFT/ultra-high-speed tools, latency/arbitrage, gap trading
  around major news or within 2 h of a >2 h market close, cross-account hedging
  (inside one account is fine), profit distribution across days to circumvent
  consistency, EA hyperactivity.
- **Stop-loss:** not required.

### 3.2 News, holding, conduct (phase-specific — critical)

| Account type | News | Weekend / >2 h breaks |
|--------------|------|------------------------|
| **Challenge / Verification** | **Allowed freely** | Allowed |
| **Swing (funded)** | **Allowed freely** | Allowed |
| **Standard (funded)** | **Banned ±2 min** on affected instruments, incl. SL/TP/pending triggers | Must close before breaks >2 h (weekend) |
| **Instant** | **Banned ±2 min** from first trade | Must close |

**News-window definition:** `[release − 2 min, release + 2 min]` on symbols
affected by the release (e.g. USD news → USD pairs, XAUUSD, US indices, DXY).
Non-targeted instruments remain tradable. **Violation may terminate the
account.**

**Trading-day definition (official):** a day counts if **at least one position
was opened** that day; holding a position overnight without opening a new one
does not count. The 4-day minimum applies to **P1 and P2**, not the funded
account.

### 3.3 Payouts, scaling, refund

| Item | Value |
|------|-------|
| First reward | on request from **day 14** (2-Step) |
| Split | **80%** (rising to **90%** with Scaling/Premium conditions) |
| Instant split | **90%** |
| Rollover | Yes, minimum €20/$20 |
| Fee refund | Refunded with first reward (2-Step) |
| Scaling | Plan-based; allocation cap $400K per strategy |

## 4. 2-Step ($10,000)

The most established program; use **Swing** if you need unrestricted news and
weekend holding on the funded account, **Standard** otherwise.

### 4.1 Parameters

| Parameter | P1 | P2 | Funded |
|-----------|----|----|--------|
| Profit target | **10% = $1,000** | **5% = $500** | None |
| Daily loss | **5% = $500** | 5% = $500 | 5% = $500 |
| Daily basis | balance at **00:00 CE(S)T**, fixed −$500; equity tested | same | same |
| Max loss | **10% = $1,000 static** | 10% static | 10% static |
| Floor | $9,000 | $9,000 | $9,000 |
| Min trading days | **4** | **4** | Not applied |
| Time limit | None | None | None |
| Leverage Standard | **1:100** | 1:100 | 1:100 |
| Leverage Swing | **1:30** | 1:30 | 1:30 |
| Consistency | **None** | **None** | **None** |

### 4.2 Formulas

```text
# Daily (2-Step, both phases): fixed $500 from the 00:00 CEST balance
daily_ref    = balance at 00:00 CE(S)T
daily_breach = (daily_ref - equity) >= 0.05 * 10_000   # $500
# Equity includes floating PnL, swap, commission.

# Max (2-Step, STATIC)
max_floor    = 10_000 * (1 - 0.10) = 9_000
max_breach   = equity <= 9_000

# Pass (P1/P2)
pass = (equity >= 10_000 + target) AND (distinct_trading_days >= 4)
```

### 4.3 Backtest notes

- Model **10%/5%** targets, **5% daily**, **10% static**.
- Require **4 trading days** in each challenge phase (day = ≥1 position opened).
- Choose **Swing** if the strategy holds through news/weekend; otherwise apply
  the **±2 min funded news ban** and **weekend flat** to Standard.
- Enforce 200 open orders / 2,000 positions/day / 2,000 requests/day.
- Model 80% split and fee refund at first reward.
- No consistency rule on 2-Step.

## 5. 1-Step ($10,000)

### 5.1 Parameters

| Parameter | Value |
|-----------|-------|
| Evaluation | 1 phase |
| Profit target | **10% = $1,000** |
| Daily loss | **3% = $300** |
| Daily basis | balance at **00:00 CE(S)T**; limit fixed at **3% of Initial Simulated Capital** (fixed −$300) |
| Max loss | **10% EOD trailing on balance** |
| Trail amount | **$1,000** default (`HWM_EOD − 1,000`); `×0.90` variant `ESTIMATE` (secondary trackers) |
| HWM reset | on **reward withdrawal** and on **new account** |
| Min trading days | None |
| Consistency | **50%** (new 12 Oct 2026) |
| Leverage | **1:100** (`ESTIMATE` — 1-Step is Standard-only, no Swing variant) |
| Fee (10K) | starts **€79** |
| News (funded) | **Banned ±2 min** (Standard-only; no Swing variant exists for the 1-Step) — `ESTIMATE` |

### 5.2 Formulas

```text
# End-of-day trailing max drawdown (balance-based)
hwm_eod      = max(initial, highest EOD balance)      # only rises
floor_a      = hwm_eod - 1_000                       # fixed-$ default
floor_b      = hwm_eod * 0.90                        # alternative variant
max_breach   = equity <= floor_a                     # or floor_b; label choice

daily_ref    = balance at 00:00 CE(S)T
daily_breach = (daily_ref - equity) >= 0.03 * 10_000   # $300

# Consistency (blocks payout/passing; does not close the account)
best_day_share = best_day_profit / total_profit
consistency_ok = best_day_share <= 0.50
```

> **Trailing reference / funded news (secondary, `ESTIMATE`).** Independent
> trackers describe a **10% EOD trailing, recalculated daily at 00:00 CEST
> from the highest balance at 00:00 of the prior day or the initial balance,
> less 10% → fixed `$1,000`**; the `×0.90` alternative is noted. The 1-Step
> funded news rule matches the Standard rule: banned ±2 min (no Swing
> variant). Run the chosen variants explicitly and record them in the
> manifest.

## 6. Instant ($10,000)

### 6.1 Parameters

| Parameter | Value |
|-----------|-------|
| Type | Instant funding |
| Profit target | None |
| Daily loss | **3% = $300** |
| Daily basis | balance at **00:00 CE(S)T**; limit fixed at **3% of Initial Simulated Capital** (fixed −$300) |
| Max loss | **10% intraday balance-based trailing** |
| Trail amount | **$1,000** default (`HWM_balance − 1,000`); `×0.90` variant `UNVERIFIED` |
| HWM reset | **does NOT reset on reward withdrawal** |
| Min trading days | None |
| Consistency | **30%** |
| Split | **90%** |
| News | **Banned ±2 min** from first trade |
| Fee (10K) | starts **€169** |
| Leverage | up to **1:100** |

### 6.2 Formulas

```text
# Intraday trailing, balance-based (closed-position HWM)
hwm_balance  = max(initial, highest balance)        # updates intraday, only rises
floor        = hwm_balance - 1_000                  # fixed-$ default (or ×0.90)
max_breach   = balance <= floor

daily_ref    = balance at 00:00 CE(S)T
daily_breach = (daily_ref - equity) >= 0.03 * 10_000   # $300

consistency_ok = best_day_profit / total_profit <= 0.30
```

> Instant accounts must be **flat before >2 h market breaks** and must not trade
> **±2 min** around affected news. Model both as hard constraints. The trailing
> HWM uses **closed-position balance**, not floating equity.

## 7. Verification status

| Field | Status | Action |
|-------|--------|--------|
| 2-Step targets / daily / static / 4 days | `RESOLVED` | Official objectives page. |
| 2-Step leverage Standard / Swing | `RESOLVED` | 1:100 / 1:30. |
| Trading-day definition | `RESOLVED` | Official: day = ≥1 position opened. |
| 1-Step target / daily / trailing / 50% | `RESOLVED` | Official 1-Step page. |
| 1-Step trailing reference ($1,000 vs ×0.90) | `ESTIMATE` | Fixed `$1,000` per secondary trackers; `×0.90` alternative noted. |
| 1-Step leverage / funded news | `ESTIMATE` | Leverage 1:100; funded news ±2 min ban (Standard-only). |
| Instant daily / trailing / 30% / 90% | `RESOLVED` | Official Instant page. |
| Instant trailing reference | `UNVERIFIED` | Default fixed-$ $1,000; confirm. |
| News windows by account | `RESOLVED` | Official news FAQ. |
| All 10K fees | `PARTIAL` | €89 / €79 / €169 "starts at"; confirm. |
| Funded Standard weekend wording | `CONFLICTING` | Treat as "close before >2 h break"; ask support. |

## 8. Backtest preset (JSON)

```json
{
  "firm": "ftmo",
  "as_of": "2026-12-05",
  "account_size": 10000,
  "profitable_day_threshold": 50,
  "programs": {
    "2step_swing": {
      "fee": 89,
      "fee_currency": "EUR",
      "fee_verified": "UNVERIFIED",
      "phases": [
        {"name": "P1", "target": 1000, "daily_dd": 500, "daily_basis": "balance_0000_CEST", "max_dd": 1000, "max_dd_type": "static", "min_trading_days": 4, "consistency": null},
        {"name": "P2", "target": 500, "daily_dd": 500, "daily_basis": "balance_0000_CEST", "max_dd": 1000, "max_dd_type": "static", "min_trading_days": 4, "consistency": null},
        {"name": "FUNDED", "target": 0, "daily_dd": 500, "daily_basis": "balance_0000_CEST", "max_dd": 1000, "max_dd_type": "static", "min_trading_days": 0, "consistency": null}
      ],
      "leverage": {"fx": 30},
      "news": {"eval": "allowed", "funded": "allowed", "window_min": 0},
      "ea": {"eval": "allowed", "funded": "allowed", "addon": false, "limits": {"open_orders": 200, "positions_per_day": 2000, "requests_per_day": 2000, "allocation_cap": 400000}},
      "payout": {"split": 0.80, "first_day": 14, "cycle": "on_request", "refund": true},
      "weekend_hold": true,
      "overnight_hold": true
    },
    "2step_standard": {
      "fee": 89,
      "fee_currency": "EUR",
      "fee_verified": "UNVERIFIED",
      "phases": [
        {"name": "P1", "target": 1000, "daily_dd": 500, "daily_basis": "balance_0000_CEST", "max_dd": 1000, "max_dd_type": "static", "min_trading_days": 4, "consistency": null},
        {"name": "P2", "target": 500, "daily_dd": 500, "daily_basis": "balance_0000_CEST", "max_dd": 1000, "max_dd_type": "static", "min_trading_days": 4, "consistency": null},
        {"name": "FUNDED", "target": 0, "daily_dd": 500, "daily_basis": "balance_0000_CEST", "max_dd": 1000, "max_dd_type": "static", "min_trading_days": 0, "consistency": null}
      ],
      "leverage": {"fx": 100},
      "news": {"eval": "allowed", "funded": "window_ban_2min", "window_min": 2},
      "weekend_hold": false,
      "overnight_hold": false
    },
    "1step": {
      "fee": 79,
      "fee_currency": "EUR",
      "fee_verified": "UNVERIFIED",
      "phases": [
        {"name": "P1", "target": 1000, "daily_dd": 300, "daily_basis": "balance_0000_CEST", "daily_dd_mode": "pct_of_initial", "max_dd": 1000, "max_dd_type": "trail_eod_fixed_amount", "trail_amount": 1000, "trail_verified": "ESTIMATE", "min_trading_days": 0, "consistency": 0.50}
      ],
      "leverage": {"fx": 100, "verified": "ESTIMATE"},
      "news": {"eval": "allowed", "funded": "window_ban_2min", "window_min": 2},
      "weekend_hold": true,
      "overnight_hold": true
    },
    "instant": {
      "fee": 169,
      "fee_currency": "EUR",
      "fee_verified": "UNVERIFIED",
      "phases": [
        {"name": "FUNDED", "target": 0, "daily_dd": 300, "daily_basis": "balance_0000_CEST", "max_dd": 1000, "max_dd_type": "trail_intraday_balance_fixed_amount", "trail_amount": 1000, "trail_verified": "UNVERIFIED", "min_trading_days": 0, "consistency": 0.30}
      ],
      "leverage": {"fx": 100},
      "news": {"eval": "window_ban_2min", "funded": "window_ban_2min", "window_min": 2},
      "payout": {"split": 0.90},
      "weekend_hold": false,
      "overnight_hold": false
    }
  }
}
```

## 9. Backtest implementation checklist

- [ ] 2-Step: **10%/5%** targets, **5% daily (fixed $500)**, **10% static**,
      **4 days/phase**.
- [ ] 2-Step Standard: apply ±2 min funded news ban and weekend flat; Swing:
      unrestricted news and weekend hold.
- [ ] 1-Step: **10% target / 3% daily (fixed $300) / 10% EOD trailing / 50%**.
      Choose fixed-$ or `×0.90` trail variant and label it.
- [ ] Instant: **3% daily / 10% intraday balance trailing / 30% / 90% split**,
      flat before breaks, ±2 min news ban; no HWM reset on withdrawal.
- [ ] Enforce 200 open orders / 2,000 positions/day / 2,000 requests/day.
- [ ] Model 80% split and fee refund at first reward (2-Step).
- [ ] No consistency rule on 2-Step.
- [ ] Record `UNVERIFIED` fees, 1-Step leverage/news, and trailing references in
      the manifest.
