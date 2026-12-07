# AquaFunded — $10,000 EA + News Rulebook

> **Entity:** AquaFunded (est. 2022).
> **Rules last checked:** official help-centre articles, 2026-12-05.
> **EAs:** allowed as part of your **own** strategy; trade copiers allowed only
> across **your own** AquaFunded accounts.
> **News:** allowed on all accounts; profit from trades opened/closed within
> **±5 minutes** of red-folder news is capped at **0.5% of starting balance per
> payout cycle** ($50 at 10K) — excess removed, **no breach** (accounts opened
> after **27 Apr 2026**).
> Anything marked `UNVERIFIED` below is a declared modelling assumption.

## 1. Firm snapshot

| Item | Value |
|------|-------|
| Platforms | MT5, Match-Trader, TradeLocker, cTrader |
| Instruments | FX, indices, commodities, crypto |
| $10K programs | **Instant** (Standard/Pro), **1-Step** (Standard/Pro), **2-Step** (Standard/Pro), plus **Aqua Man / Elite / Flex** variants |
| Inactivity | **30 days** with no trade → inactive/breached |
| Hedging | Same-account allowed; across accounts/third parties banned |
| Martingale | Permitted (≤2% risk per trade idea by policy) |
| Stop-loss | Not required |
| Max margin | **80% of available margin** in one position; excess → profit removed |
| Max funded allocation | **$400,000** (Instant accounts cannot be merged) |

### Account lineup at $10,000

| Program | Type | Target | Daily DD | Max DD | Min days | Consistency | Max loss/trade | Fee (10K) |
|---------|------|--------|----------|--------|----------|-------------|----------------|-----------|
| **Instant Standard** | Instant | None | **3%** | **5% EOD trailing** | **5** | **15%** | **1% floating** (3-strike) | $78.67 (PFR 17 Nov 2026: **$78**) |
| **Instant Pro** | Instant | None | **3%** | **6% trailing** | **5** | **20%** ¹ | **2% floating** (immediate) | $86.66 |
| **1-Step Standard** | 1 phase | **9%** | **3%** | **6% trailing** | **3** | None | None | $90.40 |
| **1-Step Pro** ² | 1 phase | **6%** | **3%** | **6% trailing → locks at initial** | **5** | **25%** (funded) | None | $100.00 |
| **2-Step Standard** | 2 phases | **8% / 5%** | **5%** | **8% static** | **3** | **None** | **None** | $71.20 |
| **2-Step Pro** | 2 phases | **10% / 5%** | **5%** | **10% trailing** | eval **0** / funded **3** | **50%** (funded) ³ | None | $39.20 |

