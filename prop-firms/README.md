# $10,000 Prop-Firm Rulebooks — EA + News Trading (6 Firms)

Per-firm, machine-usable rulebooks for six prop firms that sell a **$10,000**
account and permit **Expert Advisors (EAs)** and **news trading**, subject to the
phase-specific conditions documented in each file.

> **Authoritative source.** Each firm's own website/help centre is the source of
> truth. Independent trackers are used only to cross-check and are flagged.
> Where a firm page conflicts with these files, the firm wins.
>
> **Compiled:** 2026-12-05. **Rules last checked:** 2026-12-05.
> Anything marked `ESTIMATE`, `UNVERIFIED`, `CONFLICTING`, `VERSIONED` or
> `NOT PUBLISHED` must not be treated as settled. Re-verify before buying an
> account or publishing a backtest that depends on it.

## Files

| Firm | File | Account types covered |
|------|------|-----------------------|
| Funded Trading Plus (FT+) | [funded-trading-plus.md](funded-trading-plus.md) | Instant, 1-Step Express, 2-Step Classic |
| City Traders Imperium (CTI) | [city-traders-imperium.md](city-traders-imperium.md) | Instant, Direct Funding, 1-Step, 2-Step |
| E8 Markets | [e8-markets.md](e8-markets.md) | Single-phase only (Pro, Classic, One, Zero, Signature) — **no Instant/2-Step currently** |
| FTMO | [ftmo.md](ftmo.md) | Instant, 1-Step, 2-Step (Standard / Swing) |
| FundedNext | [fundednext.md](fundednext.md) | **$10K: Stellar Instant, Stellar Lite only**; Stellar 1-Step/2-Step start at $6K |
| AquaFunded | [aquafunded.md](aquafunded.md) | Instant (Std/Pro), 1-Step (Std/Pro), 2-Step (Std/Pro), Aqua Man/Elite/Flex variants |

## How the files are organised

Every firm file follows the same layout so an agent can parse it without
per-firm special casing:

1. **Firm snapshot** — entity, platforms, instruments, account lineup.
2. **Official sources** — the exact pages each figure came from.
3. **Common rules** — EA, news, prohibited practices, payouts, inactivity,
   stop-loss, hedging, devices (these apply across account types unless a
   section overrides them).
4. **Account-type sections** — one section per program, each with a `$10,000`
   parameter table, drawdown/pass formulas, and backtest notes.
5. **Verification status** — `RESOLVED` vs `ESTIMATE` / `UNVERIFIED` /
   `CONFLICTING` / `VERSIONED` / `NOT PUBLISHED` fields and what to do about
   each (tags defined below).
6. **Backtest preset (JSON)** — normalised, with verification flags.
7. **Backtest implementation checklist** — the concrete kernel behaviour to
   model.

## Modelling primitives (shared by all firms)

All six files reduce to the same primitive set so a single kernel can evaluate
them:

```text
initial_balance        = 10_000 USD
fee                    = one-time challenge fee (USD unless stated)
phases                 = ordered list: [P1, P2?, FUNDED]  (Instant = [FUNDED])
target_pct[i]          = profit target of phase i (0 for funded/instant)
daily_dd_pct[i]        = daily loss limit of phase i (None = unlimited)
daily_dd_mode[i]       = PCT_OF_INITIAL | PCT_OF_RESET_REFERENCE
daily_basis[i]         = INITIAL_BALANCE | PRIOR_DAY_CLOSE | max(balance,equity)
max_dd_pct[i]          = total loss limit of phase i
max_dd_type[i]         = STATIC | TRAIL_EOD | TRAIL_INTRADAY | TRAIL_BALANCE
                         | TRAIL_FIXED_AMOUNT
trail_amount[i]        = fixed USD distance for TRAIL_FIXED_AMOUNT
trail_cap[i]           = optional floor ceiling (e.g. lock at initial balance)
reset_time[i]          = server-time daily reset
min_profitable_days[i] = count of days with closed PnL >= 0.5% of initial
profitable_day_thresh  = 0.5% of initial = 50 USD (all six firms)
consistency[i]         = max share of total profit allowed from best day
leverage[i]            = per asset class and phase
news_eval              = ALLOWED | WINDOW | BAN
news_funded            = ALLOWED | PROFIT_CAP | WINDOW | BAN
news_window_min        = minutes either side of release
ea_eval / ea_funded    = ALLOWED | ADDON | CONDITIONAL | BAN
payout_split           = trader share
payout_cycle           = days / business days
payout_min             = minimum withdrawal
```

> **Daily DD is not always a percentage of the reference.** A firm can charge a
> **fixed dollar amount** (e.g. FTMO 2-Step `$500`) or **X% of the reset
> reference** (e.g. AquaFunded `5% of max(balance,equity)`). Use
> `daily_dd_mode`; do not collapse them into one number. At $10K the start
> values coincide, but they diverge as the account grows.
>
> **Trailing DD is not always a percentage of the HWM.** Several firms trail a
> **fixed dollar amount** equal to `rate × initial_balance`:
> `floor = HWM − trail_amount` (AquaFunded) or `floor = min(HWM − trail_amount,
> initial_balance)` (FT+ / E8 One lock). This is different from
> `floor = HWM × (1 − rate)`. Model the **fixed amount**; verify in the firm
> file.

## Rule precedence (when sources disagree)

1. Firm's own live terms page (highest).
2. Firm's current help-centre article for that exact program and size.
3. Independent trackers cross-checked across ≥2 sources — recorded as
   `ESTIMATE`, never as a firm rule.
4. These files (lowest).

### Verification tags