> **Trailing-DD convention (critical).** AquaFunded trailing limits are
> **fixed-dollar** trails: `floor = HWM − rate × initial_balance`, not
> `HWM × (1 − rate)`. Example (official): $100K at $105K → floor $95K
> (= 105,000 − 10,000), then $108K → $98K. The trail never moves down. Model the
> fixed amount, not a percentage of the moving HWM.
>
> ¹ Instant Pro 20% is a **limited-time** rate for purchases on/after 8 Sep 2026;
> earlier accounts keep 15%.
> ² 1-Step Pro sits under **Legacy Models** in the help centre (last updated
> 2026-07-07) — confirm it is still sold at 10K before trading it.
> ³ 2-Step Pro 50% applies to funded purchases on/after 31 Aug 2026; earlier
> accounts keep 25%.
>
> **Fee figures** are the USD list prices from third-party price tables checked
> 1 Oct 2026 (AquaFunded's own pricing is rendered client-side); the
> PropFirmMatch tracker (17 Nov 2026) confirms the Instant Standard fee at
> $78. Treat as `PARTIAL` / `ESTIMATE`; confirm at checkout.

## 2. Official sources

- `help.aquafunded.com/en/articles/15281226-2-step-standard`
- `help.aquafunded.com/en/articles/15281229-2-step-pro`
- `help.aquafunded.com/en/articles/15281183-1-step-standard`
- `help.aquafunded.com/en/articles/15281185-1-step-pro`
- `help.aquafunded.com/en/articles/10476448-instant-funding-standard`
- `help.aquafunded.com/en/articles/15281078-instant-funding-pro`
- `help.aquafunded.com/en/articles/14785740-is-news-trading-allowed`
- `help.aquafunded.com/en/articles/11831659-are-eas-trade-copiers-allowed`
- `help.aquafunded.com/en/articles/11875903-consistency-rule`
- `help.aquafunded.com/en/articles/11875895-maximum-loss-per-trade-policy`
- `help.aquafunded.com/en/articles/15255671-are-there-minimum-trading-days`
- `help.aquafunded.com/en/articles/11831763-do-you-allow-hedging-martingale-and-trading-without-a-stop-loss`
- `help.aquafunded.com/en/articles/11831701-other-rules`
- `help.aquafunded.com/en/articles/9250906-how-do-rewards-work`
- `help.aquafunded.com/en/articles/9251037-how-many-accounts-can-i-trade`

## 3. Common rules (all programs)

### 3.1 EA / automation

- **EAs allowed** as part of your **own** strategy.
- **Trade copiers** allowed **across your own AquaFunded accounts only**.
- **Banned:** tick scalping, HFT, arbitrage (reverse/latency/hedge), exploiting
  platform freezes/demo errors/delayed data, copy trading between **different
  traders**, shared devices mirroring trades, coordinated trading, accounts not
  traded independently.
- **Terms also ban:** third-party/off-the-shelf strategies, strategies marketed
  to pass challenges, using one strategy in evaluation and another when funded,
  gap trading an equity CFD near the session close, insider/front-running,
  "boom or bust" trading around a major news event.
- **Trades held under 2 minutes** may be classified as tick scalping; funded
  profits from them may be removed.
- Hedging **inside one account** allowed; **across accounts** banned.
- **Max 80% of available margin** in a single position; violating profits are
  deducted and repeated/severe breaches may reset or close the account.

### 3.2 News, holding, conduct

- **News:** allowed on all accounts.
- **Profit cap:** trades opened/closed within **±5 minutes** of red-folder news
  (**incl. FOMC**) are capped at **0.5% of starting balance per payout cycle
  ($50 at 10K)**; excess removed, **no breach**. Applies to accounts opened
  **after 27 Apr 2026**.
- **Calendars:** **Forex Factory + Myfxbook**.
- **Pre-27-Apr-2026 accounts:** news trading **not allowed on funded accounts**
  (profit removed).
- **Overnight / weekend:** allowed; swap applies.
- **Inactivity:** 30 days.

### 3.3 Payouts

| Item | Value |
|------|-------|
| First payout | **14 days after the first funded trade** |
| Cycle | every **14 days**; **7-day** add-on (challenges) / **on-demand** add-on (Instant) |
| Minimum payout | **$100** |
| Processing fee | **3%** |
| Split | **90%** standard; **100%** with lifetime add-on |
| Fee refund | evaluation fee with the **4th payout**; hard breach before forfeits it |
| Instant refund | **Not refundable / not confirmed** — `ESTIMATE` (trackers say the evaluation fee is refunded with the 4th payout, as for the other programs) |
| Payout cap | first two requests capped at **$10,000 each** on $100K+ accounts |

## 4. 2-Step Standard ($10,000)

The modeled program: static 8% DD, no consistency, no per-trade loss cap.

### 4.1 Parameters

| Parameter | Phase 1 | Phase 2 | Funded |
|-----------|---------|---------|--------|
| Profit target | **8% = $800** | **5% = $500** | None |
| Daily loss | **5%** of reset reference (≈$500 at start) | same | same |
| Daily basis | higher of balance/equity at **00:00 UTC** | same | same |
| Max loss | **8% = $800 static** | 8% static | 8% static |
| Floor | $9,200 | $9,200 | $9,200 |
| Min profitable days | **3** (≥0.5% = $50 each) | **3** | **3** before first reward |
| Time limit | None | None | None |
| Leverage FX | **1:100** | 1:100 | **1:50** |
| Consistency | **None** | **None** | **None** |
| Max loss/trade | **None** | **None** | **None** |
| Fee (10K) | **$71.20** | — | — |

**Other asset leverage:** eval indices/commodities **1:20**, crypto **1:2**;
funded indices/commodities **1:10**, crypto **1:2**. Funded leverage can be
raised back toward maximum based on risk management.

### 4.2 Formulas

```text
daily_ref    = max(balance, equity) at 00:00 UTC
daily_amount = 0.05 * daily_ref          # ≈ $500 at start, grows with account
daily_breach = (daily_ref - equity) >= daily_amount

max_floor    = 10_000 * (1 - 0.08) = 9_200
max_breach   = equity <= 9_200

# News profit cap (funded; accounts opened after 27 Apr 2026)
cap_per_cycle = 0.005 * 10_000 = $50
news_profit_counted = min(profit_in_5min_window_this_cycle, $50)
# Excess removed from payout; NO breach.
```

### 4.3 Scope clarifications (official)

- **Consistency:** the official Consistency Rule article lists consistency only
  for **Instant Standard (15%)**, **Instant Pro (20%)**, **Aqua Man (15%)**,
  **Two Step Pro (50%)** and **One Step Pro (25%)**. It does **not** list
  **Two Step Standard** → **no consistency rule**.
- **Maximum Loss Per Trade:** applies to **Instant Standard (1% floating,
  three-strike)** and **Instant Pro / Aqua Man (2%, immediate)** — **not** to
  Two Step Standard.

### 4.4 Backtest notes

- 8%/5% targets, **5% daily** of the higher of start-of-day balance/equity,
  **8% static**.
- Require **3 profitable days** (≥$50) per phase and before first reward.
- Apply **$50-per-cycle news-profit cap** in the 5-min window (funded).
- Model **90%** split, 3% processing fee, $100 min, 14-day cycle.
- Enforce 30-day inactivity and max 80% margin per position.
- Funded leverage **1:50 FX**.

## 5. 2-Step Pro ($10,000)

| Parameter | P1 | P2 | Funded |
|-----------|----|----|--------|
| Profit target | **10% = $1,000** | **5% = $500** | None |
| Daily loss | **5%** of reset reference | same | same |
| Daily basis | higher of balance/equity at **00:00 UTC** | same | same |
| Max loss | **10% trailing** | 10% trailing | 10% trailing |
| Trail amount | **$1,000** (=10% of initial) | $1,000 | $1,000 |
| Min trading days | **0** | **0** | **3** |
| Consistency | None | None | **50%** (new purchases after 31 Aug 2026) |
| Fee (10K) | **$39.20** | — | — |

```text
daily_ref    = max(balance, equity) at 00:00 UTC
daily_breach = (daily_ref - equity) >= 0.05 * daily_ref

hwm          = max(initial, highest balance/equity)   # non-decreasing
max_floor    = hwm - 0.10 * 10_000 = hwm - 1_000
max_breach   = equity <= max_floor
```

> The Pro uses a **trailing** max drawdown and a funded consistency rule; do
> not reuse Standard's static 8% or no-consistency model. Page wording is
> ambiguous ("moves both up and down") but the worked examples are
> non-decreasing — model non-decreasing.

## 6. 1-Step Standard / Pro ($10,000)

### 6.1 1-Step Standard

| Parameter | Value |
|-----------|-------|
| Type | 1 phase |
| Profit target | **9% = $900** |
| Daily loss | **3%** of reset reference (≈$300 at start) |
| Daily basis | higher of balance/equity at **00:00 UTC** |
| Max loss | **6% trailing** = `HWM − $600` |
| Min trading days | **3** |
| Consistency | **None** |
| Max loss/trade | None |
| Leverage | eval **1:100** / funded **1:50** (FX) |
| Fee (10K) | **$90.40** |

```text
daily_ref    = max(balance, equity) at 00:00 UTC
daily_breach = (daily_ref - equity) >= 0.03 * daily_ref

hwm          = max(initial, highest balance/equity)
max_floor    = hwm - 0.06 * 10_000 = hwm - 600
max_breach   = equity <= max_floor
```

### 6.2 1-Step Pro

| Parameter | Value |
|-----------|-------|
| Type | 1 phase |
| Profit target | **6% = $600** |
| Daily loss | **3% of initial** (fixed ≈$300) from reset reference |
| Daily basis | higher of balance/equity at **00:00 UTC** |
| Max loss | **6% trailing** = `HWM − $600`, **locks at $10,000** once HWM ≥ $10,600 |
| Min trading days | **5** |
| Consistency | **25%** (funded) |
| Fee (10K) | **$100.00** |

```text
daily_ref    = max(balance, equity) at 00:00 UTC
daily_breach = (daily_ref - equity) >= 0.03 * 10_000   # fixed $300

hwm          = max(initial, highest balance/equity)
raw_floor    = hwm - 600
max_floor    = min(raw_floor, 10_000)   # locks at initial balance
max_breach   = equity <= max_floor
```

> Do not publish a 1-Step Pro backtest assuming current sale terms without a
> dashboard check: it is filed under **Legacy Models**.

## 7. Instant Standard / Pro ($10,000)

### 7.1 Instant Standard

| Parameter | Value |
|-----------|-------|
| Type | Instant funding |
| Profit target | None |
| Daily loss | **3%** of reset reference (≈$300) |
| Daily basis | higher of balance/equity at **00:00 UTC** |
| Max loss | **5% EOD trailing** = `ref − $500`, never down |
| Min trading days | **5** (≥0.5% = $50 each) |
| Consistency | **15%** |
| Max loss/trade | **1% floating** → three-strike (50% split, 25% split, breach) |
| Split | **90%** |
| Leverage | FX **1:50**, indices/commodities **1:10**, crypto **1:2** |
| Fee (10K) | **$78.67** (PFR: $78) |

### 7.2 Instant Pro

| Parameter | Value |
|-----------|-------|
| Type | Instant funding |
| Profit target | None |
| Daily loss | **3%** (resets 00:00 UTC) |
| Max loss | **6% trailing from highest equity** = `HWM_equity − $600` |
| Min trading days | **5** |
| Consistency | **20%** (post-8-Sep-2026; else 15%) |
| Max loss/trade | **2% floating** → **immediate permanent closure** (1% on $300K/$400K) |
| Split | **90%** |
| Leverage | FX **1:50**, indices/commodities **1:10**, crypto **1:2** |
| Fee (10K) | **$86.66** |

### 7.3 Formulas

```text
# Instant Standard
daily_ref    = max(balance, equity) at 00:00 UTC
daily_breach = (daily_ref - equity) >= 0.03 * daily_ref

reset_ref    = max(balance, equity) at 00:00 UTC
hwm          = max(previous_hwm, reset_ref)          # never down
max_floor    = hwm - 0.05 * 10_000 = hwm - 500
max_breach   = equity <= max_floor

consistency_ok = best_day_profit / total_profit < 0.15
max_loss_trade = 0.01 * 10_000 = $100
# strikes: 1st → split 50%, 2nd → split 25%, 3rd → breach

# Instant Pro
hwm_equity   = max(initial, highest equity, incl. floating)
max_floor    = hwm_equity - 0.06 * 10_000 = hwm_equity - 600
max_breach   = equity <= max_floor
consistency_ok = best_day_profit / total_profit < 0.20
max_loss_trade = 0.02 * 10_000 = $200      # immediate close
```

> **Instant Standard is EOD trailing**, not intraday: the floor updates from the
> higher of balance/equity at the 00:00 UTC reset. **Instant Pro is intraday**
> and follows the highest equity (floating included). Do not collapse them.

## 8. Other variants (Aqua Man / Elite / Flex)

- **Aqua Man:** Instant-style; **15% consistency**, **2% max loss/trade**
  (immediate). Full target/DD/fee `UNVERIFIED`.
- **Elite / Flex:** variant programs; parameters `UNVERIFIED`. Flex reportedly
  has no consistency and a different daily/max DD.
  These variants are listed for completeness only. Do not include them in a
  backtest selection set until fully verified.

## 9. Verification status

| Field | Status | Action |
|-------|--------|--------|
| 2-Step Standard 8%/5% / 5% / 8% static | `RESOLVED` | Official 2-Step Standard article. |
| 2-Step Standard daily = 5% of reset reference | `RESOLVED` | Official example ($102K → −$5.1K). |
| 2-Step Standard min days = 3 (≥0.5%) | `RESOLVED` | Official min-days article. |
| 2-Step Standard no consistency | `RESOLVED` | Consistency article omits it. |
| 2-Step Standard no per-trade max loss | `RESOLVED` | Max-loss policy scoped to Instant/Aqua Man. |
| 2-Step Standard leverage 1:100 / 1:50 | `RESOLVED` | Official 2-Step Standard article. |
| 2-Step Pro 10%/5% / 10% trailing / 50% | `RESOLVED` | Official 2-Step Pro article. |
| 2-Step Pro fixed-dollar trail ($1,000) | `RESOLVED` | Official worked examples. |
| 1-Step Standard 9% / 3% / 6% / 3 days | `RESOLVED` | Official 1-Step Standard article. |
| 1-Step Standard no listed consistency | `RESOLVED` | Consistency article omits it. |
| 1-Step Pro 6% / 3% / 6% lock / 5 days / 25% | `RESOLVED` | Official 1-Step Pro article. |
| 1-Step Pro still sold at 10K | `UNVERIFIED` | Filed under Legacy Models. |
| Instant Standard 3% / 5% EOD trail / 15% / 1% | `RESOLVED` | Official Instant Standard article. |
| Instant Standard three-strike 1% | `RESOLVED` | Max-loss article. |
| Instant Pro 3% / 6% trail / 20% / 2% | `RESOLVED` | Official Instant Pro article. |
| Instant Pro immediate 2% closure | `RESOLVED` | Max-loss article. |
| News cap 0.5% / 5 min / post-27-Apr-2026 | `RESOLVED` | Official news article. |
| EA / copier / hedging / martingale / SL | `RESOLVED` | Official EA + hedging articles. |
| All 10K fees | `PARTIAL` | Third-party list prices; PFR (17 Nov 2026) confirms Instant Standard $78; confirm at checkout. |
| Fee refund timing / Instant refund | `ESTIMATE` | Evaluation = 4th payout (per trackers); Instant refund not confirmed. |
| Activation fee | `NOT PUBLISHED` | Verify at checkout. |

## 10. Backtest preset (JSON)

```json
{
  "firm": "aquafunded",
  "as_of": "2026-12-05",
  "account_size": 10000,
  "profitable_day_threshold": 50,
  "programs": {
    "2step_standard": {
      "fee": 71.20,
      "fee_verified": "PARTIAL",
      "phases": [
        {"name": "P1", "target": 800, "daily_dd": 500, "daily_dd_mode": "pct_of_reset_reference", "daily_pct": 0.05, "daily_basis": "max_balance_equity_0000_UTC", "max_dd": 800, "max_dd_type": "static", "min_profitable_days": 3, "consistency": null},
        {"name": "P2", "target": 500, "daily_dd": 500, "daily_dd_mode": "pct_of_reset_reference", "daily_pct": 0.05, "daily_basis": "max_balance_equity_0000_UTC", "max_dd": 800, "max_dd_type": "static", "min_profitable_days": 3, "consistency": null},
        {"name": "FUNDED", "target": 0, "daily_dd": 500, "daily_dd_mode": "pct_of_reset_reference", "daily_pct": 0.05, "daily_basis": "max_balance_equity_0000_UTC", "max_dd": 800, "max_dd_type": "static", "min_profitable_days": 3, "consistency": null}
      ],
      "leverage": {"eval": {"fx": 100, "indices": 20, "commodities": 20, "crypto": 2}, "funded": {"fx": 50, "indices": 10, "commodities": 10, "crypto": 2}},
      "news": {"eval": "allowed", "funded": "profit_cap_0.5pct_per_cycle", "window_min": 5, "cap_usd": 50},
      "ea": {"eval": "allowed_own_strategy", "funded": "allowed_own_strategy", "addon": false},
      "payout": {"split": 0.90, "first_day": 14, "cycle_days": 14, "min": 100, "processing_fee": 0.03, "refund_with_payout": 4},
      "max_loss_per_trade": null,
      "max_margin_pct": 0.80,
      "inactivity_days": 30
    },
    "2step_pro": {
      "fee": 39.20,
      "fee_verified": "PARTIAL",
      "phases": [
        {"name": "P1", "target": 1000, "daily_dd": 500, "daily_dd_mode": "pct_of_reset_reference", "daily_pct": 0.05, "max_dd": 1000, "max_dd_type": "trail_fixed_amount", "trail_amount": 1000, "min_profitable_days": 0, "consistency": null},
        {"name": "P2", "target": 500, "daily_dd": 500, "daily_dd_mode": "pct_of_reset_reference", "daily_pct": 0.05, "max_dd": 1000, "max_dd_type": "trail_fixed_amount", "trail_amount": 1000, "min_profitable_days": 0, "consistency": null},
        {"name": "FUNDED", "target": 0, "daily_dd": 500, "daily_dd_mode": "pct_of_reset_reference", "daily_pct": 0.05, "max_dd": 1000, "max_dd_type": "trail_fixed_amount", "trail_amount": 1000, "min_profitable_days": 3, "consistency": 0.50}
      ],
      "leverage": {"eval": {"fx": 100, "indices": 20, "commodities": 20, "crypto": 2}, "funded": {"fx": 50, "indices": 10, "commodities": 10, "crypto": 2}},
      "news": {"eval": "allowed", "funded": "profit_cap_0.5pct_per_cycle", "window_min": 5, "cap_usd": 50},
      "payout": {"split": 0.90, "first_day": 14, "cycle_days": 14, "min": 100, "processing_fee": 0.03},
      "max_margin_pct": 0.80,
      "inactivity_days": 30
    },
    "1step_standard": {
      "fee": 90.40,
      "fee_verified": "PARTIAL",
      "phases": [
        {"name": "P1", "target": 900, "daily_dd": 300, "daily_dd_mode": "pct_of_reset_reference", "daily_pct": 0.03, "max_dd": 600, "max_dd_type": "trail_fixed_amount", "trail_amount": 600, "min_profitable_days": 3, "consistency": null}
      ],
      "leverage": {"eval": {"fx": 100, "indices": 20, "commodities": 20, "crypto": 2}, "funded": {"fx": 50, "indices": 10, "commodities": 10, "crypto": 2}},
      "news": {"eval": "allowed", "funded": "profit_cap_0.5pct_per_cycle", "window_min": 5, "cap_usd": 50},
      "payout": {"split": 0.90, "first_day": 14, "cycle_days": 14, "min": 100, "processing_fee": 0.03},
      "max_margin_pct": 0.80,
      "inactivity_days": 30
    },
    "1step_pro": {
      "fee": 100.00,
      "fee_verified": "PARTIAL",
      "legacy_model": true,
      "phases": [
        {"name": "P1", "target": 600, "daily_dd": 300, "daily_dd_mode": "pct_of_initial", "daily_pct": 0.03, "max_dd": 600, "max_dd_type": "trail_fixed_amount_capped_at_initial", "trail_amount": 600, "min_profitable_days": 5, "consistency": 0.25}
      ],
      "leverage": {"eval": {"fx": 100, "indices": 20, "commodities": 20, "crypto": 2}, "funded": {"fx": 50, "indices": 10, "commodities": 10, "crypto": 2}},
      "news": {"eval": "allowed", "funded": "profit_cap_0.5pct_per_cycle", "window_min": 5, "cap_usd": 50},
      "payout": {"split": 0.90, "first_day": 14, "cycle_days": 14, "min": 100, "processing_fee": 0.03},
      "max_margin_pct": 0.80,
      "inactivity_days": 30
    },
    "instant_standard": {
      "fee": 78.67,
      "fee_verified": "PARTIAL",
      "phases": [
        {"name": "FUNDED", "target": 0, "daily_dd": 300, "daily_dd_mode": "pct_of_reset_reference", "daily_pct": 0.03, "max_dd": 500, "max_dd_type": "trail_fixed_amount_eod", "trail_amount": 500, "min_profitable_days": 5, "consistency": 0.15, "max_loss_per_trade": 0.01}
      ],
      "leverage": {"fx": 50, "indices": 10, "commodities": 10, "crypto": 2},
      "news": {"eval": "allowed", "funded": "profit_cap_0.5pct_per_cycle", "window_min": 5, "cap_usd": 50},
      "payout": {"split": 0.90, "first_day": 14, "cycle_days": 14, "min": 100, "processing_fee": 0.03},
      "max_margin_pct": 0.80,
      "inactivity_days": 30
    },
    "instant_pro": {
      "fee": 86.66,
      "fee_verified": "PARTIAL",
      "phases": [
        {"name": "FUNDED", "target": 0, "daily_dd": 300, "daily_dd_mode": "pct_of_reset_reference", "daily_pct": 0.03, "max_dd": 600, "max_dd_type": "trail_fixed_amount_intraday_equity", "trail_amount": 600, "min_profitable_days": 5, "consistency": 0.20, "max_loss_per_trade": 0.02}
      ],
      "leverage": {"fx": 50, "indices": 10, "commodities": 10, "crypto": 2},
      "news": {"eval": "allowed", "funded": "profit_cap_0.5pct_per_cycle", "window_min": 5, "cap_usd": 50},
      "payout": {"split": 0.90, "first_day": 14, "cycle_days": 14, "min": 100, "processing_fee": 0.03},
      "max_margin_pct": 0.80,
      "inactivity_days": 30
    }
  }
}
```

## 11. Backtest implementation checklist

- [ ] 2-Step Standard: 8%/5% targets, **5% daily of reset reference**,
      **8% static**, **3 profitable days** per phase.
- [ ] Use **fixed-dollar trailing**: `floor = HWM − rate × initial`, never
      `HWM × (1 − rate)`.
- [ ] 2-Step Pro: 10%/5%, 5% daily, **$1,000 trail**, 50% funded, 0 eval days.
- [ ] 1-Step Standard: 9% / 3% daily / **$600 trail** / 3 days.
- [ ] 1-Step Pro: 6% / **3% of initial** / **$600 trail locking at $10,000** /
      5 days / 25%.
- [ ] Instant Standard: 3% daily / **5% EOD trail** / 15% / **1% three-strike**.
- [ ] Instant Pro: 3% daily / **6% intraday-equity trail** / 20% / **2% immediate**.
- [ ] Apply **$50-per-cycle news-profit cap** in the 5-min window (funded).
- [ ] Model **90%** split, 3% processing fee, $100 min, 14-day cycle.
- [ ] Enforce 30-day inactivity and max 80% margin per position.
- [ ] Record all `PARTIAL`/`UNVERIFIED` fees and legacy flags in the manifest.