| Tag | Meaning |
|-----|---------|
| `RESOLVED` | Taken from the firm's own live page / help article for the exact program and size. |
| `ESTIMATE` | Taken from named independent tracker(s) because the firm page was unavailable or does not publish it; cross-checked where possible. **Not a firm statement.** |
| `PARTIAL` | Some sub-fields are resolved, others remain open; see the inline flags. |
| `VERSIONED` | True only for accounts bought/reset inside a stated date window; earlier cohorts differ. |
| `CONFLICTING` | Sources disagree and the conflict is unresolved. |
| `NOT PUBLISHED` | No source (official or independent) located. |
| `UNVERIFIED` | Declared modelling assumption; no located source. |

If an agent finds a conflict, it MUST emit `RULE_CONFLICT` and refuse to publish
a result that depends on the disputed field until it is resolved. A value from an
`ESTIMATE` field may be used in a backtest only if the run manifest records it as
an estimate and the result is not presented as firm-rule-verified.

## Non-negotiable backtest conventions

- **Daily drawdown** is measured on **equity** (balance + floating PnL − costs)
  unless the firm explicitly says balance.
- **Max drawdown** references the **initial balance** for `STATIC`, the
  **high-water mark** for trailing types, and must never be inferred from the
  slice of data being tested.
- **Costs** (spread, commission, swap, slippage) belong in the equity path and
  therefore in every drawdown/consistency calculation. Defaults from the
  repository contract: spread `0.35 USD/oz` round trip, swap
  `-0.05 USD/oz/night`, slippage `0.10 USD/oz/side`, commission `0.00`.
- **News windows** use the firm's clock (server time), not the backtest clock.
  The high-impact calendar (Forex Factory red folder / Myfxbook / firm list)
  must be pinned and stored in the manifest.
- **Phase transitions** happen only when the target **and** the minimum
  profitable-day condition are both met with all positions closed, unless the
  firm says otherwise.
- **Payouts** are modeled at the firm's payout bar; profit is not withdrawable
  intra-cycle merely because it exists.
- **Temporal split**: selection and rule tuning use the LEARNING slice only; the
  locked winner gets exactly one frozen TEST evaluation. No rule discovery on
  TEST. (See the repository `AGENTS.md` §3 for the exact date bounds.)

## Universal definitions

| Term | Definition used here |
|------|----------------------|
| **Initial balance** | Account size at phase start. For P2 and funded, fresh $10,000 unless stated. |
| **Equity** | Balance + open PnL − accrued costs (spread, swap, commission, slippage). |
| **Balance** | Closed-trade cash only. |
| **Daily reset** | Server-time boundary at which the daily loss reference is re-based. |
| **Trading day** | A day with ≥1 executed entry, unless the firm defines a "profitable day". |
| **Profitable day** | Closed net PnL ≥ **0.5% of initial balance = $50** for firms that use it (verify per firm). |
| **High-water mark (HWM)** | Highest balance/equity reached (exact field differs per firm). |
| **Static drawdown** | Floor fixed at `initial × (1 − max_dd)`, never trails. |
| **Trailing drawdown** | Floor rises with HWM; never falls. Two forms exist: **percentage** (`HWM × (1 − rate)`) and **fixed-dollar** (`HWM − rate × initial`). |
| **Fixed-dollar trailing** | `floor = HWM − rate × initial_balance`, optionally capped at the initial balance (`floor = min(..., initial)`). Used by AquaFunded, FT+ and E8 One. |
| **Daily reference** | The balance/equity value a daily-loss limit is measured from (initial, prior-day close, or `max(balance,equity)` at reset). The limit may be a % of it or a fixed dollar amount. |
| **Consistency rule** | Best single day's profit ÷ total profit ≤ X%. Breach usually does **not** close the account; it blocks payout/passing until satisfied. |
| **News window** | Period `[release − w, release + w]` in which specified actions are restricted on affected instruments. |
| **Bracketing** | Simultaneous buy-stop + sell-stop around a price/news event. Banned almost everywhere. |
| **Tick scalping** | Trades held seconds; thresholds differ (often <30 s or <2 min). |
| **HFT** | Ultra-high-frequency order flow; banned everywhere here. |
| **Arbitrage** | Latency/reverse/hedge arbitrage; banned everywhere here. |

## Generic pass / breach

```text
pass_phase(i) = equity >= initial * (1 + target_pct[i])
                AND profitable_days_count >= min_profitable_days[i]
                AND all_positions_closed
                AND no_hard_breach

hard_breach =
      (equity <= initial * (1 - max_dd_pct))                    # static
   or (equity <= HWM * (1 - max_dd_pct))                        # trailing %
   or (equity <= HWM - trail_amount)                            # trailing fixed $
   or (equity <= min(HWM - trail_amount, initial))              # fixed $, capped
   or (daily_ref - equity >= daily_amount)                      # daily
   or firm_specific_guard                                       # e.g. per-symbol

daily_amount = daily_dd_pct * initial                           # PCT_OF_INITIAL
            or daily_dd_pct * daily_ref                         # PCT_OF_RESET_REFERENCE
```

## Disclaimer

These files are a **research and backtesting aid**, not financial advice and not
a substitute for the firm's contract. A prop-firm backtest is only valid if it
uses the firm's current, exact rulebook for the exact program and size being
traded. Where a file and the firm disagree, the firm wins.

The pre-split combined rulebook is retained at
[`../archive/10k-prop-firms-ea-news-rulebook.md`](../archive/10k-prop-firms-ea-news-rulebook.md)
for historical reference only; it is superseded by the per-firm files above.
