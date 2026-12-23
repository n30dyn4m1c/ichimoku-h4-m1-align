# Experimental EAs

Strategies here are **experimental** — newer, less battle-tested than the two
main alignment EAs, and shipped for research and demo testing. Backtest and
forward-test on a demo account before risking capital. See the top-level
[Disclaimer](../README.md#️-disclaimer).

All experimental EA files are prefixed `experimental-` so they're easy to
tell apart from the two main builds at a glance. The MS-W1-D1 build (section
6) is an exception: it lives in the main README table but is new and
unbacktested, so it's documented and tracked here alongside the
experimental builds until it has earned main-build status.

> **Promoted, 2026-08-18 — since superseded.** The **H1-bias bottom-up
> stack** (section 20) became the code behind both main builds (magics
> `20260850` / `20260852`), replacing the top-down alignment builds now in
> [`archives/`](../archives/). It was itself replaced two days later by the
> M1-strict cloud-bias build below. The experimental file stays here as the
> reference copy and as the parent of the D1-ladder fork (section 21).

> **Promoted, 2026-08-20.** The **M1-strict cloud-bias build** (section 26) is
> now the code behind both main builds, `ichimoku-h4-m1-vps-ea.mq5` (magic
> `20260858`) and `ichimoku-h4-m1-mt5pc-ea.mq5` (magic `20260860`) — the most
> profitable iteration of the cloud-bias experiment so far (user report
> 2026-08-20, $100 → $14000 on Jan–Aug 2026 data). The bottom-up bias-stack
> builds it replaced are in [`archives/`](../archives/) as the
> `-archived20260820` pair. The experimental file stays here as the
> reference copy.

> **Promoted, 2026-08-23.** The **robustness pack** (section 36) — five
> hardening changes, R2 through R6, with no change to the trading logic — is
> now carried by both main builds. The pre-pack versions are in
> [`archives/`](../archives/) as the `-archived20260823` pair. The main
> builds, not the experiments, are where changes to the live strategy belong.

---

## 1. H4-M1 PO3 Alignment EA

**File:** `experimental-h4-m1-po3-ea.mq5`
**Magic number:** `20260502`

The same 6-timeframe (H4→M1) Ichimoku alignment entry as the main
[H4-M1 EA](../README.md#entry-logic), extended with **PO3
dealing-range** location filters (the power-of-three price-level concept by
Hopiplaka) for entry gating and tiered take-profits. Ichimoku decides *when*
to trade; PO3 decides *whether the location is worth it* and *how far to
hold*.

### PO3 dealing ranges

A fixed grid of power-of-three price levels: every multiple of `3^n ×
InpPO3Unit`. On gold with `InpPO3Unit = 1.0` the base grid (`3^4 = 81`) is
…3888, 3969, 4050, 4131…; a level whose multiple carries a higher power of 3
outranks its neighbours (3888 = 16 × 3⁵ is a 243-grade level, 4374 = 2 × 3⁷ a
2187-grade one). The dealing range containing price is `floor(price / step)
× step` to that plus `step`; its midpoint is **equilibrium**, the lower half
**discount**, the upper half **premium**.

- **Bias filter** (`InpPO3BiasFilter`): if the recent H4 extreme (`InpPO3BiasBars`
  bars, default 180) tagged or raided a major level (`3^InpPO3BiasPower`,
  default 729-grade, within `InpPO3BiasTolFrac` of the base rung) and price
  was rejected away from it, entries *against* that rejection are blocked
  until price reclaims the level or an opposite-side tag supersedes it.
- **Room filter** (`InpPO3RoomFilter`): an entry is skipped when the first
  strong level (`3^InpPO3StrongPower`, default 243-grade) ahead in the trade
  direction is closer than `InpPO3MinRR ×` the ATR stop distance — no buying
  into a ceiling, no selling into a floor.
- **Tiered take-profits**: half of each order batch targets **TP1**, the
  nearest base rung worth at least `InpPO3MinRR` R; the other half targets
  **TP2**, the nearest strong level beyond TP1. Both are front-run by
  `InpPO3BufferATR × ATR(M15)` since price often stalls just short of a
  level. A tier with no qualifying level within `InpPO3MaxRR` R gets no TP —
  those orders stay runners managed by the M15 Kijun exit.

Entry alerts include the PO3 context, e.g. `PO3 243[3888-4131] 39% discount |
TP1 3890.12 TP2 runner`. For non-gold symbols set `InpPO3Unit` to the
instrument's convention (e.g. `0.0001` for 5-digit FX pairs so a 243 range
spans 0.0243; `0.01` for a cents-based intraday grid on metals).

### Exit logic

Orders that reached their PO3 take-profit close there. Everything remaining
is closed when the M15 close crosses the M15 Kijun-sen against the trade's
direction (long closes below the M15 Kijun, short closes above it).
Independently of that signal exit, every position carries an `ATR(M15) ×
InpATRMultiplier` stop loss.

### PO3 inputs

| Parameter | Default | Description |
|-----------|---------|--------------|
| `InpUsePO3` | `true` | Use PO3 dealing-range levels for take-profits and entry filters |
| `InpPO3Unit` | 1.0 | Price per PO3 unit (1.0 = whole dollars on gold; 0.0001 for 5-digit FX) |
| `InpPO3BasePower` | 4 | Base rung = 3^power units (4 → 81) |
| `InpPO3StrongPower` | 5 | Strong level = 3^power units (5 → 243) |
| `InpPO3MinRR` | 1.5 | Minimum reward:risk for a level to qualify as a TP (also the room-filter threshold) |
| `InpPO3MaxRR` | 8.0 | Levels beyond this R-multiple are ignored (order stays a runner) |
| `InpPO3BufferATR` | 0.25 | Front-run TP buffer = ATR(M15) × this |
| `InpPO3RoomFilter` | `true` | Skip entries without `MinRR` room to the next strong level |
| `InpPO3BiasFilter` | `true` | Block entries against a recent rejection off a major level |
| `InpPO3BiasPower` | 6 | Major level for the bias filter = 3^power units (6 → 729) |
| `InpPO3BiasBars` | 180 | H4 bars scanned for a major-level rejection |
| `InpPO3BiasTolFrac` | 0.4 | Rejection tag tolerance, as a fraction of the base rung |

All other inputs (Ichimoku periods, risk protection, equity sizing, equity
alert) are identical to the [main H4-M1 EA](../README.md#configuration-inputs).

### Status & caveats

- Distinct magic number (`20260502`, vs. `20260501` for the base H4-M1 EA) so
  the two can run on the same account/symbol without colliding.
- The PO3 grid is a fixed, hand-picked price scale — it needs to be tuned per
  instrument (`InpPO3Unit`) and re-checked if a symbol's price range shifts
  materially over time.

---

## 2. H1-M1 Time-Theory Reversion EA

**File:** `experimental-h1-m1-reversion-ea.mq5`
**Magic number:** `20260722` (runs independently of the other EAs)

A **mean-reversion** EA — the logical opposite of the trend/alignment builds. It
fades an over-extended H1 Ichimoku trend back to a flat Kijun, timed by Ichimoku
*time theory* and triggered by lower-timeframe momentum or a liquidity-raid
rejection candle. Run it on its own instance; don't mix it with the alignment
logic on the same symbol (the two would fight each other).

### Core idea

After price has trended away and stayed **off the H1 Kijun for one of the
Ichimoku time cycles** (9, 17, 26 or 33 bars, ±2) while the **Kijun has gone
flat**, the extended move is "due" to snap back. The flat Kijun becomes a magnet;
the trade is taken *toward* it, *against* the prevailing trend.

---

### Entry — all gates must pass (checked per new M1 bar, per symbol)

Evaluated in `CheckReversion()`. The trade bails the moment any gate fails.

| # | Gate | Rule | Input(s) |
|---|------|------|----------|
| 1 | **Extension** | Last H1 close is ≥ `InpFarATRMult × ATR(H1)` from the Kijun. Above ⇒ **sell** back down; below ⇒ **buy** back up (sets direction). | `InpFarATRMult` |
| 2 | **Trend to fade** | The reversion fires only *against* an established H1 Ichimoku trend: a **sell** needs a **bullish** H1 trend (close above the Kumo **and** Tenkan > Kijun); a **buy** needs the bearish mirror. | `InpUseTrendFilter` |
| 3 | **Time theory** | Consecutive H1 candles since the last Kijun touch (the "break away") must equal an Ichimoku cycle — `9, 17, 26, 33` ± tolerance. A "touch" = the Kijun inside a candle's high–low; the count resets to 0 on any touch, so streaks *between* cycles (13, 30, …) don't qualify, and a streak longer than every window is rejected too. | `InpTimeCycles`, `InpTimeTol` |
| 4 | **Flat Kijun** | Kijun's move over the last `InpFlatBars` H1 bars ≤ `InpFlatATRMult × ATR(H1)`. | `InpFlatBars`, `InpFlatATRMult` |
| 5 | **A trigger fires** | Either trigger below (both configurable). | see below |

**Trigger A — M5 Kijun cross** (`InpUseM5Cross`)
A *fresh* M5 close cross of the M5 Kijun in the reversion direction (the H1
"breakout close" confirmation on the lower timeframe). For a sell: the prior
closed M5 bar was at/above the M5 Kijun and the last closed M5 bar is below it.

**Trigger B — Rejection candle raiding liquidity** (`InpUseRejection`)
The last closed H1 candle is a **long-wicked, small-body** candle (wick ≥
`InpRejWickFrac` of range, body ≤ `InpRejBodyFrac`) whose wick **raids an
unliquidated fractal swing** and closes back inside it. Swing liquidity is mapped
across three timeframes, checked **Daily → H4 → H1**; a raid of any one qualifies:

| Timeframe | Bars scanned | Input |
|-----------|--------------|-------|
| Daily | 50 | `InpRaidBarsD1` |
| H4 | 300 | `InpRaidBarsH4` |
| H1 | 500 | `InpRaidBarsH1` |

- A **swing point** is a fractal high/low with `InpSwingWing` lower/higher bars on each side.
- **Raid + reject**: the H1 rejection wick pokes *beyond* the level and the close comes back *inside* it.
- **Unliquidated** (`InpRequireUnraided`, default on): no more-recent closed bar *on that timeframe* has exceeded the level since it formed — the resting liquidity is still there. Set a timeframe's bar count to `0` to disable it.

---

### Exit & stop management

- **Take profit** — the **H1 Kijun** (the reversion target), fixed at entry, attached to the order. A setup whose Kijun is inside the broker's minimum stop distance is skipped.
- **Initial stop (Stage 1)** — the **H1 signal candle's own extreme** (its high for a sell, low for a buy) + `InpSLBufferATR × ATR(H1)`, widened to the broker minimum if needed. A tight stop just past the rejection/raid wick ⇒ **small risk**.
- **M15 Kijun trail (Stage 2)** — once a **closed M15 candle prints clearly beyond the M15 Kijun** in the trade direction ("clearly" = ≥ `InpM15ClearATR × ATR(M15)` past it), the stop is moved to the **M15 Kijun** itself, padded by `InpM15SLBufferATR × ATR(M15)`. It re-evaluates each new M15 bar — following the Kijun as it drifts — **only ever tightens** (a short's stop only moves down, a long's up), and never sits inside the broker minimum.

---

### Risk sizing

Identical equity-scaled sizing to the alignment EAs — `GetEquityRisk()`
picks order count and lot size from account equity; above $8000 `RiskBasedLots()`
sizes so the initial stop risks `InpHighEquityRiskPct`% of equity across the
batch. Because the initial stop is tight, the same % risk buys a larger position
than a wide swing stop would.

---

### Full setup at a glance (sell example)

```
Trend up (price above Kumo, Tenkan > Kijun)
   └─ price ≥ 2·ATR(H1) above a FLAT Kijun
        └─ 9 / 17 / 26 / 33 H1 candles (±2) since last Kijun touch
             └─ trigger: M5 Kijun cross down  OR  H1 rejection candle
                         raiding an unraided D1/H4/H1 swing HIGH
                  └─ SELL
                     • TP  = H1 Kijun
                     • SL  = H1 signal-candle high (tight)
                     • then M15 closes clearly below M15 Kijun
                          → trail SL to the M15 Kijun (padded)
                          → keep tightening each M15 bar as it drifts
```

Buy setups are the exact mirror (downtrend, price below the Kijun, swing lows,
M5 cross up, M15 closes above the M15 Kijun).

---

### Key inputs

| Group | Parameter | Default | Purpose |
|-------|-----------|---------|---------|
| Setup | `InpFarATRMult` | 2.0 | "Far from Kijun" threshold (× ATR H1) |
| Setup | `InpUseTrendFilter` | `true` | Only fade an established H1 Ichimoku trend |
| Setup | `InpTimeCycles` / `InpTimeTol` | `9,17,26,33` / 2 | Ichimoku time cycles (bars since last touch) ± tolerance |
| Setup | `InpFlatBars` / `InpFlatATRMult` | 5 / 0.25 | Flat-Kijun window and tolerance |
| Triggers | `InpUseM5Cross` | `true` | Enable the M5 Kijun-cross trigger |
| Triggers | `InpUseRejection` | `true` | Enable the liquidity-raid rejection trigger |
| Triggers | `InpRejWickFrac` / `InpRejBodyFrac` | 0.55 / 0.35 | Rejection candle wick/body shape |
| Triggers | `InpRaidBarsD1/H4/H1` | 50 / 300 / 500 | Swing-liquidity scan depth per timeframe (0 = off) |
| Triggers | `InpSwingWing` | 2 | Fractal half-width for raid swings |
| Triggers | `InpRequireUnraided` | `true` | Require resting (unliquidated) liquidity |
| Stops | `InpSLBufferATR` | 0.10 | Initial-stop padding (× ATR H1) |
| Stops | `InpM15ClearATR` | 0.1 | "Clearly beyond M15 Kijun" buffer (× ATR M15) |
| Stops | `InpM15SLBufferATR` | 0.1 | Trailed-stop padding beyond the M15 Kijun (× ATR M15) |
| Risk | `InpATRPeriod` | 14 | ATR period (H1 and M15) |
| Risk | `InpMaxSpreadPoints` | 60 | Spread filter (0 = off) |
| Risk | `InpHighEquityRiskPct` | 1.0 | % equity risked per trade above $8000 |

The equity/alert inputs (`InpMinProfitTrigger`, `InpWithdrawProfitPct`,
`InpCheckDay`, `InpResetBaseline`, `InpSendPush`) are the same as the main
EAs — see the [README](../README.md#configuration-inputs).

---

### Status & caveats

- **Not yet compiled/backtested here** — needs an F7 compile in MetaEditor and a Strategy-Tester + demo run before live use.
- **"Unliquidated" is judged at each timeframe's own resolution** — a daily level is "untouched" if no later *daily* bar's high exceeded it; an intraday poke within the still-forming daily bar isn't captured at daily resolution.
- **Trend filter vs. flat Kijun** — compatible by design (a strong extension where price ran away and the Kijun flattened underneath), but if live setups get filtered out because the Kijun is still gently sloping, loosen `InpFlatATRMult`.
- **M15 trail** — the Stage-2 stop trails to the **M15 Kijun** (padded), re-evaluated each M15 bar and tightening only; it does not use M15 fractal swings.

---

## 3. M1-M5 Breakout Alignment EA

**File:** `experimental-m1-m5-breakout-ea.mq5`
**Magic number:** `20260717`

A fast, 2-timeframe variant of the alignment idea: instead of requiring
agreement across six timeframes down to H4, it only requires **M5 and M1**
to align, but demands each close clear the cloud by a minimum ATR distance
so marginal breakouts that merely graze the cloud edge don't qualify.
Designed for quicker, more frequent signals than the main EAs at the cost of
a much shorter-term (and noisier) trend anchor.

### Entry logic

Runs on every new M1 bar close, per symbol. `CheckAlign()` on each of M5 and
M1 requires price *and* Chikou above/below Tenkan, Kijun, and the cloud —
same rule table as the main EAs (see [README](../README.md#entry-logic)) — plus
a breakout-strength buffer: the close must clear the cloud by at least
`InpMinBreakoutATR × ATR(tf)` on that timeframe (each of M5 and M1 uses its
own ATR), not merely sit on the other side of it. Set `InpMinBreakoutATR = 0`
to disable the buffer and accept a bare cloud break. If the buffer is
enabled but the ATR value isn't available, the signal is skipped entirely
rather than trading unfiltered. A trade opens only when **both M5 and M1**
agree on direction and no position is already open on that symbol.

### Exit logic

Every position carries an `ATR(M1) × InpATRMultiplier` stop loss (note: ATR
is computed on **M1** here, not M15 as in the main EAs). Once a trade is in
profit by at least `InpTrailActivateATR × ATR(M5)`, an **ATR chandelier
trailing stop** takes over: the stop is re-computed every new M1 bar as
`highest high since entry − InpTrailATR × ATR(M5)` for longs (`lowest low +
InpTrailATR × ATR(M5)` for shorts), using the extreme of the M5 bar that is
still forming so a peak is locked in before it retraces. The trail only ever
tightens and never sits inside the broker's minimum stop distance. Its
behavior is set by `InpTrailMode`: `0` disables the trail entirely (the
original Kijun-only exit), `1` trails every profitable trade, and `2`
(default) trails only when the market is choppy — ADX(M5) below
`InpChopADXLevel` (default 22) — standing down in trending markets so the M5
kijun-cross close rides the trend. The M5 kijun-cross close remains as the
final fallback exit for trades that never arm the trail.

### Risk protection & equity sizing

Identical `InpUseStopLoss` / `InpMaxSpreadPoints` / `InpHighEquityRiskPct`
risk protection and the same `GetEquityRisk()` equity-tiered position sizing
as the main EAs — see [README](../README.md#equity-based-position-sizing).

### Inputs

| Parameter | Default | Description |
|-----------|---------|--------------|
| `Symbols` | `GOLDm#` | Comma-separated list of symbols to watch (up to 60) |
| `Tenkan` / `Kijun` / `SenkouB` | 9 / 26 / 52 | Ichimoku periods |
| `Slippage` | 30 | Maximum allowed slippage, in points |
| `InpMinBreakoutATR` | 0.5 | Min close distance beyond the cloud, in ATR multiples per timeframe (`0` = off) |
| `InpUseStopLoss` | `true` | Attach an ATR(M1)-based stop loss to every entry |
| `InpATRPeriod` | 14 | ATR period, computed on M1 |
| `InpATRMultiplier` | 3.0 | Stop distance = ATR(M1) × multiplier |
| `InpMaxSpreadPoints` | 60 | Max spread (points) to allow an entry; `0` disables |
| `InpHighEquityRiskPct` | 1.0 | % of equity risked per trade once equity exceeds $8000 |
| `InpTrailMode` | `TRAIL_CHOPPY` | 0 = off, 1 = always, 2 = choppy-only via ADX(M5) |
| `InpTrailATR` | 2.0 | Chandelier trail distance = ATR(M5) × multiplier |
| `InpTrailActivateATR` | 1.0 | Arm the trail once profit ≥ ATR(M5) × multiplier |
| `InpADXPeriod` | 14 | ADX period for choppy-market detection (M5) |
| `InpChopADXLevel` | 22.0 | ADX below this = choppy → trail on in auto mode |

The equity/alert inputs (`InpMinProfitTrigger`, `InpWithdrawProfitPct`,
`InpCheckDay`, `InpResetBaseline`, `InpSendPush`) are the same as the main
EAs — see the [README](../README.md#configuration-inputs).

### Technical notes

- **Magic number:** `20260717` — independent from the other EAs, so it can run alongside them without interfering.
- **State recovery:** `SyncStateFromPositions()` rebuilds per-symbol direction state from open positions filtered by magic number on every tick, same as the main EAs.
- **Per-symbol M1 gating:** each symbol only re-evaluates entry/exit logic once per newly closed M1 bar.

### Status & caveats

- Shortest-timeframe anchor of all the EAs in this repo (M5, vs. H1 or H4 for
  the others) — expect more signals, more noise, and a stop/exit cadence
  tuned for fast moves rather than sustained trends.
- Not yet extensively backtested here — run it in the Strategy Tester and on
  demo before considering live capital.

---

## 4. M30-M1 Breakout Alignment EA

**File:** `experimental-m30-m1-breakout-ea.mq5`
**Magic number:** `20260723`

A shorter-anchor clone of the main [H1-M1 alignment EA](../README.md#entry-logic).
It runs the **exact same** 4-of-4 Ichimoku alignment entry and M5 Kijun exit,
but drops the top timeframe: instead of aligning **H1→M1** it aligns
**M30→M1**. This is a **trend/breakout alignment** build (all timeframes must
agree in one direction) — *not* a reversion EA.

### Entry logic

Runs on every new M1 bar close, per symbol. `CheckAlign()` on each of **M30,
M15, M5, M1** requires price *and* Chikou above/below Tenkan, Kijun, and the
cloud — the same rule table as the main EAs (see
[README](../README.md#entry-logic)). A trade opens only when **all four
timeframes** agree on direction and no position is already open on that symbol.
Because the highest anchor is M30 rather than H1, setups form and clear faster
than the main H1-M1 build.

### Exit logic

Every position carries an `ATR(M15) × InpATRMultiplier` stop loss. Once a
trade is in profit by at least `InpTrailActivateATR × ATR(M5)`, an **ATR
chandelier trailing stop** takes over: the stop is re-computed every new M1
bar as `highest high since entry − InpTrailATR × ATR(M5)` for longs (`lowest
low + InpTrailATR × ATR(M5)` for shorts), using the extreme of the M5 bar
that is still forming so a peak is locked in before it retraces. The trail
only ever tightens and never sits inside the broker's minimum stop distance.
Its behavior is set by `InpTrailMode`: `0` disables the trail entirely (the
original Kijun-only exit), `1` trails every profitable trade, and `2`
(default) trails only when the market is choppy — ADX(M5) below
`InpChopADXLevel` (default 22) — standing down in trending markets so the M5
kijun-cross close rides the trend. The M5 kijun-cross close remains as the
final fallback exit for trades that never arm the trail.

### Risk protection & equity sizing

Identical `InpUseStopLoss` / `InpMaxSpreadPoints` / `InpHighEquityRiskPct`
risk protection and the same `GetEquityRisk()` equity-tiered position sizing
as the main EAs — see [README](../README.md#equity-based-position-sizing). ATR is
computed on **M15** (as in the H1-M1 EA), not M1.

### Inputs

| Parameter | Default | Description |
|-----------|---------|--------------|
| `Symbols` | `GOLDm#` | Comma-separated list of symbols to watch (up to 60) |
| `Tenkan` / `Kijun` / `SenkouB` | 9 / 26 / 52 | Ichimoku periods |
| `Slippage` | 30 | Maximum allowed slippage, in points |
| `InpUseStopLoss` | `true` | Attach an ATR(M15)-based stop loss to every entry |
| `InpATRPeriod` | 14 | ATR period, computed on M15 |
| `InpATRMultiplier` | 3.0 | Stop distance = ATR(M15) × multiplier |
| `InpMaxSpreadPoints` | 60 | Max spread (points) to allow an entry; `0` disables |
| `InpHighEquityRiskPct` | 1.0 | % of equity risked per trade once equity exceeds $8000 |
| `InpTrailMode` | `TRAIL_CHOPPY` | 0 = off, 1 = always, 2 = choppy-only via ADX(M5) |
| `InpTrailATR` | 2.0 | Chandelier trail distance = ATR(M5) × multiplier |
| `InpTrailActivateATR` | 1.0 | Arm the trail once profit ≥ ATR(M5) × multiplier |
| `InpADXPeriod` | 14 | ADX period for choppy-market detection (M5) |
| `InpChopADXLevel` | 22.0 | ADX below this = choppy → trail on in auto mode |

The equity/alert inputs (`InpMinProfitTrigger`, `InpWithdrawProfitPct`,
`InpCheckDay`, `InpResetBaseline`, `InpSendPush`) are the same as the main
EAs — see the [README](../README.md#configuration-inputs).

### Technical notes

- **Magic number:** `20260723` — independent from the other EAs, so it can run alongside them without interfering.
- **State recovery:** `SyncStateFromPositions()` rebuilds per-symbol direction state from open positions filtered by magic number on every tick, same as the main EAs.
- **Per-symbol M1 gating:** each symbol only re-evaluates entry/exit logic once per newly closed M1 bar; the weekly equity alert is gated on a new **M30** bar (the highest timeframe present).

### Status & caveats

- Shorter trend anchor than the main H1-M1 EA (M30 vs. H1) — expect more
  frequent signals and a faster exit cadence, at the cost of a noisier
  top-timeframe trend filter.
- Not yet extensively backtested here — run it in the Strategy Tester and on
  demo before considering live capital.

---

## 5. H4-M15 Alignment EA

**File:** `experimental-h4-m15-align-ea.mq5`
**Magic number:** `20260724`

A trimmed clone of the main [H4-M1 EA](../README.md#entry-logic) that keeps the
same H4 top anchor but stops the alignment at **M15** — it aligns **H4, H1,
M30, M15** and **disregards M5 and M1**. The idea is to keep the multi-hour
trend context of the H4-M1 build while cutting out the two lowest, noisiest
timeframes, so entries fire on a cleaner 4-timeframe agreement rather than
waiting for a full 6-timeframe stack down to M1.

### Entry logic

Runs on every new **M15** bar close, per symbol. `CheckAlign()` on each of
**H4, H1, M30, M15** requires price *and* Chikou above/below Tenkan, Kijun,
and the cloud — the same rule table as the main EAs (see
[README](../README.md#entry-logic)). A trade opens only when **all four
timeframes** agree on direction and no position is already open on that
symbol. Because M5 and M1 no longer have to line up, setups clear the entry
filter sooner than the full H4-M1 stack.

### Exit logic

Identical to the H4-M1 EA: all positions close when the **M15 close crosses
the M15 Kijun-sen** against the trade's direction (long closes below the M15
Kijun, short closes above it). Independently, every position carries an
`ATR(M15) × InpATRMultiplier` stop loss — the **same SL logic** as the main
H4-M1 build.

### Risk protection & equity sizing

**Same risk as the H4-M1 EA** — identical `InpUseStopLoss` /
`InpMaxSpreadPoints` / `InpHighEquityRiskPct` risk protection and the same
`GetEquityRisk()` equity-tiered position sizing (see
[README](../README.md#equity-based-position-sizing)). ATR is computed on **M15**,
exactly as in the H4-M1 EA.

### Inputs

| Parameter | Default | Description |
|-----------|---------|--------------|
| `Symbols` | `GOLDm#` | Comma-separated list of symbols to watch (up to 60) |
| `Tenkan` / `Kijun` / `SenkouB` | 9 / 26 / 52 | Ichimoku periods |
| `Slippage` | 30 | Maximum allowed slippage, in points |
| `InpUseStopLoss` | `true` | Attach an ATR(M15)-based stop loss to every entry |
| `InpATRPeriod` | 14 | ATR period, computed on M15 |
| `InpATRMultiplier` | 3.0 | Stop distance = ATR(M15) × multiplier |
| `InpMaxSpreadPoints` | 60 | Max spread (points) to allow an entry; `0` disables |
| `InpHighEquityRiskPct` | 1.0 | % of equity risked per trade once equity exceeds $8000 |

The equity/alert inputs (`InpMinProfitTrigger`, `InpWithdrawProfitPct`,
`InpCheckDay`, `InpResetBaseline`, `InpSendPush`) are the same as the main
EAs — see the [README](../README.md#configuration-inputs).

### Technical notes

- **Magic number:** `20260724` — independent from the other EAs, so it can run alongside them (including the base H4-M1 EA) without interfering.
- **State recovery:** `SyncStateFromPositions()` rebuilds per-symbol direction state from open positions filtered by magic number on every tick, same as the main EAs.
- **Per-symbol M15 gating:** each symbol only re-evaluates entry/exit logic once per newly closed **M15** bar (the lowest timeframe in the alignment set, vs. M1 in the H4-M1 EA); the weekly equity alert is still gated on a new **H4** bar.

### Status & caveats

- Fewer timeframes to satisfy than the main H4-M1 EA (4 vs. 6) and a
  coarser entry cadence (M15 bars vs. M1) — expect somewhat earlier, more
  frequent entries, without the fine M5/M1 timing confirmation.
- Not yet extensively backtested here — run it in the Strategy Tester and on
  demo before considering live capital.

---

## 6. MS-W1-D1 Alignment EA (and companion Python monitor)

**File:** `ichimoku-ms-w1-d1-ea.mq5`
**Magic number:** `20260806`

The slowest, rarest member of the family. Instead of aligning down to M1, it
requires **only three timeframes — MS (monthly) → W1 (weekly) → D1 (daily),
highest to lowest** — to agree. It targets multi-week/month trend trades, so
lower timeframes (H4 down to M1) are deliberately dropped: they would veto
almost every valid signal. Expect a handful of signals per year per symbol.

Because the signal is so rare, the companion **Python monitor** below is the
recommended way to watch for it (no VPS, no chart, no EA running) — use the EA
itself for backtesting in the Strategy Tester and for automated execution once
you trust the signal.

### Entry logic

`CheckAlign()` on each of MS, W1, and D1 requires price *and* Chikou above/
below Tenkan, Kijun, and the cloud — the same rule table as the main EAs (see
[README](../README.md#entry-logic)). A trade opens only when **all three
timeframes** agree on direction, no position is open on the symbol, and the
live spread passes `InpMaxSpreadPoints`. The stack and gating:

| Index | Timeframe | Role |
|-------|-----------|------|
| 0 | MS (PERIOD_MN1) | Highest — trend anchor |
| 1 | W1 | Intermediate |
| 2 | D1 | Lowest — bar-gating and exit reference (default) |

### Exit logic

All positions close when the close crosses the Kijun-sen **against** the trade
direction on `InpExitTF` (default **D1**; set it to **W1** to give trends more
room). Independently, every position carries an
`ATR(InpATRTF) × InpATRMultiplier` stop loss — `InpATRTF` defaults to **D1**
(an M15 stop is meaningless for a multi-week hold).

### Inputs

| Parameter | Default | Description |
|-----------|---------|--------------|
| `Symbols` | `GOLDm#` | Comma-separated list of symbols to watch (up to 60) |
| `Tenkan` / `Kijun` / `SenkouB` | 9 / 26 / 52 | Ichimoku periods |
| `Slippage` | 30 | Maximum allowed slippage, in points |
| `InpUseStopLoss` | `true` | Attach an ATR-based stop loss to every entry |
| `InpATRPeriod` | 14 | ATR period, computed on `InpATRTF` |
| `InpATRTF` | `PERIOD_D1` | ATR timeframe for the stop distance |
| `InpATRMultiplier` | 3.0 | Stop distance = ATR × multiplier |
| `InpExitTF` | `PERIOD_D1` | Exit when close crosses kijun on this TF (D1 or W1) |
| `InpMaxSpreadPoints` | 60 | Max spread (points) to allow an entry; `0` disables |
| `InpHighEquityRiskPct` | 1.0 | % of equity risked per trade once equity exceeds $8000 |
| `InpReentryCooldownSec` | 0 | Min seconds after an exit before re-entering the same symbol |

The equity/alert inputs (`InpMinProfitTrigger`, `InpWithdrawProfitPct`,
`InpCheckDay`, `InpResetBaseline`, `InpSendPush`) are the same as the main
EAs — see the [README](../README.md#configuration-inputs).

### Technical notes

- **Magic number:** `20260806` — independent from the other EAs.
- **State recovery:** `SyncStateFromPositions()` rebuilds per-symbol direction
  state from open positions filtered by magic number on every tick, same as
  the main EAs.
- **Per-symbol D1 gating:** each symbol only re-evaluates entry/exit logic
  once per newly closed **D1** bar (the lowest timeframe in the alignment
  set); the weekly equity alert is gated on a new D1 bar.
- **Backtesting:** test per-symbol in the Strategy Tester (set `Symbols` to a
  single symbol). Verify the monitor and EA agree on historical signals before
  trusting either.

### Status & caveats

- Very rare signals by design — a few per year per symbol. Do not judge it by
  trade count; the edge is a small number of large multi-week/month winners.
- The strict chikou condition (chikou must clear the reference candle's
  high/low 26 bars back) filters heavily even during clean trends — expect
  the monitor to read unaligned on many days where price looks "obviously"
  trending.
- ATR computed on D1 by default; if backtests show stops being hit in normal
  pullbacks, raise `InpATRMultiplier` before loosening the exit timeframe.

### Companion monitor (Python + GitHub Actions, no VPS)

A daily, free monitor that computes the *exact same* MS→W1→D1 alignment from
independent daily OHLC data and pushes a **Telegram** message when it fires —
no VPS, no chart, no EA needed. Located in `utilities/monitor/`, documented in the
[README](../README.md#ms-w1-d1-signal-monitor-python--github-actions).

- **Symbols:** BTC/USD, ETH/USD, XAUUSD, XAGUSD, US100, US30, EURUSD,
  GBPUSD, USDJPY, AUDUSD, USDCAD (edit `utilities/monitor/config.py`). The FX list is
  limited to common trending majors — high-volatility crosses like GBPJPY are
  deliberately excluded.
- **Data:** Yahoo Finance daily bars via `yfinance`; metals use the COMEX
  futures (`GC=F`, `SI=F`) as proxies for the XM spot symbols because Yahoo's
  spot symbols are delisted.
- **Logic:** `utilities/monitor/ichimoku.py` is a faithful port of `CheckAlign()` in
  the EA, including the chikou-offset handling — so the monitor and EA should
  agree on the signal.
- **Dedupe:** `state/state.json` remembers the last notified direction per
  symbol, so a signal that persists for weeks won't spam you daily. It only
  notifies on *new* alignments, direction flips, and clears.
- **Scheduling:** `.github/workflows/ms-w1-d1-monitor.yml` runs it daily at
  22:30 UTC on GitHub Actions for free, persisting the dedupe state between
  runs as a workflow artifact. Needs `TELEGRAM_BOT_TOKEN` and
  `TELEGRAM_CHAT_ID` secrets.
- **Status:** the Python port was verified against real data (it correctly
  flags fully-aligned trends and clears partial ones) but has not yet been
  cross-checked against the EA's backtest output — validate both before
  relying on either for execution decisions.

---

## 7. H4-M1 Kijun-Pullback EA (breakout exhaustion study)

**File:** `experimental-h4-m1-pullback-ea.mq5`
**Magic number:** `20260807` (independent of every other EA)

A fork of the main H4-M1 Alignment EA that adds a **pullback entry**: instead
of waiting for a full 6-TF re-alignment to re-enter after an exit, it buys
the trend's retracement to the **H4 Kijun** while the higher timeframes are
still aligned — trading WITH the trend, never against it.

### The study that motivated it

Empirical analysis on 2 years of hourly gold (`GC=F` from Yahoo, resampled to
H4 — a proxy for `GOLDm#`), using a faithful port of `CheckAlign()`:

| Finding (124 fresh H4 bullish episodes) | Rate |
|---|---|
| Retraced to touch the H4 Kijun | **96.8%** (median ~1.3 days) |
| Touched the H1 Kijun first | 100% (72% touch H1 Kijun before H4) |
| Touched the H4 cloud top / bottom | 66.9% / 41.9% |
| Entered the H4 cloud | 21.1% |
| Made a new high after the retrace | **95.2%** |

The retracement to the Kijun is the **rule, not the exception** — and it is
overwhelmingly a **continuation dip**, not a reversal. Key condition-split
results for buying the pullback (SL = touch-bar low − 0.1 ATR, TP = breakout
high):

| Condition | Win rate |
|---|---|
| All pullback buys | 51.7% |
| **Touch bar closes back above the H4 Kijun** | **61.6%** (vs 26.5% when it closes below) |
| Breakout extension ≥ 2 ATR(H4) | 60.5% (vs 47.6%) |
| Kijun flat | 59.6% (vs 45.6%) |
| ADX(H4) ≥ 30 | 53.4% (vs 48.9%) |

**Fading the breakout back to the Kijun (counter-trend) won 0/13** on the same
data — even conditioned on high ADX or large extension. This EA therefore
only enters WITH the trend; the counter-trend fade idea lives (conservatively,
with more gates) in the H1-M1 Reversion EA (section 2).

Caveat: only the H4 anchor level is reproducible from Yahoo 1h data — the
full 6-TF stack cannot be. The MT5 Strategy Tester on the real EA is the
definitive test of these filters at the stack level.

### Entry logic

Three modes via `InpEntryMode`:

| Mode | Behavior |
|------|----------|
| `ENTRY_BREAKOUT` (0) | Identical to the main H4-M1 EA — full 6-TF alignment only |
| `ENTRY_PULLBACK` (1, default) | H4 Kijun bounce entries only |
| `ENTRY_BOTH` (2) | Full alignment first, pullback if it doesn't fire |

**Pullback setup** — all gates must pass (checked per new M1 bar, per symbol):

1. **Prior breakout:** a full 6-TF alignment signal fired while the symbol was
   flat (memorized with its H4 extension in ATR units). Reset to "none" once a
   position opens, so each pullback needs a fresh breakout.
2. **Trend intact:** the top `InpPullTrendTFs` timeframes (default 2 → H4 + H1)
   are still aligned in the breakout direction.
3. **Retracement:** within the last `InpBounceLookbackH4` closed H4 bars
   (default 3), a bar's range contained the **H4 Kijun** — price actually
   pulled back to it.
4. **Bounce confirmation:** the most recent touch bar closed on the trend side
   of the H4 Kijun (`InpTouchCloseAbove`, default on — the single strongest
   filter in the study: 61.6% vs 26.5%).
5. **Proximity:** price is still on the trend side of the H4 Kijun and within
   `InpMaxEntryDistATR` × ATR(H4) of it (default 1.5 — keeps entries fresh,
   not stale re-touches days later).
6. **Study filters (optional):** breakout extension ≥ `InpMinBreakoutExtATR`
   (default 2.0 ATR; 0 = off) and ADX(H4) ≥ `InpMinADX` (default 30; 0 = off).

Direction always equals the breakout direction (with-trend only). Entries use
the same equity-scaled sizing and ATR(M15) stop as the main EA.

### Exit logic

Identical to the main H4-M1 EA: ATR chandelier trail once in profit
(choppy-only via ADX(M15) by default), M15 Kijun cross as the fallback, and
the ATR(M15) × `InpATRMultiplier` protective stop on every position.

### Pullback inputs

| Parameter | Default | Description |
|-----------|---------|--------------|
| `InpEntryMode` | `ENTRY_PULLBACK` | 0 = breakout only, 1 = pullback only, 2 = both |
| `InpPullTrendTFs` | 2 | Top-N timeframes that must stay aligned (2 = H4+H1, 3 = +M30, …) |
| `InpBounceLookbackH4` | 3 | H4 bars back to search for the Kijun touch |
| `InpTouchCloseAbove` | `true` | Touch bar must close on the trend side of the H4 Kijun |
| `InpMaxEntryDistATR` | 1.5 | Max \|price − H4 Kijun\| for entry (× ATR H4) |
| `InpMinBreakoutExtATR` | 2.0 | Prior breakout must be ≥ this × ATR(H4) extended (0 = off) |
| `InpMinADX` | 30.0 | Min ADX(H4) for a pullback entry (0 = off) |

All other inputs are identical to the main H4-M1 EA (see
[README](../README.md#configuration-inputs)).

### Status & caveats

- **Not yet backtested.** The study numbers above are H4-anchor-only from an
  independent data source; the EA itself has not been run in the Strategy
  Tester. Suggested first pass: compare `ENTRY_PULLBACK` vs `ENTRY_BREAKOUT`
  (mode 0) on the same symbol/period — the breakout mode is the known
  baseline.
- The pullback SL is the ATR(M15) × 3 stop (as shipped) — *not* the tight
  touch-bar-low stop from the study. Expect lower win rate but larger winners
  than the study's headline numbers; test `InpATRMultiplier` if stops sting.
- When `InpMinBreakoutExtATR` blocks an entry, it blocks all pullbacks until a
  *new* full-alignment breakout — a stale, low-extension breakout can idle the
  EA for a long stretch in side-slipping trends.
- `InpTouchCloseAbove = false` is the raw "touch the Kijun" version — the study
  says that halves the win rate (26.5%); leave it on unless you're testing.

## 8. H4-M1 BE30 Alignment EA (break-even stop experiment)

**Files:** `experimental-h4-m1-be30-ea.mq5` (Magic `20260811`), and its H1-anchored
sibling `experimental-h1-m1-be30-ea.mq5` (Magic `20260813`), which applies the
identical BE30 rule to the H1-M1 build and differs in nothing else.

A fork of the main H4-M1 Alignment EA that adds one exit-management
experiment: if price reaches a profitable position within `InpBE30Minutes`
of entry, the stop loss is moved **to break even plus a few points** (to
cover the spread) instead of leaving the full ATR(M15) protective stop
exposed. The idea is to cut losers to breakeven early and ride winners —
a cheaper safety net than the chandelier trail, which only arms once
profit reaches 1.0 × ATR(M15).

### Entry logic

Identical to the main H4-M1 EA: H4→M1 price+chikou alignment, spread gate,
same equity-scaled lot sizing, and the ATR(M15) × 3 protective stop on
every position.

### Break-even (BE30) logic

Checked once per new M1 bar while a position is open:

1. **Window:** the trade must turn profitable within `InpBE30Minutes`
   (default 30) of entry. After the window closes without profit, the
   stop stays where it is for that trade — no second chance.
2. **Profitability:** for a long, `bid ≥ average open price + 0.5 ×
   ATR(M15)` (`InpBE30ActivateATR`); mirrored for shorts with `ask`. The
   average open price is volume-weighted across the batch, so a
   multi-fill entry uses its true breakeven point.
3. **Move:** the stop is set to `average open ± InpBE30CoverPoints` points
   (default 15) — break even plus a small buffer to cover the spread.
   The move is tighten-only (never lowers the existing stop) and respects
   the broker's minimum stop distance.

The move is one-shot per trade (`beMoved`); afterwards the chandelier
trail (if enabled) may tighten the stop further as the peak grows. On an
EA restart mid-trade, the window is rebuilt from the position's open time.

### BE30 inputs

| Parameter | Default | Description |
|-----------|---------|--------------|
| `InpBE30Enabled` | `true` | Move SL to break even when profitable in time |
| `InpBE30Minutes` | 30 | Profit window after entry (minutes) |
| `InpBE30ActivateATR` | 0.5 | Min profit to arm BE (× ATR M15) |
| `InpBE30CoverPoints` | 15 | Points beyond break even (covers spread) |

All other inputs are identical to the main H4-M1 EA (see
[README](../README.md#configuration-inputs)).

### Status & caveats

- **Not yet backtested.** Suggested first pass: run the same symbol/period
  with `InpBE30Enabled = true` vs `false` on otherwise identical settings —
  the `false` run is the known H4-M1 baseline.
- With the default `InpTrailMode = TRAIL_CHOPPY`, the chandelier trail can
  tighten stops above the BE30 level once profit grows; BE30 mainly
  protects the stretch between entry and trail activation.
- `InpBE30ActivateATR = 0` arms BE at the first tick price moves past
  entry — expect the stop to trigger on small noise; a small activation
  buffer is what makes the "few points of cover" meaningful.
- Like the trail, BE30 needs the ATR(M15) handle, so it is inactive when
  `InpUseStopLoss = false`.

## 9. H4-M1 BE15 Alignment EA (profit-streak break-even experiment)

**File:** `experimental-h4-m1-be15-ea.mq5`

A fork of the main H4-M1 Alignment EA testing the reverse timing of the
BE30 experiment (section 8): instead of a fixed window from entry, the
stop loss moves to **break even plus a few points** once the trade has
been **in profit continuously for `InpBE15Minutes`** (default 15). A dip
back to break even resets the streak, so only sustained profit time
counts — no credit for a trade that flickered profitable and faded.

### Entry logic

Identical to the main H4-M1 EA: H4→M1 price+chikou alignment, spread gate,
same equity-scaled lot sizing, and the ATR(M15) × 3 protective stop on
every position — plus the optional **kihon suchi time-theory filter**
below.

### Time theory (kihon suchi) filter

At the breakout moment the EA counts, per timeframe, the consecutive
closed bars since the last **Kijun touch** (a candle whose high–low
straddles the Kijun, or slips to the wrong side of it, ends the streak) —
the same count convention as the H1-M1 reversion EA (section 2). The count
is the age of the move on that timeframe.

The check runs as a **nested cascade** — each timeframe must be clear
(count not **exactly** on a kihon suchi number up to 100 —
`9,17,26,33,42,51,65,76,83,97`, no tolerance) before the next is consulted:

1. **H4** — if the count equals a cycle, the breakout is **skipped**
   (`skip entry: H4 time cycle mature`).
2. **H1** — only checked if H4 is clear; same exact-match rule.
3. **M30** — only checked if H1 is clear.
4. **M15** — only checked if M30 is clear.

All four clear ⇒ the move has room to run to the next cycle number
(**continuation**) and the entry proceeds. A mature count anywhere in the
chain blocks the entry. Counts past cycle 100 are always allowed (long
trends don't get starved). This is a filter only — entries are gated,
nothing else changes.

> **Status: experimental — off by default.** `InpUseTimeFilter` ships as
> `false` (no performance edge was seen in A/B runs); flip it on to test.

| Parameter | Default | Description |
|-----------|---------|--------------|
| `InpUseTimeFilter` | `false` | Master switch for the time-theory filter (off by default) |
| `InpTimeCycles` | `9,17,26,33,42,51,65,76,83,97,101,129,172,200,226,257,676` | Kihon suchi cycle list (comma-separated; only cycles ≤ 100 apply) |
| `InpTimeFilterH4` | `true` | Check H4 first (exact match) |
| `InpTimeFilterH1` | `true` | Check H1 next, only if H4 is clear |
| `InpTimeFilterM30` | `true` | Check M30 next, only if H1 is clear |
| `InpTimeFilterM15` | `true` | Check M15 last, only if M30 is clear |

### Break-even (BE15) logic

Checked once per new M1 bar while a position is open:

1. **In profit?** for a long, `bid ≥ average open price + 0.5 × ATR(M15)`
   (`InpBE15ActivateATR`); mirrored for shorts with `ask`. The average
   open price is volume-weighted across the batch.
2. **Streak:** each bar in profit continues the timer; any bar back at or
   below break even resets it to zero. When the streak reaches
   `InpBE15Minutes` the stop moves — even if the trade is no longer at the
   activation buffer at that exact moment, as long as it never dipped
   below break even.
3. **Move:** the stop is set to `average open ± InpBE15CoverPoints` points
   (default 15) — break even plus a small buffer to cover the spread.
   The move is tighten-only and respects the broker's minimum stop
   distance.

The move is one-shot per trade (`beMoved`); afterwards the chandelier
trail (if enabled) may tighten the stop further. On an EA restart
mid-trade the streak starts fresh — how long the trade was already in
profit cannot be recovered.

### BE15 inputs

| Parameter | Default | Description |
|-----------|---------|--------------|
| `InpBE15Enabled` | `true` | Move SL to break even after time in profit |
| `InpBE15Minutes` | 15 | Consecutive minutes in profit required |
| `InpBE15ActivateATR` | 0.5 | Min profit to count as "in profit" (× ATR M15) |
| `InpBE15CoverPoints` | 15 | Points beyond break even (covers spread) |

All other inputs are identical to the main H4-M1 EA (see
[README](../README.md#configuration-inputs)).

### Status & caveats

- **Not yet backtested.** Suggested first pass: run the same symbol/period
  with `InpBE15Enabled = true` vs `false` on otherwise identical settings,
  ideally side-by-side with the BE30 build — the two break-even timings
  (window-from-entry vs continuous-profit-streak) are the variable under
  test.
- The streak resets on any dip below break even, so a trade that keeps
  teasing its entry point may never arm the break-even stop even though
  BE30 (section 8) would have moved it on the first 30-minute profitable
  window.
- With the default `InpTrailMode = TRAIL_CHOPPY`, the chandelier trail can
  tighten stops above the BE15 level once profit grows; BE15 mainly
  protects the stretch between entry and trail activation.
- Like the trail, BE15 needs the ATR(M15) handle, so it is inactive when
  `InpUseStopLoss = false`.

---

## 10. H4-H1 Ignition EA (equivalence-aware compression/breakout)

**File:** `experimental-h4-h1-ignition-ea.mq5`
**Magic number:** `20260821`

A redesign of the multi-timeframe alignment idea based on the Ichimoku
timeframe-equivalence math:

| Law | Identity |
|-----|----------|
| 26/9 = 2.89 | Tenkan of TF X ≈ Kijun of the 2.9x-lower TF (closest standard pair: H1 Kijun ↔ H4 Tenkan) |
| 52/26 = 2 | **Kijun of TF X = cloud Span B of the 2x-lower TF exactly** (H1 Kijun IS the M30 cloud → M30 is redundant and omitted) |

Two structural flaws in the old boolean "all TFs must align" gate motivated
this build: (1) requiring price+chikou alignment on every TF from H4 to M1
guarantees late entries (chikou at 26 bars back is the laggiest element), and
(2) redundant TF checks (H1 Kijun = M30 cloud) measure the same horizon twice
while never measuring the *relationship* between TFs — the compression that
precedes breakouts.

Instead of one alignment gate, the EA uses a state-machine reading:
**compression → ignition → trend → mature** — entering on *ignition* (early,
small stop at the compressed zone), not on full multi-TF confirmation (late).

### Entry engine

Checked once per new closed **M15** bar (all checks on last closed bars of
each TF). Each timeframe has one role and is deliberately asymmetric:

| TF | Role | Check |
|----|------|-------|
| H4 | Trend gate — a REAL breakout | **Full H4 price+chikou breakout** (`InpRequireH4Breakout`, default on): price above/below tenkan, kijun and cloud AND chikou clear above/below price and levels at its plotted position 26 bars back. Disable it (`false`) to fall back to the sticky `InpBiasMode` (0 = kijun+cloud, 1 = kijun+tenkan structure, 2 = kijun only) |
| H1 | Pullback zone + freshness | Price on the trend side of the H1 Kijun and within `InpZoneToleranceATR` × ATR(H1) of the cloud **or** (mode 1, default) the tenkan — catches the shallow pullbacks that never reach the cloud; price far from both = extended = rejected |
| M15 | Ignition timing | Micro-breakout: close through M15 tenkan **and** M15 cloud with momentum (close above prior closed bar); optional M15 chikou confirm (`InpRequireChikou`, default off) |

Plus two cross-TF gates:

- **Compression** (`InpRequireCompression`, default off; threshold 0.35): the
  sister-level coincidence `|H4 Kijun − H1 Span B| < InpCompressionATR ×
  ATR(H1)` — all midpoints converge, i.e. pre-breakout energy. (The observed
  "H4 Kijun = H1 cloud" chart sightings are this coincidence, not an
  identity.) Off by default because it rarely coexists with a fresh H4
  chikou breakout — turn it on to require the rarest, highest-energy setups.
- **Freshness** (`InpFreshnessBars`, default 17): bars since the last H1
  Kijun touch must be ≤ 17 — the move must be young. This is the direct
  answer to "M1 is fully developed and too late": maturity is measured by
  move age, not by line alignment.

### Exit & risk (swing-scale machinery, H4-H1 experimental risk)

- ATR(H1) × 3 protective stop on every position.
- **Risk sizing identical to the H4-M1 VPS build** — the equity-tiered
  ladder (`GetEquityRisk`) with fixed lots up to $8k and
  `RiskBasedLots` at `InpHighEquityRiskPct` (1.0%) of equity above;
  `CapToRisk` by `InpMaxRiskPct`, `CapToMargin` by free margin.
- **ATR(H1) chandelier trail** once profitable (3.0 × ATR(H1) distance,
  armed at 2.0 × ATR(H1) profit; choppy-only via ADX(H1) by default). The
  peak reference is the forming M15 bar.
- **Spike profit lock** (default on): when an M15 bar (forming or last
  closed) moves ≥ 3.0 × ATR(M15) in the trade direction while the trade is
  already locked in ≥ 1.0 × ATR(H1) of profit, the stop slams to just
  0.5 × ATR(H1) behind the spike extreme — sudden peaks are banked before
  the typical post-spike reversal.
- **Cadence:** exit management (trail + spike lock + BE) re-evaluates on
  every new **M1** bar so a spike's peak is locked within a minute;
  entries and the H1-kijun fallback exit run on new **M15** bars.
- **H1 close crossing the H1 Kijun** as the final fallback exit (the M15
  kijun exit of the M1 scalper builds stops out normal swing pullbacks —
  that was the "stopped out too early" cause).
- **BE30 off by default** — its 30-minute profit window was tuned for
  M1-cadence entries; on M15 swings it arms on the first noise tick and
  hands the trade back at breakeven. Flip on only for A/B.
- No Alert popups.

### Ignition inputs

| Parameter | Default | Description |
|-----------|---------|--------------|
| `InpFreshnessBars` | 17 | Max bars since last H1 Kijun touch for entry (young-move gate) |
| `InpZoneToleranceATR` | 1.0 | H1 pullback zone tolerance (× ATR H1) |
| `InpBiasMode` | 1 | H4 bias when `InpRequireH4Breakout=false`: 0 = kijun+cloud, 1 = kijun+tenkan structure, 2 = kijun only |
| `InpRequireH4Breakout` | `true` | Require the full H4 price+chikou breakout (classic alignment condition on the trend TF) |
| `InpZoneMode` | 1 | H1 zone: 0 = cloud pullback only, 1 = cloud OR tenkan pullback |
| `InpRequireCompression` | `false` | Require \|H4 Kijun − H1 Span B\| < threshold (compression) |
| `InpCompressionATR` | 0.35 | Compression threshold (× ATR H1) |
| `InpRequireChikou` | `false` | Require M15 chikou confirmation on the ignition bar |

### Spike profit protection inputs

| Parameter | Default | Description |
|-----------|---------|--------------|
| `InpSpikeLockEnabled` | `true` | Slam SL to just behind sudden spike moves (checked every M1 bar) |
| `InpSpikeATR` | 3.0 | Spike = an M15 bar moved ≥ this × ATR(M15) in the trade direction |
| `InpSpikeProfitATR` | 1.0 | Min locked profit before the spike lock arms (× ATR H1) |
| `InpSpikeBufferATR` | 0.5 | Spike-lock distance behind the spike extreme (× ATR H1) |

All other inputs (Ichimoku periods, risk protection, equity sizing, trail,
BE30) are identical to the H4-M1 VPS build, except ATR is computed on **H1**
(swing scale) and BE30 ships **off**.

### Status & caveats

- **Not yet compiled** (no MetaEditor available during development) — braces/
  parens checked manually only. F7-compile in MetaEditor and fix any warnings
  before the first backtest.
- **Not yet backtested.** Suggested first pass: same symbol/period vs the
  `experimental-h4-h1-align-ea.mq5` baseline — the difference isolates the
  ignition/compression/freshness gate from the full-alignment gate.
- **H4 chikou blocks the first ~26 H4 bars (4.3 days) of a fresh move** — the
  chikou span only confirms after it clears the candle 26 bars back. If that
  starves fresh-breakout entries, A/B with `InpRequireH4Breakout = false` +
  `InpBiasMode = 2` (kijun-only) — the freshness gate still filters lateness.
- Compression (`false` by default) rarely coexists with a fresh H4 chikou
  breakout — it's the "rarest setups only" knob; loosen `InpCompressionATR`
  before switching it on.
- The exit stack is swing-scaled: ATR(H1) stop/trail, H1 kijun fallback,
  BE30 off. If a backtest shows trends being given back, the first knobs are
  `InpTrailATR` (raise to ride) and `InpTrailActivateATR` (raise to hold);
  if small accounts feel the fixed-lot ladder, adjust `InpATRMultiplier`.
- The spike lock banks peaks fast but can also sell the top of a legit
  impulse that keeps running — `InpSpikeBufferATR` and `InpSpikeATR` trade
  give-back vs. early bank. A/B with `InpSpikeLockEnabled = false` to see
  its contribution in isolation.
- Exit management runs every M1 bar, so CPU use is higher than the pure
  M15-cadence build — still trivial for a handful of symbols.

## 11. H4-M1 alignment-filter experiments (timeframe pruning)

**Files:**
- `experimental-h4-m1-no-m30-ea.mq5` — alignment filter: H4/H1/M15/M5/M1 (Magic `20260822`)
- `experimental-h4-m1-no-m30-m1-ea.mq5` — alignment filter: H4/H1/M15/M5 (Magic `20260823`)
- `experimental-h4-m1-no-m30-m5-m1-ea.mq5` — alignment filter: H4/H1/M15 (Magic `20260824`)
- `experimental-h4-m15-vps-ea.mq5` — alignment filter: H4/M15 ONLY (Magic `20260825`)
- `experimental-h4-m1-no-m1-ea.mq5` — alignment filter: H4/H1/M30/M15/M5 (Magic `20260828`)
- `experimental-h1-m1-no-m1-ea.mq5` — H1-VPS fork, filter: H1/M30/M15/M5 (Magic `20260829`)

Five forks of the H4-M1 VPS build plus one of the H1-M1 VPS build testing
how much of the multi-timeframe alignment gate can be pruned before trade
quality changes. Everything else (entries, exit-timeframe kijun cross,
chandelier trail, BE30, risk sizing) is identical to the respective VPS
build; only `tfs[]`, `TF_COUNT`, `IDX_M15`/`IDX_M5` (3 in the no-M1 builds,
2 in the first three, 1 in the H4/M15-only build) and the magic number
differ.

### Rationale (Ichimoku timeframe equivalence)

Every Ichimoku level is the midpoint of the high/low over N bars, so the
26-bar lookback of a higher TF equals the 52-bar cloud Span B of the
2x-lower TF:

| Identity | Horizon |
|----------|---------|
| H1 Kijun = M30 Span B (exact) | ~26h |
| M30 Kijun = M15 Span B (exact) | ~13h |

And chikou on any TF proves only *26 bars of persistence at that scale*:
26 minutes on M1, 2.2h on M5 — it cannot corroborate an H4 breakout whose
own memory is 4.3 days. So M30 re-measures the same horizon as H1 (pure
redundancy), while M5/M1 add entry-timing noise rather than trend
validation. M15 is kept in every build because it is the exit/ATR/ADX
timeframe.

### What each build isolates

1. **no-M30** — removes the one exactly-redundant check (its cloud = H1
   kijun). Expected: near-identical trade frequency/quality vs VPS; cheapest
   way to test the equivalence claim.
2. **no-M30 + no-M1** — also drops the 26-minute persistence gate. Expected:
   earlier entries (timing anchors to M5 instead of M1) and fewer
   noise-blocked signals.
3. **no-M30 + no-M5 + no-M1** — the "validation-only" stack: H4 trend gate,
   H1 day-level confirmation, M15 swing confirmation. Expected: fewest but
   strongest entries — the moments where even the 6.5h envelope is broken.
4. **H4/M15 only** (`experimental-h4-m15-vps-ea.mq5`) — the pure two-TF
   envelope: H4 trend gate + M15 swing/exit TF, with the H1 day-level
   confirmation dropped too. Per the equivalence table, H1 Kijun ≈ M30 Span
   B ≈ 26h — the removed day-scale memory that used to keep entries out of
   H1-level congestion. Expected: the fewest entries of the series and the
   simplest "breakout across two scales" test; worth comparing directly
   against build 3 to isolate what the H1 gate adds on gold.
5. **no-M1** (`experimental-h4-m1-no-m1-ea.mq5`) — keeps the full stack
   minus the innermost 26-minute persistence gate. Expected: earlier
   entries (timing anchors to M5) and fewer noise-blocked signals, without
   losing the M30/H1 redundancy removal that build 1 tests. The same cut on
   the H1-VPS build is `experimental-h1-m1-no-m1-ea.mq5` (filter H1/M30/
   M15/M5) — a mirror test of the same claim at one scale lower.

### Status & caveats

- **Not yet compiled / not yet backtested.** Suggested first pass: same
  symbol/period vs the VPS build (or `experimental-h4-m1-no-m30-ea.mq5` as
  the intermediate baseline) — the delta isolates what each removed TF
  contributed to frequency and win rate.
- The M1 bar gating in `OnTick` is untouched in all six builds — the
  once-per-minute cadence is the timing mechanism, not the filter.
- Total alignment is a multi-scale envelope breakout: the condition exists
  only during momentum bursts and can decay quickly on the lower TFs; trade
  duration is therefore decided by the exits (M15 kijun cross, chandelier),
  not by alignment. If entries look too late even at H4/H1/M15, that is the
  H4 chikou 26-bar lag, not the filter pruning — see the ignition EA
  (section 10) for the early-entry redesign.

---

## 12. Per-Timeframe Breakout EA (tenkan-close exit)

**File:** `experimental-h4-h1-per-timeframe-ea.mq5` (Magic `20260826` H4 / `20260827` H1)

The most stripped-down build in the repo: a **single-timeframe** breakout
experiment. No cross-TF confirmation, no M15 exits, no chandelier trail, no
BE30 — each enabled timeframe opens on its own breakout and closes only by
its tenkan or the ATR stop.

### Rules

- **Entry:** the same price+chikou breakout used as the top gate of the
  alignment stack — price above/below tenkan, kijun, and cloud on the last
  closed bar, with the chikou span clear of price and all three levels at
  its plotted position. No other timeframe is consulted.
- **Exit (managed):** aggressive profit locking — the SL moves to break
  even as soon as the trade is profitable by `InpBEActivateATR` x ATR, then
  a tight chandelier trail (`InpTrailATR` x ATR behind the forming bar's
  peak, armed once profit >= `InpTrailActivateATR` x ATR) locks in the
  breakout spike. Both are per-timeframe.
- **Exit (final):** the next close back on the wrong side of that
  timeframe's tenkan (conversion line) closes everything — a long exits on
  a close below tenkan, a short on a close above it. The ATR-based
  protective stop loss is the only other way out.
- **Choppy filter:** entries are skipped when ADX of that timeframe
  (`InpChopADXPeriod`, read on H4 for H4 trades and H1 for H1 trades) is
  below `InpChopADXLevel` (default 22) — the breakout won't follow through
  without a trend. Unready ADX is treated as choppy, so no trade is ever
  taken on a signal that can't be verified.
- **ATR for the stop is read on the traded timeframe** so the protective
  distance matches the holding scale of the trade.

### Timeframe options

`InpUseH4` / `InpUseH1` enable each timeframe independently; at least one
must be on. Each enabled timeframe monitors itself and fires on its own:
separate state per timeframe per symbol, separate magic numbers (so an H4
exit never touches an H1 position on the same symbol), and its own ATR
stop. H4 trades use the same risk ladder as H1 trades ("same risk" — the
equity-scaled `GetEquityRisk` sizing is shared).

### Base and changes

Forked from the simple `experimental-h4-m15-align-ea.mq5` base (per-symbol
bar gating, equity alert, laddered lots — no cooldown/margin caps). The
exit was swapped from the M15-kijun cross to the tenkan cross, gating moved
to closed bars of each enabled timeframe, ATR moved to the traded
timeframe, and state/ATR/magic/gating became per-timeframe arrays.

### Why it exists

The alignment stack can only enter when *every* scale confirms — a rare,
late condition. This build tests the other extreme: the breakout alone on
one scale at a time as a pure trend-capture, with the tenkan acting as a
trailing exit in price space. H4 vs H1 on the same symbol shows how much of
the edge is the horizon itself (4.3-day memory vs ~26-hour) rather than
lower-TF confirmation.

### Status & caveats

- **Not yet compiled / not yet backtested.** Suggest comparing against the
  VPS build and the H4/M15-only build (section 11, build 4) on the same
  symbol/period.
- Defaults are deliberately aggressive: BE at 0.3 x ATR profit and a 1.0 x
  ATR chandelier (the VPS build uses 0.5/BE30 and 2.0 ATR). Expect frequent
  break-even exits when a breakout stalls — that is the cost of locking
  profit fast. Widen `InpTrailATR` toward 2.0 to give trades room.
- Tenkan exits are slow by design: a long only exits after a full close
  below the conversion line, so givebacks of 1–2 candles' worth of profit
  are expected; the trail/BE stack usually exits earlier.
- A deep adverse move to the protective stop is still an ordinary outcome
  when the trade never reaches the BE/trail arm level — no strategy locks
  profit on a loser.
- With both timeframes enabled, the same symbol can hold an H4 trade and an
  H1 trade simultaneously, in either direction — the laddered lot counts
  from each can stack on one symbol.

> **Removed:** the per-symbol US30, Silver, and BTCUSD variants of the
> H4-H1 swing EA (`experimental-h4-h1-align-us30-ea.mq5`,
> `experimental-h4-h1-align-silver-ea.mq5`,
> `experimental-h4-h1-align-btc-ea.mq5`) were deleted from the repo.
> The symbol-agnostic H4-H1 builds cover those markets through the
> `Symbols` input.


---

## 13. H4-M1 News-Filter EA (high-impact event blackout)

**File:** `experimental-h4-m1-news-filter-ea.mq5`
**Magic number:** `20260832` (independent of every other EA)

A fork of the H4-M1 desktop build (`ichimoku-h4-m1-mt5pc-ea.mq5`, magic
`20260830`) that refuses to hold or open a position around high-impact
news. Every rule of the parent build is unchanged — H4→M1 alignment entry,
ATR stop, chandelier trail, ADX choppy gate, BE30, M15-kijun exit, weekly
equity alert. The only addition is the news blackout.

### Rules

- **Source:** the terminal's built-in MQL5 Economic Calendar
  (`CalendarValueHistory` / `CalendarEventById`). Same feed as the
  Calendar tab in MT5, supplied by MetaQuotes rather than the broker, so
  it works on any MT5 account including XM. No WebRequest permission, no
  DLL, no scraping of Forex Factory.
- **Impact:** `CALENDAR_IMPORTANCE_HIGH` only by default — the calendar's
  equivalent of a Forex Factory red folder. `InpNewsIncludeMedium` adds
  medium impact (orange) as well.
- **Which events count:** those whose currency matches the symbol's base
  or profit currency, plus anything listed in `InpNewsCurrencies`. On
  `GOLDm#` the profit currency is USD, so US releases (NFP, CPI, FOMC)
  qualify; the XAU base matches nothing, which is harmless. Add
  `"EUR,GBP"` to sit out ECB/BoE releases on gold as well.
- **Blackout window:** from `InpNewsBlockBeforeMin` minutes before the
  event (default 60) to `InpNewsBlockAfterMin` minutes after it (default
  5). Open positions on that symbol are closed the moment the window
  opens, and no entry is taken until it closes. Overlapping events extend
  the window to the latest end time.
- **Ordering:** the news check runs before the M15 exit, trail, BE and
  entry checks, so a news exit always wins. A close that fails (requote,
  halt) is retried on the next M1 bar, and the trail/BE keep managing the
  position in the meantime.
- **Alerts:** one print + popup + push per blackout window (event name,
  event time, and when trading resumes), plus a separate alert for the
  positions actually closed.

### Inputs

| Input | Default | Meaning |
|---|---|---|
| `InpNewsFilterEnabled` | `true` | Master switch for the whole filter |
| `InpNewsBlockBeforeMin` | `60` | Flatten and block entries this long before an event |
| `InpNewsBlockAfterMin` | `5` | Resume trading this long after an event |
| `InpNewsIncludeMedium` | `false` | Also block on medium (orange) impact |
| `InpNewsCurrencies` | `""` | Extra currencies to watch, comma-separated |

### Implementation notes

- Calendar times are in **trade-server time**, which is what
  `TimeTradeServer()` returns, so no broker GMT-offset conversion is
  needed. Alert timestamps are labelled `(server)` for that reason.
- The event cache is rebuilt every 15 minutes over a −6h/+36h window and
  filtered per symbol on each M1 bar, so the calendar is not re-queried on
  every bar.
- **Fails open.** If the calendar can't be read (terminal offline,
  calendar disabled), the EA warns once — print, popup and push — and then
  trades normally rather than freezing the account indefinitely.
- Because everything is gated on closed M1 bars, the blackout starts
  within about a minute of the exact `InpNewsBlockBeforeMin` mark. Set 60
  minutes and expect the flatten between T−60 and T−59.

### Status & caveats

- **Not yet compiled / not yet backtested.**
- **The Strategy Tester has no calendar access**, so a backtest of this
  file trades exactly like the parent build — the blackout never triggers
  and the results say nothing about the filter. Forward-testing on a demo
  account is the only way to see it work; watch the Experts log for the
  blackout lines around a scheduled release.
- **Check the calendar before running this on a VPS.** MetaTrader VPS
  runs a stripped terminal, and calendar availability there should be
  verified on a demo account first — a fail-open filter on a VPS that
  can't read the calendar is a filter that never fires. The one-shot
  "calendar unavailable" push exists to make that obvious.
- Flattening an hour ahead of every red-folder release cuts trades that
  would have run through the news profitably; on a USD-heavy symbol like
  gold it also removes a large share of the week's trading hours. The
  point of the experiment is to measure that trade-off against the parent
  build over the same period.
- The filter never *blocks* an exit: stops, trail, BE and the M15-kijun
  exit all keep working normally outside the window.

---

## 14. Structure-Map EA (price-action bounce reader)

**File:** `experimental-structure-map-ea.mq5`
**Magic number:** `20260834`

Every other build in this repo asks one boolean question — *are the
timeframes aligned?* — and trades the answer. This one asks a different
question: **where is price, relative to everything, and what is the obvious
next move?** It reads the chart instead of gating on it. There is no
breakout-alignment requirement anywhere in the entry path.

The trade it looks for is the continuation bounce: price is in an
established structure, pulls back into an Ichimoku level (kijun, tenkan, or
a cloud edge), rejects it, and resumes. Bouncing off the cloud to resume the
trend, bouncing off the kijun to resume the trend — that is the whole thesis.

### The three readings

**1. The structure map (where price is).** On each of up to **six**
timeframe slots, running highest to lowest (H4 / H1 / M15 / M5 by default,
with two spare slots off), the EA records, on the last closed bar:

| Recorded | Meaning |
|---|---|
| Cloud side | above / inside / below the kumo |
| Cloud thickness | in ATR — a thin cloud is a weak floor |
| Future twist | span A vs span B projected 26 bars ahead, computed from the tenkan/kijun midpoint and the 52-bar midpoint rather than read off a plotted buffer |
| Tenkan/kijun state | which is on top |
| Distance to kijun / tenkan / cloud edge | signed, in ATR — the "how extended is it" measure |
| Kijun slope + flat flag | slope over `InpSlopeBars` in ATR; flat = balance, and a flat kijun is graded as a stronger level |
| Chikou free space | the close plotted 26 bars back, clear above / clear below / tangled in the candle there |
| Swing structure | higher highs + higher lows, lower highs + lower lows, or mixed |
| Legs | the last completed impulse in ATR, the leg in progress, and the retracement fraction between them |

Each timeframe's reading is scored into a single number in −1…+1 from eight
signed components (cloud side ±2, structure ±2, chikou ±1.5, price vs kijun
±1.5, tenkan/kijun ±1, twist ±1, price vs tenkan ±0.5, kijun slope ±0.5 —
raw sum ÷ 10). The weighted sum across timeframes (`InpW1`…`InpW6`,
default 3 / 2 / 1.5 / 0.5 / 0 / 0) is the **context score**, −100…+100. Its
sign is the direction the EA thinks price is headed; `InpMinContext`
(default 25) is how convinced it has to be before it will look for a trade
at all.

Any slot can hold any timeframe, so the stack can be anchored as high as
**MN1** — see [Anchoring the stack](#anchoring-the-stack)
below. A slot set to `PERIOD_CURRENT` is switched off entirely: never
mapped, never scored, supplies no levels, allocates no indicator handles.

With `InpLogMap` on (the default) the whole map is printed on every closed
trigger bar whether or not a trade follows, so the reasoning is on the
record:

```
MAP GOLDm# ctx=48.3 | H4[aboveKumo thick1.8 kj0.62 tn0.31 tk+ ch+ tw+ HH/HL leg+2.1 retr0.44 s0.65]
 | H1[aboveKumo thick1.2 kj0.08flat tn-0.12 tk+ ch0 tw+ HH/HL leg-1.3 retr0.51 s0.45] | ...
```

**2. The reaction (what price is doing right now).** Levels are collected
from the top `InpLevelTFs` timeframes (default 2 → H4 and H1): kumo top,
kumo base, kijun, tenkan. Only levels on the correct side qualify — support
below price for a long, resistance above for a short. Within the last
`InpReactionBars` closed trigger-TF bars, a level counts as **reacted off**
when a bar reached into it (within `InpTouchATR × ATR`) **and closed back
out of it** on the trade side. Price must still be on that side and within
`InpMaxEntryDistATR × ATR` of the level, so stale re-touches from hours ago
don't qualify. The strongest level touched wins, graded by type and
timeframe (kumo edge > flat kijun > kijun > tenkan; H4 > H1).

**3. The candle structure (is the bounce real).** At the reaction bar and
the last closed bar: rejection wick (`InpPinWickFrac` / `InpPinBodyFrac`
with the close in the right half), engulfing in the trade direction, a
momentum close beyond the reaction bar's extreme (+1.5 — the strongest
single reading), and a plain directional close (+0.5). The total must reach
`InpMinCandleScore` (default 1.0), so a bare close in the right direction is
never enough on its own.

### Conviction, and what it buys

```
conviction = 0.7 × |context score|
           + level grade bonus      (0…10)
           + candle score bonus     (0…10)
           + retracement bonus      (+10 sane pullback, −10 too deep)
           − lateness penalty       (15 when the move is already extended)
```

Clamped to 0…100. Below `InpMinScore` (55) nothing happens. Between
`InpMinScore` and `InpStrongScore` (75) the equity ladder is halved. At or
above `InpStrongScore` the full ladder goes on.

The retracement term is where the leg map earns its keep: for a long, the
leg in progress on the leg timeframe (`InpLegTFIdx`, default H1) should be
*down* — a pullback — and between `InpMinRetrace` and `InpMaxRetrace`
(0.25–0.90) of the impulse before it. Deeper than that and it stops reading
as a pullback and starts reading as a reversal, so the bonus turns negative.
If the leg is already running in the trade direction and is more than
`InpLateLegATR` (6 ATR) long, the setup is late and takes the penalty.

### The optimal-trade calculation

A setup that passes the read still has to be worth taking:

- **Stop** — behind the reaction extreme by `InpSLBufferATR × ATR`, pushed
  further out to the last trigger-TF swing when `InpSLBeyondSwing` is on.
  Widened to the broker minimum. If the resulting risk exceeds
  `InpMaxRiskATR × ATR` (4) the setup is **rejected** rather than traded with
  a bad stop.
- **Room** — the next structural obstacle ahead (mapped swing extremes and
  cloud edges on the context timeframes). If it sits closer than
  `InpMinRR × risk` (1.5R) the trade is **skipped** — no buying into a
  ceiling, no selling into a floor. Nothing ahead at all is the best case:
  clear air, all runners.
- **Target** — the obstacle front-run by `InpTPBufferATR × ATR`, applied to
  part of the ladder; `InpRunnerFrac` (default half) is left without a take
  profit for the trail to manage. Obstacles beyond `InpMaxRR` (8R) are
  ignored and those orders run free too.

### Anchoring the stack

The six slots take any timeframe, so the read can start anywhere from the
monthly candle down. Three presets, from the mildest anchor to the heaviest.

#### Default — H4 anchor (H4 / H1 / M15 / M5)

What ships. Slots 5–6 off, trigger and exit both on M15, levels from H4 and
H1. Intraday cadence, several setups a week on gold.

#### Daily anchor (D1 / H4 / H1 / M15)

The recommended starting point for a swing configuration, and the setting
where none of the ceilings below bite. It is the default stack shifted up
one scale — same weight shape, same slot roles. **Shipped as its own build**
(`experimental-structure-map-d1-ea.mq5`, section 15) so it can run alongside
the H4 build; the settings below are what that file already defaults to:

| Input | Value | Why |
|---|---|---|
| `InpTF1`…`InpTF4` | D1 / H4 / H1 / M15 | Slots 5–6 stay off; add M5 in slot 5 at weight 0.5 if you want timing texture |
| `InpW1`…`InpW4` | 3 / 2 / 1.5 / 0.5 | Identical shape to the shipped default, one scale higher |
| `InpTrigIdx` | 3 (M15) | Time the entry on M15 |
| `InpExitIdx` | 2 (H1) | Hold on the H1 scale |
| `InpLegTFIdx` | 1 (H4) | Grade the pullback on H4 legs — one slot below the anchor, as in the default |
| `InpLevelTFs` | 2 | Bounce off D1 and H4 structures |
| `InpObstacleTFs` | 3 | Measure room down to H1 |

Three reasons this is the sweet spot:

- **History is a non-issue.** 56 daily bars is under three months. The
  monthly stack's 4.7-year requirement is what makes it fragile on anything
  but gold and the majors; D1 has no such problem.
- **No redundant slots.** The Ichimoku equivalence that makes M30 pointless
  next to H1 (`Kijun of TF X = Span B of the 2× lower TF`, see section 11)
  needs an exactly-2× pair. D1 / H4 / H1 / M15 contains none, so every slot
  measures a genuinely different horizon.
- **The levels are real.** A D1 kijun and a D1 cloud edge are levels that
  get traded by people, not just by this EA — which is the entire premise of
  a bounce strategy.

Two things to retune for the longer hold: `InpReentryCooldownSec` (900s is
15 minutes — for a D1-anchored trade, something on the order of four hours
stops it re-entering the same level minutes after a stop-out), and
`InpExitIdx`. H1 is the recommendation because the M15 kijun cross stops out
normal swing pullbacks — the same "stopped out too early" failure documented
on the ignition EA (section 10), which moved its fallback exit to H1 for
exactly this reason. H4 in slot 1 gives even more room if H1 still proves
tight.

#### Monthly anchor (MN1 / W1 / D1 / H4 / H1 / M15)

The full stack. Recommended preset:

| Input | Value | Why |
|---|---|---|
| `InpTF1`…`InpTF6` | MN1 / W1 / D1 / H4 / H1 / M15 | The full stack, highest to lowest |
| `InpW1`…`InpW6` | 3 / 2.5 / 2 / 1.5 / 1 / 0.5 | Context weight decays down the stack |
| `InpTrigIdx` | 5 (M15) | Time the entry on M15 — the reaction, the candle structure and the entry cadence all read here |
| `InpExitIdx` | 3 (H4) | Hold on the H4 scale — the trail, break even and the kijun-cross exit read here |
| `InpLegTFIdx` | 2 (D1) | Grade the impulse/pullback on daily legs |
| `InpLevelTFs` | 3 | Bounce off MN1 / W1 / D1 structures |
| `InpObstacleTFs` | 4 | Measure room down to H4 |

Two separations make this coherent, and both were added for it:

- **Trigger slot vs exit slot.** `InpTrigIdx` is the *timing* scale — where
  the reaction is detected, where the candle structure is read, and how
  often entries are evaluated. `InpExitIdx` is the *holding* scale — the ATR
  that sizes the trail and the break-even arming, the swings the trail
  follows, and the kijun whose cross closes the trade. They default to the
  same slot (`InpExitIdx = -1`), which is the single-scale behaviour. On a
  monthly-anchored stack they must differ: an M15 kijun cross would close a
  trade that was taken off a weekly level within the hour. The EA refuses to
  start if the exit slot is *faster* than the trigger slot.
- **`InpObstacleTFs`** now sets how far down the stack the target search
  looks, separately from `InpLevelTFs`. With a monthly anchor, obstacles
  drawn only from MN1/W1 sit so far away that every setup clears the
  reward:risk gate and nothing gets filtered — scanning down to H4 restores
  the gate's meaning.

Level grades scale with `InpLevelTFs` rather than with slot capacity, so a
top-slot kumo edge grades the same whether the stack is anchored on H4 or on
MN1, and the conviction arithmetic is unchanged between configurations.

**History is the real constraint.** Each mapped slot needs
`max(SenkouB, Kijun + InpSlopeBars) + 4` bars — 56 at the defaults. On MN1
that is 56 monthly candles, roughly 4.7 years. Brokers usually have it for
gold and the majors, less often for newer symbols. `OnInit` logs a warning
per symbol/slot that is short rather than failing, because history normally
fills in once the terminal finishes downloading; until it does, that symbol
simply produces no signals. If a monthly-anchored build is silent, check the
log for that warning first.

**Indicator handles** are the other ceiling: two per enabled slot per
symbol. A six-slot stack across 60 symbols wants 720 handles, which will run
into the terminal's limit. Keep the symbol list short when running the full
stack — the monthly read is a swing configuration, not a scanner.

### Exits

- **Structure trail** — once profit reaches `InpTrailActivateATR × ATR`, the
  stop follows the most recent confirmed fractal swing on the trigger TF
  (padded by `InpSLBufferATR × ATR`). Tighten-only, broker-minimum aware.
  It arms late on purpose: the entry already carries a tight structural stop,
  and an unarmed trail would drag it into the noise straight away.
- **Break even** — at `InpBEActivateATR × ATR` of profit the stop moves to
  the volume-weighted open ± `InpBECoverPoints`. One-shot, but only marked
  done once the modify actually lands, so a stop blocked by the broker's
  minimum distance is retried.
- **Kijun cross** — a trigger-TF close back across its own kijun closes
  everything.
- **Map flip** (`InpExitOnFlip`, off by default) — the context score itself
  turning against the trade closes it.

### Key inputs

| Group | Parameter | Default | Purpose |
|-------|-----------|---------|---------|
| Map | `InpTF1`…`InpTF6` | H4 / H1 / M15 / M5 / off / off | The mapped timeframe slots, highest to lowest (`PERIOD_CURRENT` = off) |
| Map | `InpW1`…`InpW6` | 3 / 2 / 1.5 / 0.5 / 0 / 0 | Context-score weights (0 = map the slot, don't score it) |
| Map | `InpTrigIdx` | 2 | Trigger slot — reaction, candle structure, entry cadence |
| Map | `InpExitIdx` | −1 | Exit/holding slot — trail, break even, kijun exit (−1 = same as trigger) |
| Map | `InpLegTFIdx` | 1 | Slot whose legs and retracement are graded |
| Map | `InpLevelTFs` | 2 | Bounce levels come from the top N slots |
| Map | `InpObstacleTFs` | 2 | Target obstacles are scanned across the top N slots |
| Map | `InpSwingWing` / `InpLegBars` | 2 / 120 | Fractal half-width and scan depth |
| Reaction | `InpReactionBars` | 3 | Trigger-TF bars searched for the touch |
| Reaction | `InpTouchATR` | 0.25 | How close counts as touching the level |
| Reaction | `InpMaxEntryDistATR` | 1.25 | Freshness — max distance from the level at entry |
| Candles | `InpMinCandleScore` | 1.0 | Minimum price-action score at the level |
| Legs | `InpMinRetrace` / `InpMaxRetrace` | 0.25 / 0.90 | Accepted pullback depth |
| Legs | `InpLateLegATR` | 6.0 | Extension that marks a setup late (0 = off) |
| Score | `InpMinContext` | 25 | Min \|context score\| to look for a trade |
| Score | `InpMinScore` / `InpStrongScore` | 55 / 75 | Trade threshold / full-ladder threshold |
| Score | `InpHTFVetoScore` | 0.10 | How far the top TF may oppose the trade |
| Trade | `InpMaxRiskATR` | 4.0 | Reject setups whose structural stop is too wide |
| Trade | `InpMinRR` / `InpMaxRR` | 1.5 / 8.0 | Room gate / obstacle horizon |
| Trade | `InpRunnerFrac` | 0.50 | Share of the ladder left without a take profit |
| Exit | `InpTrailActivateATR` | 0.5 | Profit needed before the structure trail arms |
| Exit | `InpExitOnFlip` | `false` | Close when the map flips against the trade |

Risk sizing is the same equity ladder as the VPS builds (`GetEquityRisk`,
`RiskBasedLots` above $8k, `CapToRisk`, `CapToMargin`), sized off the
structural stop rather than a fixed ATR multiple.

### Status & caveats

- **Not yet compiled / not yet backtested.** No MetaEditor was available
  during development — braces and call sites were checked mechanically only.
  F7-compile and fix any warnings before the first Strategy-Tester run.
- The natural A/B partner is `experimental-h4-m1-pullback-ea.mq5` (section
  7): both buy the pullback, but the pullback EA requires a prior
  full-alignment breakout to arm and only ever uses the H4 kijun, while this
  one needs no breakout at all and reads every level on both context
  timeframes. Running them on the same symbol/period isolates what the
  breakout precondition is worth.
- **The score weights are hand-set, not fitted.** They encode a view (cloud
  side and swing structure matter most, tenkan least); nothing has measured
  them yet. Treat `InpW1`…`InpW4` and the component weights in `ScoreMap()`
  as the first thing to test, not as settled numbers.
- **The room filter can idle the EA.** In a range, every direction has an
  obstacle within 1.5R, so nothing qualifies — by design, but if trade count
  is near zero that gate is the first suspect. Loosen `InpMinRR` before
  loosening the read.
- `InpLogMap` writes a line per symbol per trigger bar. That is the point of
  the build — the recorded map is the research output — but turn it off for
  a long multi-symbol Strategy Tester run or the log will dominate the run
  time.
- The context score is a *sum*, not a gate: a strong top-slot read can carry
  a neutral middle of the stack. `InpHTFVetoScore` is the only hard
  directional veto, and it only guards the top slot. If entries look like
  they are fighting the intermediate timeframes, raise their weights before
  touching anything else. This matters more the taller the stack: with six
  slots a dominant MN1 reading can outvote four lower ones.
- **A monthly anchor changes what the EA is, not just its settings.** MN1
  and W1 readings move a handful of times a year, so the context score
  becomes near-constant and the trade rate collapses to whatever the D1/H4
  levels produce. That is the intent — swing trades off big structures — but
  it means a monthly-anchored backtest needs years of data to produce a
  meaningful trade count, and the first thing to verify is that the top
  slots are not simply frozen for the whole run.
- Chikou is read here as clear-of-the-candle only (not clear of the levels
  too, as in the alignment builds). It is one weighted component out of
  eight rather than a veto, which is deliberate — the strict chikou test is
  what makes the alignment builds late.

---

## 15. Structure-Map EA — D1 anchor

**File:** `experimental-structure-map-d1-ea.mq5`
**Magic number:** `20260835`

The [Structure-Map EA](#14-structure-map-ea-price-action-bounce-reader)
(section 14) with its stack shifted up one scale: **D1 / H4 / H1 / M15**
instead of H4 / H1 / M15 / M5. It bounces off *daily* structures — the D1
kijun, the D1 cloud edges, the H4 levels beneath them — while still timing
the entry on M15, so the stop stays small even though the level is a daily
one.

**The engine is byte-identical to section 14.** Only the input defaults, the
magic number and the order comments differ, so the two builds run side by
side on one account without colliding. Everything about how the map is
built, how the reaction is detected, how conviction is scored and how the
trade is constructed is documented in section 14 and is not repeated here.

### What differs from the H4 build

| Input | H4 build | D1 build | Why |
|---|---|---|---|
| `InpTF1`…`InpTF4` | H4 / H1 / M15 / M5 | **D1 / H4 / H1 / M15** | The whole stack, one scale up |
| `InpTrigIdx` | 2 (M15) | **3 (M15)** | Same timing scale, different slot number |
| `InpExitIdx` | −1 (= trigger, M15) | **2 (H1)** | Hold on H1 — the M15 kijun cross stops swing pullbacks out too early |
| `InpLegTFIdx` | 1 (H1) | **1 (H4)** | Still one slot below the anchor |
| `InpLevelTFs` | 2 (H4, H1) | **2 (D1, H4)** | Bounce off daily and H4 structures |
| `InpObstacleTFs` | 2 | **3 (down to H1)** | Daily obstacles alone are too far away for the reward:risk gate to filter anything |
| `InpReactionBars` | 3 | **8** | A daily level gets worked for hours, not 45 minutes — the touch window has to be wide enough to still be looking when momentum confirms |
| `InpMaxEntryDistATR` | 1.25 | **1.5** | Slightly looser freshness, since the wider touch window lets price drift further from the level before the entry fires |
| `InpReentryCooldownSec` | 900 (15 min) | **14400 (4 h)** | Stops it re-entering the same daily level minutes after a stop-out |

Weights are unchanged at 3 / 2 / 1.5 / 0.5 — the shape that decays down the
stack is the same, it is just applied one scale higher. Slots 5 and 6 stay
off; put M5 in slot 5 at weight 0.5 if you want the timing texture back.

### Why the daily anchor is the sensible one

- **History is a non-issue.** A mapped slot needs 56 bars; on D1 that is
  under three months. The MN1 configuration wants 4.7 years, which is what
  makes it fragile on anything but gold and the majors.
- **No redundant slots.** The equivalence that makes M30 pointless next to
  H1 (`Kijun of TF X = Span B of the 2× lower TF`, section 11) needs an
  exactly-2× pair. D1 / H4 / H1 / M15 contains none, so every slot measures
  a genuinely different horizon.
- **The levels are traded by people.** A D1 kijun and a D1 cloud edge are
  levels other participants act on. For a strategy whose entire premise is
  that price reacts at a level, that matters more than the indicator
  arithmetic.

### Status & caveats

- **Not compiled, not backtested** — same as section 14. No MetaEditor was
  available; the fork was verified to differ from the H4 build only in
  inputs, magic number and order comments, and its shipped defaults were
  checked against the `OnInit` validation rules (trigger/exit/leg slots all
  enabled, exit timeframe not faster than the trigger).
- **The obvious A/B is against the H4 build** on the same symbol and period.
  Both engines are identical, so the entire difference in results is the
  anchor scale — which is the cleanest experiment in this repo, since
  nothing else varies.
- **`InpReactionBars = 8` is a judgement call, not a measurement.** Eight
  M15 bars is two hours of touch window. Daily levels can be worked for a
  full session; if the trade count comes back low, this is the first input
  to widen, before touching the score weights or `InpMinRR`.
- **Expect far fewer trades than the H4 build.** Daily structures are
  touched a handful of times a month, not several times a week. Do not read
  a low trade count as a broken configuration until the map log has been
  checked — with `InpLogMap` on, a run that never produced a setup still
  shows exactly which gate was never passed.
- The score weights remain hand-set rather than fitted, exactly as in
  section 14, and shifting the stack up a scale does not make them any more
  measured.

---

## 16. Karen Peloille Multi-Timeframe EAs (her strategies, made mechanical)

**Files:** `experimental-karen-multitf-ea.mq5`, `experimental-karen-vst-ea.mq5`,
`experimental-karen-kijun-retest-ea.mq5`, `experimental-karen-countertrend-ea.mq5`,
`experimental-karen-candle3-ea.mq5`
**Magic numbers:** `20260840` … `20260844` (one per build — all five can run
side by side on one account, even on the same symbol)

A family of experimental EAs implementing the trading system described by
Karen Peloille in *Trading with Ichimoku: A Practical Guide* (ch. 3-4) and her
article *Trader avec Ichimoku: 3 techniques* (karenpeloille.com). Her system is
discretionary; these builds are a faithful, mechanical approximation for
backtesting on `GOLDm#`.

### Her strategies and which EA implements what

| Strategy (book source) | Rule summary | EA |
|---|---|---|
| **Kijun-break trend continuation** (ch. 4, "Trading with Ichimoku as the only indicator") | 3 time frames per trade: ANALYSIS (prices vs cloud = market state), STRATEGY (Kijun break = the signal, LS validates), MANAGEMENT (entry/exit timing). Pullback to the Tenkan, bounce entry. Exit on Tenkan cross; optional target at the nearest qualifying level with her 1:3 RR gate | `experimental-karen-multitf-ea.mq5` (D1→H4→H1, her "medium term" table) |
| **VST — very short term** (ch. 4, table of horizons) | Same engine on her "short term" table: 60 / 15 / 5 minutes, gated on M5 closes ("always wait for the current candlestick to close") | `experimental-karen-vst-ea.mq5` (H1→M15→M5) |
| **Kijun retest** (ch. 4, EURAUD "Dynamic Market Reading") | Deeper pullback: "A sell trade is initiated on the first red candlestick whose shadow tested the Kijun and validated" — wick test of the Kijun (not the Tenkan), bounce bar closes back above it | `experimental-karen-kijun-retest-ea.mq5` (D1→H4→H1) |
| **Counter-trend at the SSB** (ch. 4 AUDNZD/NZDUSD; article Technique A) | Strong trend on D1, trend confirmed on H4 (beyond its cloud), the correction is faded at the H4 cloud edge — "entrer une position vendeuse sur le niveau de cette SSB". Stop beyond the SSB ("place au-dessus de la SSB"), target the nearest qualifying level, her "fall as far as the 240-minute Kijun" | `experimental-karen-countertrend-ea.mq5` (D1→H4→H1) |
| **3-candle impulse** (ch. 4, "Dynamic Market Reading") | Trends move in impulses of three candles. H4 Kijun break starts the run; on H1 count directional progress candles (Dojis/tests ignored, a close through the Kijun ends the run). Enter at the 2nd candle ("the trader will prefer to take the second candlestick, the first giving the signal and the third being able to reject it"), exit at the 3rd ("the position is unwound as soon as the shadow is formed on the third red candlestick") | `experimental-karen-candle3-ea.mq5` (D1→H4→H1) |

What she says about her own method, worth remembering while testing these:

- "Kijun breaks are what provide trading signals" — not Tenkan/Kijun crossovers,
  which she dismisses as "much too late" (ch. 1).
- The Lagging Span validates every break: "a sell signal validated by the
  Lagging Span in both time frames". All builds gate on the chikou side of the
  strategy-TF Kijun by default.
- "Time frames of 240-minute and 15-minute are of prime importance in
  Ichimoku" — the H4 and M15 slots of these builds carry the signal.
- Stops are technical, tight at entry (the broken Kijun), wider mid-trade
  (SSB), Tenkan at the end: "the position will be closed once the Tenkan is
  broken". The builds approximate this with the entry-TF Tenkan cross exit
  (default), ATR hard stop, chandelier trail and BE30.
- "I personally take only trades with a risk reward ratio of 1:3" — the
  cloud-edge/Kijun target and `InpMinRR` gate implement this.
- "Never pre-empt entry strategies... wait for signals to be confirmed even if
  this means giving up a few extra points" — all entries act on closed bars of
  the management TF.

### Shared engine

All five builds reuse the risk and management machinery of the H4-M1 VPS build
verbatim: equity-tiered ladder sizing, `CapToRisk`, `CapToMargin`, spread
filter, re-entry cooldown, verified closes, ATR-based hard stop on every order,
chandelier trail (ADX choppy filter), BE30 break-even, once-per-minute gating
and push notifications. Only the entry logic, time frames, magic numbers and
order comments differ between them.

### Chikou reading

Identical to the alignment builds: the chikou value is the close of the
reference bar read directly from rates, compared against the Kijun at its
plotted position (`chShift = 1 + Kijun`).

### Karen input table (multi-TF build; the forks share the same shapes)

| Parameter | Default | Description |
|-----------|---------|--------------|
| `InpAnalysisTF` | D1 (VST: H1) | Analysis screen — prices vs cloud, LS optional |
| `InpSignalTF` | H4 (VST: M15) | Strategy screen — the Kijun break + LS validation |
| `InpEntryTF` | H1 (VST: M5) | Management screen — pullback entry, Tenkan exit, stop anchor |
| `InpSignalCloud` | `true` | Strategy-TF close must be on the trade side of its cloud |
| `InpSignalChikou` | `true` | Strategy-TF LS on the trade side of its Kijun |
| `InpAnalysisChikou` | `true` | Analysis-TF LS on the trade side of its Kijun |
| `InpPullbackBars` | 6 | Management-TF bars back to find the Tenkan/Kijun wick test |
| `InpBounceCandle` | `true` | Bounce bar must close in the trade direction |
| `InpChikouEntry` | `true` | Management-TF LS must confirm too |
| `InpMinRR` | 3.0 (counter-trend: 1.5) | Reward:risk gate to the nearest qualifying level (her 1:3) |
| `InpUseTakeProfit` | `true` | TP at the nearest qualifying level beyond entry: analysis-TF Tenkan/Kijun/cloud edge plus the strategy-TF Kijun, quarter-ATR front-run |
| `InpExitMode` | 0 | 0 = entry-TF Tenkan cross, 1 = entry-TF Kijun cross, 2 = strategy-TF Kijun cross |
| `InpLevelBufferATR` | 0.5 | Counter-trend only: stop distance beyond the touched cloud edge |

Counter-trend specifics: the stop is the larger of ATR×`InpATRMultiplier` and
the distance to the H4 cloud edge plus `InpLevelBufferATR × ATR`; the touch is
read against the *current* cloud edge (the edge moves as the cloud recalculates
— a documented approximation); the target is the nearest qualifying level beyond the entry (analysis-TF Tenkan/Kijun/cloud edge, strategy-TF Kijun).

3-candle specifics: `InpCountEntry` (2) and `InpCountExit` (3) drive entry/exit;
the count scans back up to `Kijun + 6` bars; a stale count (the second impulse
candle not being the last closed bar) never enters; the exit also fires when a
bar closes through the Kijun against the trade or when the strategy-TF close
crosses its Kijun back.

### Status & caveats

- **Not compiled, not backtested** — no MetaEditor was available. Files were
  reviewed for identifier/input consistency across all five builds, but treat
  the first tester run as a compile check.
- These are discretionary rules made mechanical: her actual counting of
  candles, level retests and target choices involve judgment the EAs
  approximate (see the approximations noted above).
- The book's original parameter settings are respected: 9-26-52 on every time
  frame ("Changing the original settings damages Ichimoku's ability to provide
  a precise glimpse of price action").
- She trades currencies with these rules; gold is faster and more volatile.
  Expect `InpPullbackBars`, `InpMinRR` and the exit mode to need tuning on
  `GOLDm#`.
## 17. Kumo Breakout EA (flat-kijun filter)

**File:** `experimental-kumo-breakout-ea.mq5` (Magic `20260845`)

A single-timeframe (M1) breakout experiment: price and the chikou span both
must break out of the cloud, the kumo twist must agree, and — the point of
the build — the kijun must be sloping before a trade opens. It directly
tests the concern that breakouts are preceded by flat, choppy areas:
**skip and wait** instead of trading through the noise.

### Rules

- **Entry:** on a closed M1 bar, VPS-style alignment plus breakout: the
  close must be above tenkan, kijun and the cloud top (long) or below
  all three (short), *and* the chikou span must be clear of tenkan,
  kijun and the cloud at its plotted position (`chShift = 1 + Kijun`),
  *and* the kumo twist must agree (Span A above Span B for longs, below
  for shorts). Entry fires while the breakout state holds — if the
  flat-kijun filter blocks the first bar of a breakout, the EA waits and
  enters later in the same move once the kijun angles.
- **Flat-kijun filter:** before opening, the kijun's slope over
  `InpFlatBars` (default 10) M1 bars is checked against `InpFlatATRMult`
  (default 0.15) x ATR(M1). A flat kijun — a move within that threshold —
  skips the trade and waits. Unreadable values count as flat (conservative).
- **Thick-cloud filter:** the cloud itself must be thick — Span A and
  Span B at least `InpMinCloudATR` (default 0.5) x ATR(M1) apart. A thin,
  narrowing cloud is the consolidation the build is designed to avoid, so
  a breakout through it skips and waits until the cloud widens.
  Unreadable values count as thin (conservative).
- **Future-cloud angle:** the cloud drawn Kijun bars ahead of price must
  also be angled in the trade direction — from the last closed bar out to
  the far end of the drawn cloud, both spans must rise (long) or fall
  (short) by more than `InpFlatATRMult` x ATR(M1). A cloud that flattens
  or tilts against the breakout blocks the entry. Unreadable values count
  as not angled (conservative).
- **ADX(51) filters — key levels 9, 17, 26:** at the breakout, the
  directional index in the trade direction must sit in the window
  **(17, 26]** — a buy needs 17 < +DI <= 26, a sell 17 < -DI <= 26.
  Below 17 the breakout is too weak, above 26 it is overextended —
  either way, no trade. The trade-direction DI must also **dominate**
  the other DI (+DI > -DI for a buy, -DI > +DI for a sell) so the
  cross-back exit is well defined. And the +DI/-DI lines must have
  crossed **exactly once** over the last **9** periods: no crossover
  = no setup (the lines haven't just turned), more than one =
  consolidation — either way, no trade. Unreadable values block the
  entry (conservative).
- **Angled kijun:** the kijun must also be angled *in the breakout
  direction* — rising for a long, falling for a short — so the cross fires
  with the trend, not against it.
- **Exit:** close when the trade-direction DI crosses back over the
  other DI line — a long exits on the closed bar where +DI crossed
  below -DI, a short where -DI crossed below +DI. Because entry
  requires the DI to dominate, the cross back is always still ahead of
  the trade. The ATR(M1) stop loss is the only other way out.
- **Risk:** one fixed position of `InpFixedLots` (default 0.10) by
  default — flip `InpUseFixedLots` off to get the H4-M1 VPS equity-tiered
  ladder sizing, `CapToRisk` and `CapToMargin`. Either way: ATR(M1) stop
  loss on every order, spread filter, re-entry cooldown, verified
  closes, once-per-minute gating, no Alert popups (Print + push only).
- **Logging:** skipped entries are journaled with the reason (`InpLogSkips`,
  default on) so the "waiting" behavior is visible — e.g. *kumo breakout but
  kijun flat — skipping and waiting*.

### Flat-kijun filter meaning

The kijun counts as flat when its move over `InpFlatBars` bars is <=
`InpFlatATRMult` x ATR(M1) — the same measure as the reversion build
(section 2) and the structure-map builds (sections 14-15). On M1 gold,
`InpFlatBars = 10` and `InpFlatATRMult = 0.15` means roughly: the kijun may
not have moved more than a bar-and-a-half of typical M1 range over the last
ten bars.

### Why it exists

The previous discussion: breakouts on M1 are preceded by consolidation —
price inside a narrowing cloud, flat lines, whipsaw. The question this
build answers is whether filtering out flat-kijun breakouts and only
entering when the kijun is angled in the trade direction raises the win
rate enough to pay for the later, higher-risk entries it accepts.

The ADX(51) filters add a second layer to that same concern: the
directional index must be strong (above 17), not overextended (26 cap),
dominant over the other DI, and the +DI/-DI lines must have crossed
exactly once in the last 9 periods — a fresh, clean turn with strength
but no chop. The exit then lets the trade run for as long as the
directional push itself lasts: the position is held until the DI lines
cross back over again — the momentum that opened the trade is the
momentum that closes it.

### Crossover possibilities (three ADX lines, six directed events)

With +DI, -DI and ADX, every pairwise crossover exists in both
directions — six events total:

| Event | Meaning | Used by this EA |
|---|---|---|
| +DI crosses **above** -DI | Buy momentum overtakes sell momentum | **Buy setup** (one such cross in the 9-period window) |
| +DI crosses **below** -DI | Buy momentum lost to sell momentum | **Long exit** (cross back) |
| +DI crosses **above** ADX | Buy momentum stronger than average | — |
| +DI crosses **below** ADX | Buy momentum fading below average | — |
| -DI crosses **above** ADX | Sell momentum stronger than average | — |
| -DI crosses **below** ADX | Sell momentum fading below average | — |

The mirror events for a short are -DI crossing **above** +DI (sell
setup) and -DI crossing **below** +DI (short exit, cross back). The
ADX-line crosses are not used — ADX(51) is roughly the average of the
DIs, so a DI crossing ADX is a lagged echo of the DI/DI cross. The
trade exits on the cross back, or the ATR stop.

### Status & caveats

- **Not yet compiled / not yet backtested.** Treat the first tester run as
  a compile check.
- The flat filter necessarily delays entries — the first bars of a real
  breakout can have a still-flat kijun, and this EA will sit those out. The
  `InpLogSkips` journal shows how often that happens.
- Crossover exits react to the DI lines themselves — a trade is held
  only as long as the directional push holds, so givebacks come from the
  lag between price and the ADX(51) lines, not from waiting for price to
  travel back to a level. The ATR stop is the only other way out.
- Single-timeframe by design — the tradeoff being tested is the flat
  filter itself, not multi-TF agreement. `TF_M1` is a single constant at
  the top of the file if a higher timeframe is ever wanted.

---

## 18. Dual-Mode H4/H1 Kijun-Start EA (VPS merge experiment)

**Files:** `experiments/experimental-h4-m1-kijun-start-vps-ea.mq5` (the
experiment), promoted on 2026-08-14 to **`ichimoku-h4-m1-vps-ea.mq5`** — the
single production VPS file replacing both former VPS builds (originals
archived 2026-08-14 as `archives/ichimoku-h4-m1-vps-ea-archived20260814.mq5`
and `archives/ichimoku-h1-m1-vps-ea-archived20260814.mq5`).
Magic `20260846` = H4 mode, `20260847` = H1 mode.

> **Superseded, 2026-08-18.** This top-down dual-mode build is no longer the
> production VPS EA — the H1-bias bottom-up stack (section 20) took over the
> `ichimoku-h4-m1-vps-ea.mq5` / `ichimoku-h4-m1-mt5pc-ea.mq5` filenames. The
> dual-mode files it describes are archived as
> `archives/ichimoku-h4-m1-vps-ea-archived20260818.mq5` and
> `archives/ichimoku-h4-m1-mt5pc-ea-archived20260818.mq5`; the notes below
> describe them as they were.

A single file that merges **both live VPS builds** — `ichimoku-h4-m1-vps-ea.mq5`
and `ichimoku-h1-m1-vps-ea.mq5` — selected with `InpTopTF`:

| Mode | Stack | Kijun exit TF | Filter/cloud TFs | Magic |
|------|-------|---------------|------------------|-------|
| `TOP_H4` (0) | H4→M1 (6 TFs) | M15 kijun cross | M15 kijun-start; cloud bias H4 + M15 | `20260846` |
| `TOP_H1` (1) | H1→M1 (5 TFs) | M5 kijun cross | M5 kijun-start; cloud bias H1 + M5 | `20260847` |

Each mode is byte-identical to its live VPS build for entry, exit, trail,
BE30 and risk — including the mode's own equity ladder (the H1 VPS uses
smaller order batches than the H4 VPS) — with **two extra entry gates**
applied after the full stack alignment fires:

1. **Kijun-start** — the last 3 values of the kijun on the filter TF:
   - **Flat kijun → no entry.** If all three values sit within the
     flatness tolerance of each other, the kijun is flat and the entry is
     skipped entirely. Tolerance: `InpKijunFlatPoints` (default 30 points,
     M15 kijun in H4 mode) or `InpM5KijunFlatPoints` (default 10 points,
     M5 kijun in H1 mode).
   - **Starting to move + angle in the trade direction → entry.** The kijun
     must have *broken out* of the flat tolerance with its newest value
     angled with the trade: rising for a long, falling for a short. A kijun
     moving against the trade, or one whose values are unavailable, also
     blocks the entry.
2. **Cloud bias** — the cloud must carry the trade's bias on both the top
   timeframe and the filter timeframe: **Span A above Span B** (bullish
   cloud) for a long, **Span A below Span B** (bearish cloud) for a short,
   at both the last closed bar and the far end of the future-cloud window
   (shift `1 − Kijun`). A buy never opens under a red cloud.

The cloud-bias condition is inspired by the Kumo breakout EA (section
17) — its alignment check also requires the kumo twist. The kumo build's
*thick-cloud* and *future-cloud angle* requirements were deliberately
**not** ported; the bias alone is the gate.

| Parameter | Default | Description |
|-----------|---------|--------------|
| `InpTopTF` | `TOP_H4` | 0 = H4 stack (H4→M1), 1 = H1 stack (H1→M1) |
| `InpKijunStartEnabled` | `true` | Master switch for the kijun-start filter |
| `InpKijunFlatPoints` | 30 | H4 mode: flatness tolerance (points) for the M15 kijun (3 values within this = flat) |
| `InpM5KijunFlatPoints` | 10 | H1 mode: flatness tolerance (points) for the M5 kijun (3 values within this = flat) |
| `InpCloudBiasEnabled` | `true` | Master switch for the cloud bias filter |

On gold (`GOLDm#`, 1 point = 0.01), 30 points is a third of a dollar —
small enough that a genuinely flat M15 kijun is still caught, large
enough to ignore rounding noise. 10 points is a tenth of a dollar for the
faster-moving M5 kijun.

### Status & caveats

- **Not yet backtested.** Suggested first pass: per mode, run the same
  symbol/period with the filter groups on vs off to isolate each one's
  effect — `InpKijunStartEnabled = false` + `InpCloudBiasEnabled = false`
  is exactly the known VPS baseline for that mode.
- The two modes use distinct magic numbers (`20260846` / `20260847`), so
  an H4-mode and an H1-mode instance can run on the same account/symbol
  without colliding. Note: the archived live VPS EAs used `20260815` (H4)
  and `20260814` (H1) — when replacing a live EA, either close its open
  positions first or point this build's magic at the live values so it
  adopts them.
- The filters necessarily delay entries: the first bar of a real move can
  still have a flat kijun, and this build will sit those signals out until
  the kijun angles and the clouds carry the right bias.
- Only the newest kijun leg (`shift 1` vs `shift 2`) is required to point
  with the trade; the older leg may be flat or already moving — i.e. both
  a *starting* move and a *continuing* one qualify, so long as the whole
  three-value shape is not flat. Tighten to "older two flat, newest
  breaking out" by editing `CheckKijunStart()` if backtests show entries
  too late in the move.

---

## 19. Bottom-Up Stack EA (per-level chain alignment, five tiers)

**File:** `experimental-bottomup-stack-ea.mq5`
**Snapshot:** `experimental-bottomup-stack-ea-very-profitable.mq5` — a saved
checkpoint (touch-only kumo exit, no H4 overextension filter, no ADX trend
filter; see below)
**Magic number:** `20260848` — fresh, distinct from every other build

A structural departure from the single-alignment-gate EAs: instead of one
boolean "all TFs aligned" check that opens one trade, this build treats the
6-TF stack (M1→H4) as five nested tiers and opens a trade at **whichever
tier the alignment currently reaches**, bottom-up:

| Tier | Requires aligned | Opens on |
|------|-------------------|----------|
| M5  | M1 + M5 | M5 |
| M15 | M1 + M5 + M15 | M15 |
| M30 | M1 + M5 + M15 + M30 | M30 |
| H1  | M1 … H1 | H1 |
| H4  | M1 … H4 | H4 |

M1 alone never trades — it's only the base of the chain. `ChainAligned()`
walks the stack from M1 upward and returns the common direction only if
every timeframe up to the tier agrees; a single mismatched TF breaks the
chain for that tier (and every tier above it, since they include it).

### Entry filters (checked before a tier is allowed to open)

- **Cloud bias** (`InpCloudBiasEnabled`, default on) — Span A vs Span B must
  carry the trade's bias, checked at the last closed bar and the far end of
  the future-cloud window, on the tier TF **and** the TF directly below it.
- **H4 bias** (`InpH4Bias`, default on) — H4 is the bias for the *entire*
  stack: H4 bullish allows buys only (a lower-TF sell is just a pullback),
  H4 bearish allows sells only, H4 unaligned blocks every tier, including M5.
- **D1 filter, H4 tier only** (`InpD1Filter`, default on) — the H4 tier also
  needs D1 to carry the same bias; D1 closed inside its own cloud blocks new
  H4 trades (lower tiers are unaffected).
- **H4 overextension filter, H1/H4 tiers only** (`H4Overextended()`) — three
  independent H4-only measures, any one of which blocks new H1/H4 entries
  (M5/M15/M30 may still trade):
  1. **Distance** (`InpOverextDistATR`, default 3.0): last closed H4 close is
     ≥ this × ATR(H4) from tenkan, kijun, *or* the cloud edge (worst-case of
     the three).
  2. **Huge candles** (`InpOverextCandleATR`, default 2.5): the max range of
     the last 3 closed H4 bars is ≥ this × ATR(H4) — the trending candles
     have gotten enormous.
  3. **No touch** (`InpOverextNoTouch`, default 26 bars): no H4 candle in the
     lookback window has touched tenkan, kijun, or the cloud — price has run
     away from every pullback reference.
  Any sub-check set to `0` is disabled; unreadable data is treated as "not
  overextended" (allows entry).
- **Trend strength** (`InpTrendADX`, default on) — H4 ADX must be ≥
  `InpTrendADXLevel` (default 25) for *any* tier to open; a flat/choppy H4
  blocks the whole stack, not just H1/H4.

### Entry consolidation (one position per symbol)

When several tiers align at the same moment, only the **largest** (highest
TF) tier opens — any smaller tier already running on the symbol is closed
first (`superseded by <TF>`). So at most one position runs per symbol at a
time, always the highest tier the chain currently reaches.

### Exit logic

Two independently-configurable layers:

- **Cloud exit** (`InpKumoExit`) — the trade's main exit, evaluated once per
  closed M1 bar:
  - `KUMO_TOUCH` (0, default): exits the instant price **touches** the tier
    TF's cloud edge intra-bar — fast, but a normal trend pullback that
    grazes the cloud cuts the trade short.
  - `KUMO_CLOSE` (1): waits for the tier TF bar to **close** inside (or
    beyond) the cloud — rides trends further, added after the touch-only
    snapshot below.
- **Rejection candle exit** (`InpRejectionExit`, default **off**) — closes a
  trade when a very strong rejection candle forms against it on the tier TF:
  all four conditions must hold — opposing body, sweeps the swing extreme of
  the last `InpRejSwingBars` bars, wick ≥ `InpRejWickPct` of the range, close
  in the outer `InpRejClosePct` of the range.
- **Profit protection** (always on, once a trade is green): break-even once
  profit ≥ `InpBEProfitATR` × ATR (or the tighter `InpBEProfitH1H4` for the
  H1/H4 tiers), then an ATR chandelier trail behind the peak — H1/H4 arm at
  `InpTrailActivateATR` × ATR, M5/M15/M30 only arm on a spike
  (`InpSpikeLockATR` × ATR). Both are tighten-only and use each level's own
  TF for ATR.
- **No entry stop loss.** The trade runs naked until an exit fires; the BE/
  trail layer is the only protection until then.

### Risk sizing — three equity tiers, de-risking as the account grows

Every trade risks a fixed % of **actual equity at entry** against a
reference distance of `ATR(level TF) × InpRiskATRMult` (sizing basis only —
no stop is attached at that distance). The % drops as equity grows:

| Regime | Equity | M5 | M15 | M30 | H1 | H4 |
|--------|--------|----|-----|-----|----|----|
| Tier 1 (full) | < `InpRiskTier2At` ($7000) | 1% | 1% | 5% | 10% | 20% |
| Tier 2 (half) | $7000–$13000 | 0.5% | 0.5% | 2.5% | 5% | 10% |
| Tier 3 (tiny) | ≥ `InpRiskTier3At` ($13000) | 0.1% | 0.1% | 0.2% | 1% | 2% |

Falls back to `InpFixedLots` when ATR/tick sizing data is unavailable; every
order is capped to free margin so it fills fully.

### The "very-profitable" snapshot

`experimental-bottomup-stack-ea-very-profitable.mq5` was saved (commit
`5fdd401`) as a checkpoint of a run described as very profitable, before the
H4 overextension filter, ADX trend-strength filter, and `KUMO_CLOSE` exit
mode were added — it has `InpKumoExit` hard-coded to touch-only, the D1
filter and 3-tier risk regime already in place, and no
`H4Overextended()`/`H4TrendOK()` gates at all. Useful as an A/B baseline
against the current file to see what those three additions changed.

### Status & caveats

- **Not yet backtested.** No F7 compile/Strategy Tester run recorded in this
  repo — the "very-profitable" label describes a prior manual/demo run, not
  a reproduced backtest artifact.
- **No entry stop loss** — every position is naked until BE arms; a fast
  adverse move right after entry has nothing to catch it before the cloud
  exit or a manual close.
- **Overextension and ADX filters are new and unvalidated** — compare
  against the `-very-profitable` snapshot (which lacks both) to see whether
  they help or just reduce trade count.
- **`KUMO_TOUCH` is the default** even though `KUMO_CLOSE` was added to let
  trends run further — hasn't been A/B'd yet; flip `InpKumoExit` to compare.
- Five tiers × per-symbol state means CPU/array usage scales with
  `symsCount × LEVELS` — trivial for a handful of symbols, worth checking
  before scaling `Symbols` up toward `MAX_SYMS` (60).

---

## 20. Bottom-Up Stack EA — H1 Bias variant *(promoted to the main builds)*

**File:** `experimental-bottomup-stack-h1-bias-ea.mq5`
**Forked from:** `experimental-bottomup-stack-ea-very-profitable.mq5` (the
"very profitable" snapshot running on the VPS — section 19)
**Magic number:** `20260850`

> **Status: promoted, 2026-08-18.** This variant is now the production
> strategy. Its code was copied to `ichimoku-h4-m1-vps-ea.mq5` (VPS, magic
> `20260850` carried over so positions it already opened keep being managed)
> and to `ichimoku-h4-m1-mt5pc-ea.mq5` (desktop, magic `20260852`, plus
> `Alert()` popups on every entry/exit and the weekly equity reminder). The
> top-down alignment builds that previously held those filenames were
> archived as `archives/ichimoku-h4-m1-vps-ea-archived20260818.mq5` and
> `archives/ichimoku-h4-m1-mt5pc-ea-archived20260818.mq5`. The write-up below
> describes the strategy as it was developed here; the main
> [README](../README.md#how-the-strategy-works) now documents it as the
> shipped behaviour. Edit the root files, not this one, for live changes.

A single-change fork of the very-profitable snapshot. Everything else — the
five-tier bottom-up chain, the touch-only kumo exit, the cloud bias gate, the
3-tier equity risk regime, the BE/chandelier protection layer, no entry stop
loss — is byte-for-byte the snapshot. The one addition is a **second, smaller
directional bias on H1**, so that an undecided H4 no longer freezes the whole
stack.

### The problem it addresses

In the snapshot, `InpH4Bias` makes H4 the bias for *every* tier: H4 bullish
allows buys only, H4 bearish sells only, and **H4 unaligned blocks all five
tiers, M5 included**. H4 spends a large share of the time neither above nor
below its own tenkan/kijun/cloud (or with the chikou disagreeing), and during
those stretches a perfectly clean M1→M30 chain produces no trade at all.

### What the H1 bias does

When H4 offers no direction, the lower tiers may fall back on H1: a tier at or
below `InpH1BiasMaxTier` opens if **H1 itself is aligned** with the trade —
the same price + chikou vs tenkan/kijun/cloud test the H4 bias uses, one
timeframe down. The H4 bias is untouched as the primary path, and the D1
filter on the H4 tier is untouched as well.

Resolution order in `EntryBiasOK()`, evaluated after the chain and cloud-bias
checks the snapshot already ran:

| H4 state | Tier ≤ `InpH1BiasMaxTier` | Tier above it (H1/H4) |
|----------|---------------------------|------------------------|
| Aligned **with** the trade | opens (logged `bias H4`) | opens (logged `bias H4`) |
| **Flat** (unaligned / in its cloud) | opens **if H1 is aligned** (logged `bias H1`) — **new** | blocked, as before |
| Aligned **against** the trade | blocked, unless `H1BIAS_ALWAYS` (then logged `bias H1x`) | blocked, as before |

The H4 tier can never use the stand-in — it always needs H4 *and* D1 itself.

### New inputs

| Input | Default | Meaning |
|-------|---------|---------|
| `InpH1BiasMode` | `H1BIAS_FLAT_H4` (1) | `0` = off (identical to the snapshot), `1` = stand in only while H4 is flat, `2` = stand in even against an aligned H4 (counter-H4 on the lower tiers) |
| `InpH1BiasMaxTier` | `H1TIER_M30` (2) | Highest tier allowed to enter on the H1 bias — `0` M5, `1` M15, `2` M30, `3` H1. The H4 tier is deliberately not an option |
| `InpH1BiasCloudCheck` | `true` | Also require the H1 kumo (Span A vs Span B, now and at the far end of the future cloud) to carry the trade's bias |

Setting `InpH1BiasMode = H1BIAS_OFF` reduces the build exactly to the
snapshot's entry behaviour — that's the A/B baseline switch.

Every entry now logs which bias authorised it (`… (bottom-up, bias H4)` /
`bias H1` / `bias H1x`), so the journal separates the new H1-bias trades from
the H4 ones without having to reconstruct the H4 state after the fact.

### Note on `InpH1BiasMaxTier = H1TIER_H1`

At the H1 tier the chain check already requires M1…H1 aligned, so the H1 bias
is trivially satisfied there. Opening that tier up therefore means "the H1
tier trades whenever its chain aligns and H4 isn't opposed" — a much larger
loosening than the M5/M15/M30 default, and the H1 tier carries tier-1 risk of
10% equity. Treat it as a separate experiment, not a default.

### Status & caveats

- **Not backtested when it was promoted.** No F7 compile or Strategy Tester
  run is recorded in this repo for it; it went live on the strength of the
  snapshot's forward results plus the reasoning above. Compile and test any
  further change before it reaches the account.
- **More trades means more of everything**, including drawdown. The tiers
  this opens up are exactly the ones the H4 bias was suppressing, and they
  run with the snapshot's risk table (M5/M15 1%, M30 5% of equity in tier 1)
  and **no entry stop loss**. A/B it against `InpH1BiasMode = H1BIAS_OFF` on
  the same period before judging it.
- **A flat H4 is not the same as a safe H4.** H4 unaligned often means a
  range or a turn; the H1 stand-in deliberately trades into that, relying on
  the touch-only kumo exit to cut losers fast.
- **`H1BIAS_ALWAYS` is genuinely counter-trend** on the lower tiers — the H4
  bias exists precisely to stop those entries. Off by default for that reason.
- Trade count still passes through entry consolidation: when H4 later aligns
  and the H4 tier opens, any lower tier opened on the H1 bias is closed and
  superseded, exactly as before.

---

## 21. Bottom-Up Stack EA — D1..M1 stack with a bias ladder

**File:** `experimental-bottomup-stack-d1-ladder-ea.mq5`
**Forked from:** `experimental-bottomup-stack-h1-bias-ea.mq5` (section 20),
which is left untouched
**Magic number:** `20260851` — fresh, so it runs alongside the live builds
(VPS `20260850`, desktop `20260852`), the snapshot (`20260848`) and the
archived top-down builds (`20260846`/`20260847`, `20260830`/`20260831`)

Takes the H1-bias build and changes the stack's top end and how entries are
qualified. Everything else — the bottom-up chain, the touch-only kumo exit,
the cloud bias gate, the equity risk regime, the BE/chandelier protection
layer, no entry stop loss — is unchanged. Three additions:

1. a **D1 tier** on top of H4, so the full M1…D1 chain is tradable;
2. a **flat-kijun filter on every timeframe**, so a breakout over a stalled
   kijun is not an alignment at all; and
3. a **bias ladder** — D1 → H4 → H1 — in which a *flat* step stands aside and
   hands the tiers below to the next step down, while an *opposed* step still
   blocks.

### The six tiers

| Tier | Chain required | Bias above it |
|------|----------------|---------------|
| M5 | M1 + M5 | H4, or H1 as stand-in |
| M15 | M1 … M15 | H4, or H1 as stand-in |
| M30 | M1 … M30 | H4, or H1 as stand-in (default `InpH1BiasMaxTier`) |
| H1 | M1 … H1 | H4 (stand-in only if `InpH1BiasMaxTier = H1TIER_H1`) |
| H4 | M1 … H4 | the D1 step (`InpD1Filter`) |
| **D1** | **M1 … D1** | **none — its own chain is the bias** |

Consolidation is unchanged: when several tiers align at once only the largest
opens, and smaller tiers already running on the symbol are closed first. D1
now sits at the top of that ordering, so an aligning D1 tier supersedes a
running H4 trade.

The D1 tier inherits the H1/H4 branch of the protection layer (`lvl >= 3`):
the tighter `InpBEProfitH1H4` break-even and the `InpTrailActivateATR`
chandelier trail, both measured against ATR(D1). Its exit is the same
touch-only kumo exit, on the D1 cloud.

### Flat-kijun filter — inside the alignment test

`CheckAlign()` requires the timeframe's own kijun to be sloping the same way
as the breakout. The test compares **two values** — the last two closed bars —
and flat means they are the *same*:

```
kijun[1] > kijun[2]  → rising     (+1)
kijun[1] < kijun[2]  → falling    (−1)
kijun[1] = kijun[2]  → FLAT        (0)   → that TF is not aligned, either way
```

No ATR tolerance: the kijun is the midpoint of its own `Kijun`-period high/low
range, so an unchanged kijun means that range has not moved at all and price
is merely rotating inside it. The comparison is exact — the epsilon in the
code is `SYMBOL_POINT × 0.01`, there to absorb float noise, not to act as a
tolerance band. `InpKijunFlatBars` sets the gap between the two values read
(default `1` = the last two closed bars); raising it compares further back.

Because the requirement lives inside `CheckAlign()`, it applies **everywhere
that function is used**: every rung of a tier's chain (M1 included) and every
step of the bias ladder. There is no separate bias-only guard.

| Input | Default | Meaning |
|-------|---------|---------|
| `InpKijunFlatGuard` | `true` | Require a sloping kijun on every TF. `false` restores the pure price+chikou test — i.e. section 20's entry behaviour |
| `InpKijunFlatBars` | `1` | Gap between the two kijun values compared — `1` is the last two closed bars (clamped to ≥ 1) |

The per-level `atr[]` and the separate `ichD1[]` daily handle of section 20
collapsed into one per-TF array (`atrTF[sym][tf]`, `InpATRPeriod`) when D1
joined the stack. ATR plays no part in the flat test, so the M1 slot is unused
and stays `INVALID_HANDLE`; ATR is still what risk sizing, the break-even and
the trail measure against, per tier TF.

### The bias ladder

Each step gates the tiers below it. The key property: **flat is not a veto,
it is a hand-off.**

| Step | Aligned with the trade | Flat (no breakout, or flat kijun) | Aligned against |
|------|------------------------|-----------------------------------|-----------------|
| D1 | authorises the H4 tier (logged `bias D1`) | no D1-tier trade; the H4 tier stands on H4 itself | blocks the H4 tier |
| H4 | authorises every tier below (logged `bias H4`) | no H4-tier trade; tiers ≤ `InpH1BiasMaxTier` may open on H1 | blocks, unless `H1BIAS_ALWAYS` |
| H1 | authorises the stand-in (logged `bias H1`) | nothing opens on the stand-in | no stand-in |

So a flat daily stops daily trades without freezing H4; a flat H4 stops H4
trades without freezing M5–M30; and since the flat-kijun filter is part of
alignment, "flat" now includes "broke out but the kijun has stalled".

`InpD1Filter` became a three-way mode for the daily step:

| Value | Behaviour |
|-------|-----------|
| `D1F_OFF` (0) | no daily step at all |
| `D1F_NOT_OPPOSED` (1, default) | only an opposed D1 blocks the H4 tier; a flat D1 stands aside |
| `D1F_REQUIRED` (2) | D1 must itself carry the trade — section 20's strict filter |

`InpH1BiasMode` / `InpH1BiasMaxTier` / `InpH1BiasCloudCheck` are unchanged
from section 20, and the H4 and D1 tiers still never use the stand-in.

Every entry logs the step that authorised it — `… (bottom-up, bias D1)` /
`bias H4` / `bias H1` / `bias H1x` — so the journal separates ladder levels
without reconstructing state after the fact.

### Risk for the D1 tier

`InpRiskPctD1` = **20 / 10 / 2** across the three equity regimes — the same
row as H4, deliberately *not* the next doubling the lower ladder implies
(1, 1, 5, 10, 20 → 40 would be reckless on a build with no entry stop loss).
Treat it as a starting point to tune, not a validated number.

### Status & caveats

- **Not backtested, not compiled here.** No F7 compile or Strategy Tester run
  is recorded in this repo. Compile and test before this goes near an account.
- **Trade count drops.** Every rung of every chain now needs a moving kijun,
  M1 included. The D1 tier in particular needs all seven timeframes aligned
  *and* sloping at once — expect it to fire rarely, which is the point, but
  verify it fires at all over your test window before concluding the wiring
  works.
- **The ladder cuts both ways.** `D1F_NOT_OPPOSED` *loosens* the H4 tier
  relative to section 20's strict D1 filter (a flat daily no longer blocks
  it), while the flat-kijun filter tightens everything. A/B those two
  separately — `InpD1Filter = D1F_REQUIRED` and `InpKijunFlatGuard = false` —
  or the effects will be impossible to attribute.
- **The flat test is exact, so it is strict on the fast timeframes.** One
  point of movement between the last two M1 kijun values counts as "sloping".
  That makes the filter mostly a *stall* detector — it removes the dead-flat
  kijun of a tight range, not the shallow drift of a weak trend. If the intent
  is to demand real slope, raise `InpKijunFlatBars` so the two values sit
  further apart.
- **A flat H4 is still not a safe H4.** The H1 stand-in deliberately trades
  into an undecided daily/4-hour picture, relying on the touch-only kumo exit
  to cut losers fast.
- **No entry stop loss** — every position is naked until BE arms, and the D1
  tier carries 20% of equity in the tier-1 regime.
- **Section 20's `.set` files will not load here**: `InpD1Filter` is an enum
  rather than a `bool`, and the risk inputs gained a D1 row.

---

## 22. Bottom-Up Stack EA — standard-account build ($100 start)

**File:** `experimental-bottomup-stack-standard-account-ea.mq5`
**Forked from:** `experimental-bottomup-stack-h1-bias-ea.mq5` (the H1-bias
variant, magic `20260850` — the version currently deployed), which is left
untouched. That parent's executable code is identical to the live VPS build
`ichimoku-h4-m1-vps-ea.mq5` apart from one input-group label, so this fork
carries the same strategy either way.
**Magic number:** `20260854` — fresh, so a standard-account instance never
adopts or manages positions belonging to the H1-bias parent / VPS build
(`20260850`), the desktop build (`20260852`), the D1-ladder fork
(`20260851`) or anything archived

The same strategy re-scaled for a **standard (full-size) account funded with
about $100**. The trading logic is byte-for-byte the parent's — bottom-up
chain alignment, H4 bias with the H1 stand-in, D1 filter on the H4 tier,
touch-only kumo exit, BE + chandelier protection, no entry stop loss. **Only
the money management differs.** `diff` the two files and every hunk should
land in the risk inputs, the sizing functions, or the entry call site.

### Why a separate build at all

On a standard account the smallest lot the broker accepts (0.01) is a
hundred times the exposure of the same number on a cent-sized account. On
gold, 0.01 lot = 1 oz ≈ $1 of P/L per $1 of price.

The parent's sizing ends with `MathMax(lotMin, MathMin(lotMax, lots))`.
Whenever the risk-correct size falls below the broker minimum, that line
silently rounds the order **up** and the trade risks whatever the minimum lot
happens to risk — not what its tier asked for. On a cent-sized account the
minimum is tiny and the rounding is harmless. On a $100 standard account it
is the *dominant* risk: an H4 trade against a reference distance of
ATR(H4) × 2 (≈ $50 of gold) risks ≈ $50 at 0.01 lot, half the account, no
matter what percentage is configured.

### What changed

1. **Every risk percentage is exactly a quarter of the parent's**, in the
   same three-tier de-risking shape:

   | Regime | Equity | M5 | M15 | M30 | H1 | H4 |
   |--------|--------|----|-----|-----|----|----|
   | Tier 1 (full) | < `InpRiskTier2At` ($700) | 0.25% | 0.25% | 1.25% | 2.5% | 5% |
   | Tier 2 (half) | $700–$1300 | 0.125% | 0.125% | 0.625% | 1.25% | 2.5% |
   | Tier 3 (tiny) | ≥ `InpRiskTier3At` ($1300) | 0.025% | 0.025% | 0.05% | 0.25% | 0.5% |

   That is the parent's ladder (1/1/5/10/20 → 0.5/0.5/2.5/5/10 →
   0.1/0.1/0.2/1/2) divided by four throughout.

2. **Equity thresholds scaled to the smaller start** — $700 and $1300,
   i.e. the parent's 7000/13000 in the same ratio against a $100 account,
   so the de-risking still triggers after a 7× and a 13× rather than after a
   gain the account can never reach.

3. **Minimum-lot honesty gate** (`InpMinLotMaxRiskPct`, default 10%) — the
   substantive change. When the risk-correct size rounds below `InpMinLots`
   (0.01), `SizedLots()` prices what that minimum lot would actually risk
   over the reference distance and **skips the entry** when it exceeds
   `InpMinLotMaxRiskPct` of equity. Set it to 0 to refuse every minimum-lot
   trade outright; raise it to re-enable the parent's round-up knowingly.

4. **No silent fixed-lot fallback** — `InpFixedLots` defaults to 0, so a
   trade whose ATR/tick sizing data is unavailable is skipped rather than
   sent at an arbitrary size. Set it to 0.01 to restore a fallback.

5. **Margin cap skips instead of clamping up** — an order the free margin
   cannot carry at the minimum lot is skipped, where the parent clamped
   `maxLots` back up to `lotMin` and sent it anyway.

6. **Sizing now runs before the supersede-close.** In the parent the
   entry consolidation closes every smaller running tier and *then* sizes the
   winner. With the gate in place a blocked higher tier would kill a
   perfectly good M5 trade and open nothing, so `SizedLots()` is called
   first and a zero result skips the whole consolidation. The margin cap
   still runs after the closes, when their margin has been released.

Skips are logged to the journal, throttled to one line per symbol/level per
hour so a tier that stays aligned and blocked for hours does not flood it.

### What this actually does at $100 — read this before deploying

Modelled on gold with typical ATR (M5 $2, M15 $4, M30 $6, H1 $10, H4 $25)
and the default 10% cap:

| Equity | M5 | M15 | M30 | H1 | H4 |
|--------|----|-----|-----|----|----|
| $100 | 0.01 (4% risk) | 0.01 (8%) | **skip** (12%) | **skip** (20%) | **skip** (50%) |
| $700 | 0.01 (0.6%) | 0.01 (1.1%) | 0.01 (1.7%) | 0.01 (2.9%) | 0.01 (7.1%) |
| $1300+ | 0.01 (0.3%) | 0.01 (0.6%) | 0.01 (0.9%) | 0.01 (1.5%) | 0.01 (3.8%) |

Two things follow, and neither is a bug:

- **At $100 only the fast tiers can trade.** M30/H1/H4 stay blocked until
  equity is large enough that a minimum lot is a sane fraction of it, then
  unlock on their own. That is the intended behaviour of the gate — the
  alternative is an H4 trade risking half the account.
- **The risk percentages are not the binding constraint at this size.** Every
  trade is 0.01 lot because the risk-correct size is far below it; the
  percentages only start to govern lot size once equity reaches roughly
  $10k–$20k on gold. Below that, what actually controls risk per trade is
  `InpMinLotMaxRiskPct` and the ATR of the tier. Tune that input, not the
  risk table, while the account is small.

### Status & caveats

- **Not compiled, not backtested here.** No F7 compile or Strategy Tester run
  is recorded in this repo. Compile and demo-test before this touches money.
- **The tier thresholds are a judgement call.** $700/$1300 preserve the
  parent's 7000:13000 ratio against a $100 start, but they de-risk the account
  at roughly the point where the risk table would otherwise have started to
  bind, keeping it inert for longer. Leaving them at 7000/13000 is a
  defensible alternative and a one-input change.
- **The 10% default cap is not a validated number**, it is a starting point
  chosen so the fast tiers can trade at $100 while the big ones cannot. It
  is still a 10%-of-equity loss per trade in the worst case, on a build with
  **no entry stop loss** — the reference distance is a sizing basis, not a
  stop, and a gap can exceed it.
- **`.set` files from the parent will not load here** — `InpFixedLots`
  changed meaning and `InpMinLots` / `InpMinLotMaxRiskPct` are new.
- **Cent-account instances must not run this file**, and vice versa: the
  magic numbers differ deliberately so the two never manage each other's
  positions.

---

## 23. Bottom-Up Stack EA — M1 as a tradable tier

**File:** `experimental-bottomup-stack-m1-tier-ea.mq5`
**Forked from:** `experimental-bottomup-stack-h1-bias-ea.mq5` (section 20 —
the build promoted to the VPS and desktop EAs), which is left untouched
**Magic number:** `20260856` — fresh, so this fork never adopts or manages
positions belonging to the VPS build (`20260850`), the desktop build
(`20260852`), the D1-ladder fork (`20260851`) or the standard-account build
(`20260854`)

One change to the promoted build: **M1 trades**. Everything else — the
per-TF alignment test, the per-tier kumo-touch exit, the H4 bias with its H1
stand-in, the D1 filter on the H4 tier, entry consolidation, the 3-tier
equity risk regime, the BE/chandelier protection layer, no entry stop loss —
is the parent's.

### M1 as a tier

In the parent, M1 is the foot of every chain and never opens anything: the
header says so outright, *"M1 alone never trades — it is only the start of
the stack."* Here it becomes a sixth tier. `LEVELS` goes from 5 to 6 and a
tier's index is now its own index in `tfs[]` rather than one above it, so
tier 0 is M1 and its chain check (`ChainAligned(s, 0)`) is simply M1 aligned
on its own — a chain of one.

Everything that was keyed to the tier index moved with it:

| | Parent | This build |
|---|---|---|
| Tier → TF (entry, ATR, exit cloud, rejection candle) | `tfs[lvl + 1]` | `tfs[lvl]` |
| Cloud bias pair | TF `lvl` and TF `lvl + 1` | TF `lvl - 1` and TF `lvl` (the M1 tier has nothing below it, so only the M1 cloud is checked) |
| Tighter BE / full chandelier | `lvl >= 3` (H1, H4) | `lvl >= 4` (H1, H4 — same two tiers) |
| `ENUM_H1_BIAS_TIER` | `0` M5 … `3` H1 | `0` M1, `1` M5, `2` M15, `3` M30, `4` H1 |

`InpH1BiasMaxTier` still defaults to `H1TIER_M30`, which is now the value
`3` rather than `2` — **a `.set` file from the parent build will not carry
over correctly**, because the same stored number means a different tier.

The M1 tier gets its own risk row, half of M5 in each regime — `InpRiskPctM1`
0.5% (tier 1), `InpRiskPctM1_T2` 0.25%, `InpRiskPctM1_T3` 0.05% — sized like
every other tier against ATR(M1) × `InpRiskATRMult`. Half of M5 is a
judgement call, not a tested number: M1 is the noisiest tier and the one that
will fire most often, so it starts smaller than the tier above it.

### Exits are unchanged — each tier on its own cloud

The parent's exit rule carries over exactly: a trade is closed when price
**touches** the edge of the cloud on the tier's **own** timeframe — the M1
tier on the M1 cloud, M5 on the M5 cloud, M15 on M15, up to H4 on the H4
cloud. No wait for a candle to close inside the kumo, checked on every closed
M1 bar. An H4 trade still runs until the H4 cloud is reached; only the new M1
tier exits on the fastest kumo, because that is its own.

Two consequences for the M1 tier fall out of the entry rule rather than being
coded:

- **An M1 trade can never open already touching its exit.** Entry requires M1
  aligned, which means price is clear of the M1 cloud in the trade's
  direction.
- **The M1 tier cannot immediately re-open after exiting.** Price touching
  the M1 cloud breaks M1's alignment, and M1 alignment is the foot of every
  chain — so same-bar churn is self-limiting. It resumes as soon as price
  clears the M1 cloud again, which on M1 can be within a few bars.

### New inputs

| Input | Default | Meaning |
|-------|---------|---------|
| `InpRiskPctM1` | `0.5` | M1 tier risk, % of equity, regime 1 (< `InpRiskTier2At`) |
| `InpRiskPctM1_T2` | `0.25` | M1 tier risk, half regime |
| `InpRiskPctM1_T3` | `0.05` | M1 tier risk, tiny regime |
| `InpH1BiasMaxTier` | `H1TIER_M30` (now `3`) | Same default tier as the parent, different stored value — see above |

### Status & caveats

- **Not compiled, not backtested here.** No F7 compile or Strategy Tester run
  is recorded in this repo for it. Compile and demo-test before it touches
  money.
- **The M1 tier fires on the loosest condition in the family** — one
  timeframe aligned, plus the M1 cloud bias and whichever bias (H4 or the H1
  stand-in) authorises it. Expect a much higher trade count than the parent
  and a much lower average hold, with commission and spread mattering
  proportionally more; `InpMaxSpreadPoints` is doing real work here.
- **BE and the chandelier trail rarely get a chance on the M1 tier.** They
  arm off ATR of the tier's own TF, and ATR(M1) thresholds sit inside the
  broker's minimum stop distance on many symbols; the M1 kumo touch will
  usually fire first.
- **Entry consolidation still applies**, so the M1 tier is superseded and
  closed the moment a larger tier aligns — it is the tier of last resort, not
  an extra position alongside the others.
- **Setting `InpRiskPctM1` to 0 does not disable the tier**, it falls back to
  `InpFixedLots` (`LevelRiskPct` → `RiskLots`), same as every other tier in
  this family. To run the parent's behaviour, run the parent.

---

## 24. Bottom-Up Stack EA — REFINED experiment (consolidation hardening)

**File:** `experimental-bottomup-stack-refined-ea.mq5`
**Forked from:** `ichimoku-h4-m1-vps-ea.mq5` (the live VPS build, magic
`20260850`), which is left untouched. The parent's executable code is
byte-for-byte the VPS build; every change below is additive and marked
`(REFINED)` in the code.
**Magic number:** `20260857` — fresh, so this experiment never adopts or
manages positions belonging to the live builds (`20260850` VPS, `20260852`
desktop) or any other fork.

### What changed (all in one build, each toggleable)

1. **Per-tier cloud exit modes** (`InpKumoCloseFrom`, default `KUMO_CLOSE_M30`):
   tiers at/above the setting (M30, H1, H4 by default) exit when the tier TF
   bar **closes** inside the cloud; M5/M15 keep the touch exit. `0` = touch
   everywhere (parent behaviour). Trend-profit experiment — lets H1/H4 runs
   survive pullbacks that only graze the kumo.
2. **Bias kijun-slope stall filter** (`InpKijunFlatGuard`, default on, with
   `InpKijunFlatBars`): the D1, H4 and H1 *bias* timeframes additionally need
   a SLOPING kijun (last two values differ) to authorise entries. Unlike the
   D1-ladder fork (section 21), the guard is NOT inside `CheckAlign` — the
   lower-TF chain/breakout triggers keep the pure price + chikou test. A
   price-aligned but kijun-stalled H4 counts as FLAT, so the H1 stand-in may
   cover the lower tiers. Consolidation experiment — dead-flat kijuns are the
   stall signature of a range.
3. **High-water-mark risk regime**: `LevelRiskPct()` now picks the tier from
   `max(current equity, peak equity)`, the peak stored in a terminal global
   variable (`EA_Refined_PeakEq_<login>`) and ratcheted once per minute. The
   regime de-risks one-way: a drawdown can never re-arm the full-risk tier
   (H4 20% / H1 10% / M30 5%). `InpResetPeakEquity` = true once re-baselines.
   Pure downside protection — in a trend the peak only ratchets up, so the
   regime path is unchanged.
4. **Daily loss circuit breaker** (`InpDailyLossLimitPct`, default 10%):
   once the day loses that % of its start equity (day anchor in GVs), NEW
   entries stop until the next day. Open positions are still managed and
   exited; only entries are blocked. Announced once per day via push.
5. **News blackout** (ported from the windows-laptop build): MT5 Economic
   Calendar high-impact events — flatten
   `InpNewsBlockBeforeMin` (60) before, block entries until
   `InpNewsBlockAfterMin` (5) after. Fails OPEN when the calendar is
   unavailable; the Strategy Tester has no calendar, so backtests trade as
   if no news existed.
6. **Disaster stop** (`InpDisasterStopATR`, default 4.0, 0 = off): a wide
   entry SL at 4 x ATR(level TF) attached at entry, replacing the fully
   naked entry when enabled; only ever tightens afterwards via BE/chandelier.
   Skips the SL (naked entry) if data is unavailable or the stop sits inside
   the broker minimum distance.
7. **Cloud bias gate — far-end only** (`CloudBiasOK` rewritten): the gate
   now reads ONLY the projected kumo 26 bars ahead (shift `1 - Kijun` on
   Span A / Span B) and requires the twist there alone — Span A above Span
   B for a long, below for a short. The cloud under current price is
   deliberately NOT required to agree; price + chikou vs the kumo remains
   the alignment test's job. Applies to the tier TF pair (level TF + the
   TF below it) and to the H1 stand-in cloud confirmation. Design decision
   by the owner: the future cloud is the only cloud that matters for the
   bias.

### A/B switches

- `InpKijunFlatGuard = false` restores the parent's bias tests.
- `InpKumoCloseFrom = KUMO_CLOSE_OFF` restores the touch-only exit.
- `InpDisasterStopATR = 0` restores naked entries.
- `InpDailyLossLimitPct = 0` disables the daily breaker.
- `InpNewsFilterEnabled = false` disables the news blackout.
- The far-end-only cloud gate cannot be switched off in this build (it is
  the owner's design decision); the parent's near+far twist is the
  baseline to A/B against.
- The HWM regime cannot be switched off (it is the point of the build);
  `InpResetPeakEquity` re-baselines it.

### Status & caveats

- **Not compiled, not backtested here.** No F7 compile or Strategy Tester
  run is recorded in this repo. Compile and test before this goes near an
  account.
- **The stack still runs** — one position per level per symbol, so a full
  H4+H1+M30+M15+M5 stack can be open at once (tier 1 = 37% of equity at
  risk on one symbol). This is the parent's actual behaviour; the parent's
  header claimed one position per symbol, which this build's header
  corrects. No per-symbol total-risk cap was added — not requested.
- **The daily breaker and HWM use terminal global variables**: in the
  Strategy Tester they persist per test run; on live accounts they survive
  restarts and recompiles. If a backtest run carries over a peak from a
  previous run, reset via `InpResetPeakEquity` or clear the terminal GVs.
- **KUMO_CLOSE on M30+ changes the exit lag structure**: the exit now waits
  for a tier-TF close, so an M30 trade can ride a pullback up to the M30
  bar close. Expect fewer, larger exits on the upper tiers; A/B against
  `KUMO_CLOSE_OFF` on both the 2026 trend window and a range window.

---

## 25. Bottom-Up Stack EA — new kumo-breakout definition (M1..D1), M30 bias, tenkan-close exits

**File:** `experimental-bottomup-stack-m30-bias-ea-third-most-profitable.mq5`
**Rank:** third most profitable build in the family so far (user report,
2026-08-20) — behind the m1-strict and m1m5-strict cloud-bias builds
(1st and 2nd, sections 26 and 27)
**Forked from:** `ichimoku-h4-m1-vps-ea.mq5` (the live VPS build, magic
`20260850`), which is left untouched
**Magic number:** `20260855` — fresh, so this experiment never adopts or
manages positions belonging to the live builds (`20260850` VPS, `20260852`
desktop) or any other fork

Two changes to the promoted build; everything else is byte-for-byte the
parent's.

1. **New kumo-breakout definition, all timeframes M1..D1 (fundamental).**
   The per-TF test behind the entry chains (`CheckAlign`, on M1/M5/M15/
   M30/H1/H4), the H4 and H1 biases (they call the same test), the D1
   filter (`DailyAlign`) and the M30 gate now defines a valid kumo
   breakout as exactly:
   - **price** beyond the kumo — the last closed bar's close above the
     cloud's upper edge (bullish) / below the lower edge (bearish),
   - **chikou** beyond the kumo — the chikou span (that same close
     plotted Kijun bars back) beyond the cloud at its own position,
   - **the twist** — tenkan > kijun (bullish) / tenkan < kijun
     (bearish) on the last closed bar.
   The old per-line conditions are gone: price no longer has to sit above
   tenkan and kijun individually, and the chikou no longer has to clear
   the prior high/low or the tenkan/kijun at its shift. One definition
   everywhere, from the M1 foot of the chain to the D1 filter.

2. **The M30 bias — a last-resort stand-in.** The parent's bias stack is
   untouched: H4 is the primary bias for every tier, and the H1 stand-in
   covers the tiers at or below `InpH1BiasMaxTier` when H4 is flat. The
   M30 bias adds a third rung below H1: when there is **no H4 bias and no
   H1 bias** (H4 flat and H1 flat), the **M5 and M15 tiers only** may
   still open provided M30 shows the valid kumo breakout of change 1
   (`M30BreakoutOK` is now just `CheckAlign(IDX_M30) == dir` — the M30
   gate inherited the new definition, twist included). The M30 bias never
   stands in against an aligned H4 or an aligned H1, and never opens the
   M30/H1/H4 tiers — only the m1-m5 and m1-m5-15 chains.

3. **Tenkan-close exits for M30-authorised trades.** A trade opened under
   the M30 bias closes when a **candle CLOSES BEYOND** the highest
   timeframe's **tenkan sen** — not on a mere touch: the M5 tier exits on
   the last closed M5 candle closing below the M5 tenkan (long) or above
   it (short), the M15 tier on the M15 candle doing the same. Strict
   inequalities, no wait beyond the tier-TF candle close, checked every
   closed M1 bar so the exit fires within a minute of the close.
   Parent-authorised trades (H4/H1) keep the parent's kumo-touch exit
   unchanged. The position comment carries the exit mode so it survives a
   restart: M30-bias trades get a "T" suffix ("Exp Buy M5T"), parent
   trades keep the plain comment ("Exp Buy M5"), and
   `SyncStateFromPositions` restores the mode on restart.

### New inputs

| Input | Default | Meaning |
|-------|---------|---------|
| `InpM30Bias` | `true` | When H4 and H1 are both flat, the M5/M15 tiers may open on M30's valid kumo breakout (price + chikou beyond kumo + tenkan > kijun); these trades exit on the highest-TF tenkan sen instead of the cloud |

All other inputs are the parent's, unchanged — **`.set` files from the
parent load cleanly**; only `InpM30Bias` is added (defaults to true, so a
parent `.set` behaves as the new build with the M30 fallback enabled).

### Status & caveats

- **Not compiled, not backtested here.** No F7 compile or Strategy Tester
  run is recorded in this repo. Compile and demo-test before it touches
  money.
- **The new breakout definition changes EVERYTHING, not just M30.** Entry
  chains and the H4/H1 biases are stricter on the twist (a flat or
  counter-twisted tenkan/kijun blocks a breakout even with price and
  chikou beyond the kumo) but looser on the lines (price/chikou no longer
  need to clear tenkan and kijun individually). The net effect on trade
  count is unknown until backtested — that is the experiment.
- **The M30 bias only fires when the higher biases are silent** — H4 flat
  and H1 flat. That is the point: it is a last-resort directional gate
  for the two smallest chains, not an override. An aligned H4 (or H1)
  always takes precedence and the M30 path is skipped.
- **Tenkan-close exits are still faster than cloud exits.** Entry
  requires price clear of the kumo on the tier TF, but the tenkan is a
  fast line — an M30-bias trade can be closed by a pullback that closes
  beyond the tenkan while the cloud exit would have ridden it through.
  That is the experiment: tighter exits against the M30 breakout
  direction, requiring a full tier-TF candle close (not just a touch) so
  brief wicks through the tenkan do not stop the trade.
- **Only M30-authorised trades exit on the tenkan.** H4/H1-authorised
  trades on the same levels keep the parent's kumo exit — the exit mode
  is fixed at entry and carried in the position comment ("T" suffix).

## 26. Bottom-Up Stack EA — M1-strict cloud bias (M1 current+future, M5+ future only)

> **PROMOTED 2026-08-20** — this build is now the code behind the main VPS
> and desktop EAs at the repo root (magics `20260858` / `20260860`); the
> file here is the experimental reference.

**File:** `experimental-bottomup-stack-m1-strict-cloud-bias-ea-most-profitable.mq5`
**Forked from:** `ichimoku-h4-m1-vps-ea.mq5` (the live VPS build, magic
`20260850`), which is left untouched
**Magic number:** `20260858` — carried over from the cloud-gate fork it
supersedes (earlier iterations are documented below), so positions those
versions already opened keep being managed. It never touches positions of
the retired builds (`20260850` VPS, `20260852` desktop) or any other fork

This is the **third iteration** of the cloud-bias experiment. The first
iteration (far-end-only check on every timeframe) traded much better than
the parent; the second (strict M1+M5 gate on the M5 tier only, M15+
cloud-free) was built to choke off the flood of small M5-tier trades. This
iteration reconciles both: the gate applies to **every tier again** (tier
TF + the TF directly below it, exactly like the parent and the first
iteration), with a **per-timeframe rule**:

> **User report (2026-08-20): most profitable version of the EA so far in
> all iterations** — hence the `-most-profitable` suffix on the file name.
> Backtest result reported by the user on Jan–Aug 2026 data: **$100 → $14000**.

- **M1 — the full parent check.** **Both** the current cloud (last closed
  bar) **and** the future cloud (far end, bar `Kijun` ahead) must be
  twisted the trade's way (Span A > Span B for a long, Span A < Span B
  for a short). M1 only appears as the TF below the M5 tier, so this is
  the strictness that keeps the smallest tier in check.
- **M5 and above — future-only.** The **current** cloud may be any value,
  bullish or bearish; only the **future** cloud must be in the trade's
  direction. Applied to M5, M15, M30, H1 and H4 wherever the gate touches
  them — the early-breakout behaviour of the well-performing first
  iteration.

So per tier: the **M5 tier** needs M1 current+future and M5 future; the
**M15 tier** needs M5 future and M15 future; **M30** needs M15 future and
M30 future; **H1** needs M30 future and H1 future; **H4** needs H1 future
and H4 future. `InpCloudBiasEnabled` (default `true`) still switches the
whole gate; `false` opens everything cloud-free.

The H1 stand-in bias keeps its optional cloud confirmation
(`InpH1BiasCloudCheck`, default `true`) — the same **future-only** check
on the H1 kumo (`CloudBiasFarOK`), now naturally consistent with the M5+
rule. Turn the input off to drop it.

### New inputs

None. All inputs are the parent's, unchanged — **`.set` files from the
parent load cleanly.**

### Status & caveats

- **Not compiled, not backtested here.** No F7 compile or Strategy Tester
  run is recorded in this repo. Compile and demo-test before it touches
  money.
- **M1 strictness is the only small-tier brake.** The M5 tier is gated by
  the full M1 check (current+future) plus the M5 future cloud. M1 clouds
  twist often, so this is a mild brake compared with iteration 2 — "to
  start off" per the user, with more strictness (e.g. M5 current too)
  available as a follow-up if M5-tier trades still over-fire.
- **M15+ tiers are back to future-only, not free.** The gate applies to
  every tier again; an M15+ entry needs the future clouds of its two TFs
  in the trade's direction — the exact behaviour of the first iteration
  the user reported as performing much better.
- **Magic `20260858` shared with the superseded forks** — deliberate, so
  open positions from the earlier iterations keep being managed after the
  file swap. Do not run two of these files on the same account at once.
- If the test proves out, promote the change into the VPS and desktop
  builds together (per AGENTS.md the two production files must stay in
  step).

---

### Earlier iterations (superseded 2026-08-20)

**Iteration 2 — M1/M5 cloud gate.** File
`experimental-bottomup-stack-m1m5-cloud-gate-ea.mq5` (replaced by
`experimental-bottomup-stack-m1-strict-cloud-bias-ea-most-profitable.mq5` above; magic
`20260858` carried over). The gate applied **only** to the M5 tier, where
M1 and M5 both needed the full parent check (current AND future twisted
the trade's way); the M15 tier and above were **completely cloud-free**.
Built to prevent small M5-tier trades; superseded by the M1-strict rule
above before the user tested it further.

**Iteration 1 — future-cloud bias.** File
`experimental-bottomup-stack-future-cloud-bias-ea.mq5` (replaced by
iteration 2; magic `20260858` carried over). `CloudBiasOK` checked
**only** the far end of the future-cloud window (Span A/Span B at shift
`1 - Kijun`) on every timeframe: the immediate cloud at the last closed
bar may be anything — same direction as the future cloud or the opposite.
The parent required the cloud twisted the trade's way at **both** the
last closed bar and the far end, which effectively waited for the kumo
twist to cover the whole future window before an early breakout could
enter.

User feedback on iteration 1: **"performs much better"**, but too many
small M5-tier trades — which motivated the later iterations. Its relaxed
far-only check is exactly what the current build applies to every M5+
timeframe (`CloudBiasFarOK`).

## 27. Bottom-Up Stack EA — M1/M5-strict cloud bias (M5 joins the full check)

**File:** `experimental-bottomup-stack-m1m5-strict-cloud-bias-ea-second-most-profitable.mq5`
**Forked from:** `experimental-bottomup-stack-m1-strict-cloud-bias-ea-most-profitable.mq5`
(the third-iteration fork, magic `20260858`), which is left untouched —
it stays in the repo as the most-profitable benchmark
**Magic number:** `20260858` — carried over again, so positions opened by
the earlier forks keep being managed when this file is swapped in. It
never touches positions of the live builds (`20260850` VPS, `20260852`
desktop); do not run it and the most-profitable file on the same account
at once

> **User report (2026-08-20): second most profitable version of the EA
> so far** — hence the `-second-most-profitable` suffix on the file name,
> runner-up to the m1-strict most-profitable build ($100 → $14000 on
> Jan–Aug 2026 data).

Fourth iteration of the cloud-bias experiment. The user reported the
third iteration (M1 strict, M5+ future-only) as **the most profitable so
far — $100 → $14000 on Jan–Aug 2026 data** — and asked to extend the same
full condition to M5 as well, with M15 upward unchanged.

**The per-TF rule is now:**

- **M1 and M5 — the full parent check.** **Both** the current cloud (last
  closed bar) **and** the future cloud (far end, bar `Kijun` ahead) must
  be twisted the trade's way (Span A > Span B for a long, Span A < Span B
  for a short).
- **M15 and above — future-only (unchanged).** The current cloud may be
  any value, bullish or bearish; only the future cloud must be in the
  trade's direction.

The gate applies to every tier (tier TF + the TF directly below it),
judged per-TF via the new `CloudBiasTFOK()` helper (`IDX_M15` marks the
cut: `tfIdx >= IDX_M15` → future-only, else full check). So per tier:

| Tier | Cloud requirements |
|------|--------------------|
| M5   | M1 current+future **+** M5 current+future |
| M15  | M5 current+future **+** M15 future |
| M30  | M15 future + M30 future |
| H1   | M30 future + H1 future |
| H4   | H1 future + H4 future |

Note the consequence: because the gate also checks the TF directly below
a tier, the **M15 tier now needs the M5 cloud fully twisted** (current +
future) — the M15 *timeframe's own* condition is unchanged, but M15-tier
entries got stricter via their M5-below component. M30/H1/H4 are
untouched.

The H1 stand-in bias keeps its optional future-only cloud confirmation
(`InpH1BiasCloudCheck`, default `true`) — H1 is M15+, so it falls under
the unchanged M15+ rule. Turn the input off to drop it.

### New inputs

None. All inputs are the parent's, unchanged — **`.set` files from the
parent load cleanly.**

### Status & caveats

- **Not compiled, not backtested here.** No F7 compile or Strategy Tester
  run is recorded in this repo. Compile and demo-test before it touches
  money.
- **The experiment: does M5 strictness beat the most-profitable build?**
  This version trades fewer, higher-quality entries on the M5 and M15
  tiers (both now need the M5 cloud fully twisted). The M5 tier needs
  M1+M5 both current and future — the strictest small-tier gate of any
  iteration. Whether the fewer trades outweigh the lost early entries is
  the test; the third iteration is the benchmark at $100 → $14000.
- **M15-tier entries are also affected** (via the M5-below check), M30+
  exactly as the third iteration. If the M15 tier should keep the relaxed
  M5 check, say so and the tier can be excluded from the M5 strictness.
- **Magic `20260858` shared with the whole fork lineage** — deliberate, so
  open positions keep being managed across file swaps. Do not run two of
  these files on the same account at once.
- If the test proves out, promote the change into the VPS and desktop
  builds together (per AGENTS.md the two production files must stay in
  step).

## 28. Bottom-Up Stack EA — M1/M5/M15-strict cloud bias (M15 joins the full check)

**File:** `experimental-bottomup-stack-m1m5m15-strict-cloud-bias-ea.mq5`
**Forked from:**
`experimental-bottomup-stack-m1m5-strict-cloud-bias-ea-second-most-profitable.mq5`
(fourth iteration, magic `20260858`), which is left untouched — it stays
in the repo as the second-most-profitable build; the m1-strict build
remains the most-profitable benchmark ($100 → $14000 on Jan–Aug 2026
data, user report)
**Magic number:** `20260858` — carried over again, so positions opened by
the earlier forks keep being managed when this file is swapped in. It
never touches positions of the live builds (`20260850` VPS, `20260852`
desktop); do not run two of the lineage files on the same account at once

Fifth iteration of the cloud-bias experiment. The user reported the
fourth iteration (M1+M5 strict, M15+ future-only) as **the second most
profitable so far** and asked to extend the same full condition to M15
as well, with M30 upward unchanged.

**The per-TF rule is now:**

- **M1, M5 and M15 — the full parent check.** **Both** the current cloud
  (last closed bar) **and** the future cloud (far end, bar `Kijun` ahead)
  must be twisted the trade's way (Span A > Span B for a long, Span A <
  Span B for a short).
- **M30 and above — future-only (unchanged).** The current cloud may be
  any value, bullish or bearish; only the future cloud must be in the
  trade's direction.

The gate applies to every tier (tier TF + the TF directly below it),
judged per-TF via `CloudBiasTFOK()` (the cut moved from `IDX_M15` to
`IDX_M30`: `tfIdx >= IDX_M30` → future-only, else full check). So per
tier:

| Tier | Cloud requirements |
|------|--------------------|
| M5   | M1 current+future **+** M5 current+future |
| M15  | M5 current+future **+** M15 current+future |
| M30  | M15 current+future **+** M30 future |
| H1   | M30 future + H1 future |
| H4   | H1 future + H4 future |

Note the consequence: because the gate also checks the TF directly below
a tier, the **M30 tier now needs the M15 cloud fully twisted** (current +
future) — the M30 *timeframe's own* condition is unchanged, but M30-tier
entries got stricter via their M15-below component. H1/H4 are untouched.

The H1 stand-in bias keeps its optional future-only cloud confirmation
(`InpH1BiasCloudCheck`, default `true`) — H1 is M30+, so it falls under
the unchanged M30+ rule. Turn the input off to drop it.

### New inputs

None. All inputs are the parent's, unchanged — **`.set` files from the
parent load cleanly.**

### Status & caveats

- **Not compiled, not backtested here.** No F7 compile or Strategy Tester
  run is recorded in this repo. Compile and demo-test before it touches
  money.
- **The experiment: does M15 strictness beat the second-most-profitable
  build?** This version trades fewer, higher-quality entries on the M5,
  M15 and M30 tiers (all three now involve the full M15 check). Whether
  the fewer trades outweigh the lost early entries is the test; the
  benchmarks are the third iteration ($100 → $14000) and the fourth
  (second most profitable).
- **M30-tier entries are also affected** (via the M15-below check), H1/H4
  exactly as the fourth iteration. If the M30 tier should keep the
  relaxed M15 check, say so and the tier can be excluded from the M15
  strictness.
- **Magic `20260858` shared with the whole fork lineage** — deliberate, so
  open positions keep being managed across file swaps. Do not run two of
  these files on the same account at once.

---

## 29. Bottom-Up Stack EA — M1/M5/M15/M30-strict cloud bias (M30 joins the full check)

**File:** `experimental-bottomup-stack-m1m5m15m30-strict-cloud-bias-ea.mq5`
**Forked from:** `experimental-bottomup-stack-m30-bias-ea-third-most-
profitable.mq5` (section 25 — the M30-bias build ranked third most
profitable, magic `20260855`), which is left untouched
**Magic number:** `20260859` — fresh, so this build never adopts or manages
positions belonging to any other file (the strict-lineage forks share
`20260858`; the parent runs `20260855`)

Sixth iteration of the cloud-bias experiment, and the first one built on
top of the third-most-profitable M30-bias build rather than the live VPS
build — so it inherits, unchanged, the new kumo-breakout definition
(price + chikou beyond the kumo + tenkan/kijun twist on every timeframe
M1..D1), the M30 last-resort bias (only when H4 and H1 are both flat; only
the m1-m5 and m1-m5-15 chains open under it) and the tenkan-close exits
for M30-authorised trades.

The experimental change extends the strict cloud-bias rule from M15 to
**M30**: the cloud-bias gate now waits for **BOTH cloud positions to
agree** on every timeframe from M1 to M30 — the Span A/B twist must hold
at the current bar (last closed bar) AND at the far end of the future
cloud (Kijun bars ahead). For H1 and H4 it just looks at the **future
cloud** — the far-end twist only; their current cloud may be any value.
The H1 stand-in's optional cloud confirmation (`InpH1BiasCloudCheck`)
follows the same rule (H1 → future only).

Per-tier cloud requirements (`LevelCloudBiasOK` via `CloudBiasTFOK`):

| Tier | Cloud requirements |
|------|--------------------|
| M5   | M1 current+future **+** M5 current+future |
| M15  | M5 current+future **+** M15 current+future |
| M30  | M15 current+future **+** M30 current+future |
| H1   | M30 current+future + H1 future |
| H4   | H1 future + H4 future |

Note the consequence: because the gate also checks the TF directly below
a tier, the **H1 tier now needs the M30 cloud fully twisted** (current +
future) — M30-tier entries already got this via their own check; H1-tier
entries now do too. H4 is untouched (future only for both H1 and H4).

### New inputs

None — all inputs are the parent build's, unchanged. **`.set` files from
the third-most-profitable parent load cleanly.**

### Status & caveats

- **Not compiled, not backtested here.** No F7 compile or Strategy Tester
  run is recorded in this repo. Compile and demo-test before it touches
  money.
- **The experiment: does M30 strictness beat the third-most-profitable
  build?** The M5, M15 and M30 tiers all now require both cloud positions
  to agree; only H1/H4 keep the future-only rule. Whether fewer,
  higher-quality entries beat the parent is the test.
- **The M30 bias path is fully strict** — M30-bias entries are M5/M15
  tiers, whose cloud pairs (M1/M5 and M5/M15) are all current+future.
- **Magic `20260859` is fresh and unique** — safe to run alongside the
  strict lineage (`20260858`), the third-most-profitable parent
  (`20260855`) and the live builds (`20260850`/`20260852`).
- If the test proves out, promote the change into the VPS and desktop
  builds together (per AGENTS.md the two production files must stay in
  step).

---

## 30. Bottom-Up Stack EA — STANDARD-ACCOUNT build ($100 start)

**File:** `experimental-bottomup-stack-standard-account-v2-ea.mq5`
(renamed from `...-m1m5m15-cloud-ea.mq5` once the M15 cloud rule was
reverted — the name no longer described the build)
**Forked from:** the LIVE VPS build `ichimoku-h4-m1-vps-ea.mq5` (magic
`20260858`, the M1-strict cloud-bias build), which is untouched, as is the
desktop twin. This is the first standard-account fork taken from the
current live logic; the earlier one (section 22, magic `20260854`) forked
the retired H1-bias parent and does **not** carry the cloud-bias rule.
**Magic number:** `20260862` — fresh, so a standard-account instance never
adopts or manages positions belonging to the live VPS build (`20260858`),
the desktop twin (`20260860`) or the earlier standard-account fork
(`20260854`).

The live strategy re-scaled for a **standard (full-size) account funded
with about $100**, replacing the XM Ultra Low **Micro** account it runs on
today. **The entry logic is the live build's, unchanged.** Only money
management, the affordability gate and the account-level breakers differ.

### Why a standard account changes everything

On a **micro** gold symbol one lot is 10 oz, so the 0.01 minimum is 0.1 oz
and moves about **$0.10** per $1 of gold. On a **standard** gold symbol one
lot is 100 oz: the same 0.01 minimum is 1 oz and moves about **$1.00** per
$1 of gold — **ten times the exposure for the identical number in the
volume box**, and the smallest trade the broker accepts.

The parent's sizing ends with `MathMax(lotMin, lots)`, so any risk-correct
size below 0.01 is silently rounded **up**. Below roughly $10k of equity
that is *every* trade: the real exposure is set by the broker's lot floor,
not by the configured percentage, and the risk table becomes decoration.

### Iteration 1 — and why it produced 3 trades in 8 months

The first draft (backtested by the user, 2026-08-21) added a 4% per-trade
ceiling, a 1.2 × ATR hard stop, an M1+M5+M15 strict cloud gate, a 35-point
spread ceiling, a 60-minute post-loss cooldown and 10%/30% breakers. **An
8-month run opened three trades.** Three causes, in order of size:

**1. A blocked tier vetoed the whole symbol — the dominant cause, and a
genuine bug.** `ChainAligned()` is nested: the M30 tier requires
M1+M5+M15+M30 to agree. So **whenever a high tier is aligned, every tier
below it is aligned too, by construction.** The entry scan picked the
*highest* aligned tier, sized it once, and did:

```
double lots = SizedLots(s, topTier);
if(lots <= 0) continue;        // skips the ENTIRE symbol
```

At $100 the high tiers are unaffordable nearly always. So every time the
market trended hard enough to align M15/M30/H1, the EA selected that tier,
found it unaffordable, and **opened nothing** — while an affordable M5
entry sat right there, aligned. It could only trade the narrow case where
M1+M5 agreed and M15 did *not*. **The strongest setups were exactly the
ones discarded.**

**2. The shipped defaults did not match this file's own header.** An edit
that widened the stop aborted before writing the input block: the header
documented 2.0 × ATR and a 5% ceiling while the actual inputs were
`InpStopLossATR = 1.2` and `InpMaxRiskPerTradePct = 4.0`. The backtest ran
a tighter build than the documentation described.

**3. The ceiling sat near the floor.** On standard gold 0.01 lot ≈ $1 per
$1 of gold, so a trade's minimum possible risk *is* the reference distance
in dollars. At 4% of $100 = $4 with a 1.2 × ATR stop, the M5 tier only
cleared when ATR(M5) ≤ $3.33 — roughly half the session — and every other
tier was permanently blocked.

### Iteration 2 — what it does now

**The fix (not a tuning change): a tier that cannot be sized loses its
turn and the scan walks DOWN to the next one**, instead of vetoing the
symbol. `SizedLots()` moved inside the tier scan, its result carried out in
`topLots`. No risk rule is relaxed — whatever finally opens has passed the
same ceiling. As equity grows the bigger tiers become affordable and take
over through the normal supersede path. This alone should move the trade
count by orders of magnitude.

**Tuning, per the user's choices (2026-08-21):**

| Input | Iteration 1 | Now | Why |
|-------|-------------|-----|-----|
| `InpUseHardStop` | `true` | **`false`** | Keeps the parent's let-it-run edge intact |
| `InpStopLossATR` | 1.2 | **2.0** | Matches the parent's own reference distance; sizing basis |
| `InpMaxRiskPerTradePct` | 4% | **12%** | The lot floor forces 4–12% at $100; 4% sat below it |
| `InpStrictCloudUpTo` | `_M15` | **`_M1`** | Reverts to the live build's proven rule |
| `InpMaxSpreadPoints` | 35 | **60** | The live build's value |
| `InpLossCooldownMin` | 60 | **0** | Off; the churn risk it guarded is stop-driven, and the stop is off |
| `InpDailyLossLimitPct` | 10% | **20%** | At 4–12% per trade, 10% was one losing trade per day |
| `InpMaxDrawdownPct` | 30% | **45%** | 30% was ~4 losses to a permanent halt |

### What this does at $100

Gold on a standard symbol: 0.01 lot ≈ $1 of P/L per $1 of gold, so the
minimum lot's risk in dollars is simply the reference distance in dollars.
With `InpStopLossATR` = 2.0 and the 12% ceiling ($12 at $100):

| Tier | Typical ATR | Ref distance | 0.01 lot risks | Tradable at $100? |
|------|-------------|--------------|----------------|-------------------|
| M5   | $2–4   | $4–8   | $4–8   | **yes** (4–8%) |
| M15  | $4–6   | $8–12  | $8–12  | **usually** (8–12%) |
| M30  | $6–9   | $12–18 | $12–18 | borderline; unlocks ~$150 |
| H1   | ~$11   | ~$22   | ~$22   | no; unlocks ~$190 |
| H4   | ~$28   | ~$56   | ~$56   | no; unlocks ~$470 |

Those ATRs are illustrative. The EA prints the **live** table on the first
M1 bar, and the journal's `entry skipped — min lot ... would risk ...`
lines carry the exact figures for any tier that is blocked.

**The risk percentages are not the binding constraint at this size.**
Below roughly $300 (M5) to $1200 (H4) every trade is 0.01 lot and what
governs risk is `InpMaxRiskPerTradePct` and the tier's ATR. Tune that
input, not the risk table, while the account is small.

### Status & caveats

- **Not compiled, not backtested here.** The only recorded run is the
  user's 8-month test of iteration 1 (3 trades). Compile and re-test.
- **`InpUseHardStop = false` means the ceiling bounds POSITION SIZE, not
  loss size.** With no stop attached the reference distance is a sizing
  basis nothing enforces: a trade can lose more than 12% if price runs past
  it, the kumo exit is only evaluated on closed M1 bars, and a gap or news
  spike between bars is unbounded — $25 of gold is $25 at 0.01 standard
  lot. The 45% drawdown halt is the only floor under that. Set
  `InpUseHardStop = true` to make the ceiling a genuine loss cap.
- **12% per trade is large in absolute terms** and is a floor imposed by
  the broker's minimum lot, not a preference. There is no setting that
  makes a $100 standard gold account risk 2% per trade — the smallest
  tradable position is what it is. The honest alternatives are more
  starting equity, a smaller-contract instrument, or accepting this.
- **Pre-existing in the live build, not introduced here:** the entry scan
  skips a tier that already holds a position and keeps scanning *down*, so
  a lower tier can open while a higher one is still running — the "at most
  one position per symbol" claim in the parent's header is not enforced in
  code. Left as the parent has it rather than silently changed, but it
  matters more here, where two concurrent minimum-lot positions on a $100
  account can be 20%+ of equity at once. Worth a decision.
- **`Symbols` defaults to `"GOLD#"`, not `"GOLDm#"`.** Confirm the exact
  standard-account symbol in Market Watch.
- **The 45% drawdown breaker does not reset itself** — deliberate. Clear it
  with one init at `InpResetBreakers = true`, or set `InpMaxDrawdownPct`
  to 0.
- **Circuit-breaker globals are per-terminal, not per-account.** Run one
  instance per terminal; use `InpResetBreakers` after moving accounts or
  making a deposit.
- **`.set` files from the parent will not load** — `InpRiskATRMult` is
  gone, `InpFixedLots` changed meaning, and the ceiling, breaker and
  strict-cloud inputs are new.
- **Micro-account instances must not run this file, and vice versa.** The
  magic numbers differ deliberately so the two never manage each other's
  positions.

---

## 31. H4-H1 and D1-H4 swing alignment builds

**Files:**
- `experimental-h4-h1-align-ea.mq5` — H4 anchor, H1 management (Magic `20260817`)
- `experimental-d1-h4-align-ea.mq5` — the same stack one scale up, D1 → H4 (Magic `20260816`)

Top-down alignment on a swing scale: only two timeframes have to agree, so
the trade count is a fraction of the full M1 stack's and each position is
held for days rather than hours. `experimental-h4-h1-align-ea.mq5` is the
baseline the [Ignition EA](#10-h4-h1-ignition-ea-equivalence-aware-compressionbreakout)
(section 10) is measured against — running the two side by side isolates
exactly what the ignition entry engine adds.

The D1-H4 fork changes nothing but the two timeframes and the magic number.
Its reason for existing is the equivalence argument in
[section 11](#11-h4-m1-alignment-filter-experiments-timeframe-pruning): D1
and H4 are not an exact 2× pair, so neither slot is redundant, and the D1
kijun and cloud edges are levels other participants actually trade.

Both are symbol-agnostic — the earlier per-symbol US30 / Silver / BTCUSD
tunings were removed in favour of passing any symbol through `Symbols`.

### Status & caveats

- Far fewer trades than anything else in the repo. Judge them over a year of
  data, not a month.
- The swing scale makes the M15-based ATR stop of the parent builds
  meaningless; both use their own timeframe's ATR.
- Neither has been forward-tested.

---

## 32. Bottom-Up Stack EA — hardening forks of the "very profitable" snapshot

**Files:**
- `experimental-bottomup-stack-ea-very-profitable-windows-laptop.mq5` (Magic `20260850` ⚠️)
- `experimental-bottomup-stack-ea-very-profitable-windows-laptop-minimal.mq5` (Magic `20260852`)
- `experimental-bottomup-stack-ea-very-profitable-windows-laptop-overextension-protection.mq5` (Magic `20260851` ⚠️)
- `experimental-bottomup-stack-office-pc-v2.mq5` (Magic `20260849`)

Four attempts to make the aggressive "very profitable" snapshot
(section 19, magic `20260848`) survivable without giving up the runners that
made it profitable. They are worth reading as a set, because the answer they
converged on is *less* filtering, not more.

| Build | What it adds | Verdict |
|---|---|---|
| **windows-laptop** | Multi-level positions restored (a running H4 no longer blocks the lower tiers), a 4 × ATR disaster stop, and a 30-minute per-tier re-entry cooldown | Fewer trades, lower profit factor than the snapshot |
| **overextension-protection** | The windows-laptop build plus an H4 pullback guard: a turtle-soup sweep check (price runs the recent swing and closes back inside) and a lower-timeframe rejection-candle check, applied to **every** tier | Worse still — the guard cut the entries during stretched moves that produced the biggest winners |
| **minimal** | Written *because* of those two results. Keeps the snapshot's exact trading logic and adds only structural fixes: one position per symbol enforced in both directions, a 4 × ATR disaster stop that can only tighten, and a per-tick kumo-touch exit | The one to A/B against the snapshot |
| **office-pc-v2** | A money-management layer rather than an entry filter: a real SL at entry (`ATR × InpRiskATRMult`), a hard per-trade risk ceiling (`InpMaxRiskPct`, 2%), risk percentages cut to ~1.8% at H4 instead of 20%, equity tiers relative to *starting* equity, drawdown-aware sizing, and a daily-loss circuit breaker | The conservative end of the family |

The lesson the `minimal` build's own header records: **the edge is in trend
continuation.** Entries during stretched moves are where the runners come
from, so an overextension gate that blocks them removes more profit than
drawdown it saves.

⚠️ `windows-laptop` shares magic `20260850` with the H1-bias build
(section 20), and `overextension-protection` shares `20260851` with the
D1-ladder build (section 21). Do not run either pair on one account.

### Status & caveats

- Backtested, not forward-tested, and only on gold.
- `office-pc-v2` supersedes an earlier `experimental-bottomup-stack-office-pc.mq5`
  that was never more than a truncated placeholder; it was deleted from the
  repo rather than left to look like a build.
- The disaster-stop distances here (4 × ATR) predate the production
  robustness pack (section 36), which settled on 8 × ATR.

---

## 33. Bottom-Up Stack EA — intrabar alignment variant

**File:** `experimental-bottomup-stack-ea-very-profitable-intrabar.mq5`
**Magic number:** `20260853`

The "very profitable" snapshot with exactly one change: on **M30, H1, H4 and
D1** the price + chikou alignment is evaluated against the **forming**
candle — current price, tenkan, kijun, cloud and chikou all update intrabar,
sampled once per newly closed M1 bar. M1, M5 and M15 are untouched and still
wait for their candle to close.

The point is latency. A slow timeframe that turns in the first hour of an H4
candle would otherwise not be recognised until the candle closes, by which
time the move it signalled has often already run.

**The fakeout guard is what makes it usable.** A first pass with pure
intrabar evaluation traded blips: live price wicking through the kijun or the
cloud opened positions that the eventual close contradicted. With
`InpIntrabarConfirmClose = true` (the default) the forming candle must
**agree with the last closed candle** of that timeframe, so an intrabar read
can only ever confirm a committed direction, never invent one. Setting it to
`false` restores the blip-prone behaviour.

Everything else — the bottom-up stack, the cloud bias gate, the H4 + D1
bias, kumo-touch exits, break-even, chandelier, the three risk regimes and
entry consolidation — is byte-for-byte the snapshot.

### Status & caveats

- The variable it isolates is clean, which makes it a good A/B, but the
  sampling is still once a minute — this is not a tick-level build.
- Intrabar reads make Strategy Tester results sensitive to the modelling
  mode. Compare against the snapshot under the *same* mode, ideally real
  ticks.
- Untested on anything but gold.

---

## 34. Bottom-Up Stack EA — news blackout

**File:** `experimental-bottomup-stack-news-blackout-vps-ea.mq5`
**Magic number:** `20260854` ⚠️

A fork of the live VPS build that flattens and stands aside around
high-impact releases, using the terminal's **built-in MQL5 Economic
Calendar** — no `WebRequest`, no DLL, no scraping, nothing to keep updated.

- High-impact ("red folder") events on the symbol's own currencies. `GOLDm#`
  picks up USD automatically through its profit currency; add more with
  `InpNewsCurrencies`.
- Open positions on the affected symbol are closed `InpNewsBlockBeforeMin`
  minutes before the release, and no entry is taken until
  `InpNewsBlockAfterMin` minutes after it.
- Medium-impact (orange) events are optional via `InpNewsIncludeMedium`.
- It **fails open**: if the calendar cannot be read, one warning is logged
  and trading continues normally rather than freezing the EA.
- VPS style is preserved — `Print` + `SendNotification`, no `Alert()` popups.

⚠️ It shares magic `20260854` with the standard-account build (section 22).
Do not run both on one account.

### Status & caveats

- **The calendar is empty in the Strategy Tester**, so a backtest of this
  build trades exactly like its parent. The blackout can only be evaluated
  forward, on a demo account. This is the single most important caveat here:
  a backtest cannot tell you whether the filter helps.
- Section 13 is the same idea applied to the top-down H4-M1 build; the
  rationale and the implementation notes there apply.
- Flattening before news is a deliberate choice to accept a known small cost
  (exiting trades that would have survived) against an unknown large one
  (slippage through a stop during a release).

---

## 35. Bottom-Up Stack EA — BTCUSD# test fork

**File:** `experimental-bottomup-stack-m1-strict-cloud-bias-btcusd-ea.mq5`
**Magic number:** `20260861`

The live VPS logic re-tuned for crypto testing. Five changes, all of them
about the instrument rather than the strategy:

1. `Symbols` preset to `BTCUSD#`.
2. **Spread gate disabled** (`InpMaxSpreadPoints = 0`). The 60-point cap
   tuned for `GOLDm#` blocked *every* BTCUSD# entry — a 2-digit BTC spread is
   100+ points.
3. **M1, M5 and M15 all use the full cloud-bias check** (current *and*
   future cloud must agree), where the parent applies the full rule to M1
   only.
4. `InpBECoverPoints` raised 15 → **300** so the break-even stop clears the
   much wider BTC spread instead of sitting inside it.
5. Fresh magic `20260861`, so it can never touch the live build's positions.

### Status & caveats

- **A test fork, not a build.** It exists to find out whether the stack
  transfers to crypto at all; delete it when that question is answered.
- Points 2 and 4 are the two places where a gold-tuned build silently breaks
  on another instrument. Any future symbol fork should start by checking
  exactly those.
- 24/7 markets change what the D1 and H4 biases mean — there is no weekend
  gap and no session structure. Treat the bias results with suspicion.

---

## 36. Bottom-Up Stack EA — robustness pack *(promoted to the main builds)*

**File:** `experimental-bottomup-stack-m1-strict-cloud-bias-robustness-vps-ea.mq5`
**Magic number:** `20260863`

**Promoted 2026-08-23.** Both main builds now carry this pack verbatim; the
pre-pack versions are archived as the `-archived20260823` pair. The file
stays here as the reference copy.

Five hardening changes (review recommendations R2–R6). **No trading logic
changed** — every one of them is about what happens when the broker, the
link or the machine misbehaves.

| | Change | The failure it closes |
|---|---|---|
| **R2** | **Unknown-position guard.** A position carrying the EA's magic whose comment no longer names a tier is logged once per ticket and blocks new entries on that symbol until it is gone | Brokers rewrite or truncate order comments on partial fills and server events. Such a position was invisible to the EA: orphaned from break-even, the trail and the cloud exit, while the EA cheerfully opened duplicates behind it |
| **R3** | **Disaster stop.** Every entry carries a hard SL at `ATR(tier TF) × InpDisasterATRMult` (default 8); a missing stop self-heals in `ManageLevelProtection()` | The build was stopless by design, relying on a kumo-touch exit checked once per M1 bar. A gap, a dead VPS or a broken link had nothing bounding the loss |
| **R4** | **Peak rebuild.** After a restart mid-trade the chandelier references are rebuilt from tier-timeframe history since the position's open time | They used to collapse to the open price, leaving the trail far looser after a restart than before it — silently, at the worst possible moment |
| **R5** | **Order robustness.** `SetTypeFillingBySymbol()` before every order, and the margin cap commits at most `InpMarginUsePct` % of free margin (default 80) | CTrade's FOK default is rejected outright by IOC-only brokers; committing 100% of free margin left nothing against an adverse move |
| **R6** | **Twin rule.** The desktop build carries the identical pack | The two builds drifting apart — see [AGENTS.md](../AGENTS.md) |

**R1 was deliberately not implemented** (user decision): a supersede-invariant
guard that would abort a new entry while an existing higher-tier position
survived its close attempt.

### Status & caveats

- The disaster stop is a **backstop, not a risk budget**. Sizing is measured
  against 2 × ATR while the stop sits at 8 × ATR, so a trade that runs to it
  loses roughly four times the nominal risk percentage. That is the accepted
  bargain: a bounded tail in exchange for never stopping out a trade the
  kumo exit would have managed.
- R2 is conservative on purpose — one unidentifiable position freezes new
  entries for the whole symbol. If that fires often, the cause is the
  broker's comment handling and should be investigated, not tuned around.
- `InpDisasterStopEnabled = false` reproduces the pre-pack behaviour exactly,
  which is the clean A/B.

---

## 37. Bottom-Up Stack EA — market profile layer

**File:** `experimental-bottomup-stack-market-profile-vps-ea.mq5`
**Magic number:** `20260864`

The newest and largest experiment: a fork of the live VPS build (M1-strict
cloud bias + the robustness pack) with a **TPO market profile** measured on
M30 driving the entries.

### The profile engine

Rebuilt on every new M30 bar. Each bar distributes one TPO across the price
buckets its `[low, high]` range covers, weighted by coverage.

- **POC** — the bucket holding the most TPOs, i.e. fair value.
- **Value area** — the tightest range around the POC holding
  `InpMPValuePct` % of all TPOs; `VAH` is its top, `VAL` its bottom.
- **Bucket height** — fixed points via `InpMPBucketPoints`, or adaptive
  `ATR(M30) / 10` when it is `0`, clamped so a profile always spans 8–2000
  buckets.
- **Window** (`InpMPProfileType`) — `0` ROLLING, the last `InpMPBars` M30
  bars (default 48 = one day); `1` SESSIONS, the current session only (Tokyo
  from 00:00, London from 10:00, New York from 16:00 server time, matching
  the MT5 market profile indicator).
- **Daily POC key levels** — the last `InpMPDays` (default 8) *completed*
  days. Peak-prominence analysis can yield up to three significant areas per
  day (multi-distribution days); trend days yield none. Dead days are
  skipped, levels are backfilled at startup, finalised at each server-day
  rollover, and journaled when price crosses one.
- **Shape read** — every completed day is classified `[N]` normal, `[2D]`
  double distribution, `[TU]`/`[TD]` trend up/down.
- **Session stacking** — the last 8 completed sessions. Consecutive value
  areas piling up in one direction (Tokyo flat, London higher, New York
  higher) mean a one-directional auction.

### Entry modes (`InpMPEntryMode`)

| | Mode | Rule |
|---|---|---|
| 0 | OFF | Profile measured and journaled only — the EA trades exactly like its parent |
| 1 | POC side | Longs at/above the POC, shorts at/below — trade with fair value |
| 2 | VA breakout | Longs above VAH, shorts below VAL — expansion |
| 3 | VA reject | The last M30 bar traded beyond a value-area edge and closed back inside |
| 4 | Daily POC | Trade with the primary POC of the most recent day that had a significant one |
| 5 | Stack | Consecutive sessions stacking — enter with the auction on a pullback into the last session's value area |
| 6 | Old POC | The last closed bar touched an old daily POC and closed back on the near side — the level rejected price |
| **7** | **AUTO** *(default)* | Per-bar dispatch, in priority order, with no stale regimes |

**AUTO** is where the work went. When a stack is live
(≥ `InpMPStackMin` sessions), the auction is one-directional and *only*
with-stack trades are allowed: a pullback into the last stacked session's
value area, a quality-filtered extension beyond it, or the rejection of a
fresh old daily POC. With no stack it falls through **MAGNET** (price within
`InpMPAutoNearATR` × ATR(M30) of a fresh daily POC → trade its rejection) →
**BREAKOUT** (price left the value area → trade the expansion, but only while
not overextended and not against the multi-day shape read) → **BALANCE**
(price inside value → fade the edges, filtered to the shape read) →
**DAILY** (fallback while the profile builds). The active environment is
journaled whenever it changes.

### Strategy aim — ride trends, cut losses

- **Ride:** stack and breakout continuations enter *with* the auction, the
  chandelier trail locks profit behind the peak, and the kumo-touch exit
  lets a trend run to its cloud. Keep `InpMPExitVA` and `InpMPExitOldPOC`
  **off** to ride — they are take-profits that cap winners at value and key
  levels, which is right for magnet and balance trades and wrong for trend
  rides.
- **Cut:** every entry carries a stop at `InpDisasterATRMult × ATR`
  (default **2** here, against the live build's 8 — so the risked percentage
  is what is actually at stake), break-even and the trail take over once
  green, `InpCutTimeHours` (default 0 = off) closes a trade that is still
  not green after N hours, and `InpMPShapeBias` (off by default) blocks
  entries against the multi-day shape read.

### Status & caveats

- **Not deployed.** The production VPS file is untouched; magic `20260864`
  shares positions with nothing.
- **The largest surface area of any experiment here** — the profile engine,
  seven entry modes and the AUTO dispatcher are all new code on top of an
  already large build. Most of it has never been exercised in a backtest.
- **AUTO is a dispatcher, not a strategy.** It picks one of four regimes per
  bar; a result that looks good may be one regime carrying three that lose.
  Run modes 1–6 individually before reading anything into mode 7.
- **The 2 × ATR stop is a real change of character**, not just a tighter
  number. The parent's 8 × ATR stop almost never fires; this one will, and
  it will sometimes cut trades the kumo exit would have recovered.
- Session start times are **server time** and are hard defaults
  (`InpMPTokyoStart` / `InpMPLondonStart` / `InpMPNYStart`). Check them
  against your broker's server offset before reading any session result.

---

## 38. Bottom-Up Stack EA — kihon suchi time gate + PO3 level gate + M2 rung

**File:** `experimental-bottomup-stack-kihon-po3-ea.mq5`
**Magic number:** `20260865`

A fork of the live VPS build (M1-strict cloud bias + the robustness pack)
that adds **two gates in front of and behind the structure gate that was
already there**, plus an optional **M2 rung** inside that structure gate. The
parent asked one question before opening a trade — does Ichimoku point a
direction? This build asks three, cheapest first, and any one of them can
veto:

| | Gate | Question | Source |
|---|---|---|---|
| 1 | **TIME** | Is a kihon suchi turn due, within ±2? | `experiments/po3-levels.mq5` |
| 2 | **STRUCTURE** | Does Ichimoku point a direction? | the parent, plus the optional M2 rung |
| 3 | **PRICE** | Is there a PO3 level worth acting on, and room to it? | the PO3 nest |

Gate 1 is market-wide — it is read once per symbol per minute and does not
depend on the tier — so it is the first veto and the alignment work below it
is skipped entirely on the minutes it fails. Gates 2 and 3 are per-tier.

### Gate 1 — the kihon suchi time gate

The Ichimoku basic time numbers, counted in candles from a calendar anchor:
`9, 17, 26` simple and `33, 42, 51, 65, 76, 129, 172, 226, 257` compound.

Counting is **inclusive at both ends** — the candle you start from is candle
1 — which is the whole of the arithmetic: two 17-spans laid end to end do not
make 34, because the last candle of the first span *is* the first candle of
the second, so `17 + 17 - 1 = 33`. Every compound number chains simple spans
that share their turning candle. **26 is the exception**: it does not come out
of that rule (three chained 9s give 25), it is a calendar given — a month of
trading days under the six-day week Japan kept when this was written — and the
rule builds on it.

**The ±2 range** (`InpTimeTol`, default 2) is the point of the gate. A kihon
number is where a move is *due* to change character, not the instant it must,
so the gate measures the signed distance from the count to the **nearest**
number and accepts it either side. Nearest rather than next, because a turn
that was due at 26 is not cancelled by the candle after it — a count two
candles *past* 26 is as much "around 26" as one two candles short. The sign
reads the way the chart does: negative is still short of the number, positive
is just past it.

Because the tolerance is in **candles of that timeframe**, the window scales
itself — ±2 on H4 is ±8 hours, on M15 it is ±30 minutes — and no extra
"sticky" state is needed. The window *is* the tolerance.

**One rule, and it is hardcoded: the daily H1 setup.** Count H1 candles from
the **day** open and open the gate when that count is within `InpTimeTol` of
**9 or of 17**. With `InpTimeTol = 2` that is H1 candles 7–11 and 15–19 of the
daily count: 10 of a day's ~23–24 candles, roughly 40% of the session.
`InpTimeTol = 0` takes only candles 9 and 17 exactly.

**9 and 17 are the reason, and 26 is the trap.** A trading day delivers
~23–24 H1 candles, so 9 and 17 are the only kihon numbers it can reach — 26
needs a longer day than there is. But a nearest-number test does not care that
a number is out of reach; it only measures distance, and 26 sits two candles
past candle 24. So a `{9, 17, 26}` series (which is what "the simple numbers"
would give) reports **"26, offset +2" on the last candle of the day** and opens
the gate on a number the count never reached and never could. The tolerance
that makes the gate useful for 9 and 17 is exactly what makes it fire there.
Measured on a 24-candle day:

| series | candles where the gate opens |
|---|---|
| `{9, 17, 26}` | 7–11, 15–19, **and 24** |
| `{9, 17}` | 7–11 and 15–19 |

So the pair is hardcoded rather than taken as a flag on the shared series.

**There is no ladder any more.** The gate began as a list of `TF:ANCHOR` rungs
judged N-of-M — `H4:W,H1:W,M30:W,M15:W,M2:D` at 2-of-5, then narrowed to a
single H1 rung — which was the right shape while the rungs were being chosen.
The choice has been made, so the ladder string, its parser, the rung arrays,
the N-of-M count and the clamp that guarded it are all gone, along with the
anchor enum, the month/year calendar builder and the multi-anchor selector.
Gate 1 is now one function with one input besides its on/off switch.

That removal also took out gate 1's cost. Each rung meant an anchor lookup and
a `Bars()` window per symbol **per M1 bar** — the heaviest thing gate 1 did,
and the cost that dominated a backtest. One fixed rule is a single window. The
multi-rung version is preserved in **commit `c220059`** if rungs are ever
wanted back.

An unknown count (history still loading, or no D1 bar yet) is **not** a pass.
The gate cannot be evaluated, and an unevaluable filter blocks rather than
waves the trade through — the same stance the cloud gate takes on unreadable
buffers. It clears itself as soon as the history lands.

The day open comes from the **D1 bar itself** rather than from the calendar, so
it follows the broker's own day boundary: on a broker rolling at 00:00 server
that is midnight, on a New York close broker it is not, and the bar knows
which. The counting convention and its arithmetic are ported **verbatim** from
`po3-levels.mq5`, so the EA and the chart cannot disagree about where a count
stands.

Only what this gate needs was carried over from the indicator. The full
twelve-number series, its compound/simple split and the general nearest-number
scan live in `po3-levels.mq5`, which is where they are actually read.

### The M2 rung in the structure stack

M2 joins the alignment stack between M1 and M5 as a **step in the chain, not a
tradable tier** (`InpUseM2`, default on). With it on, the M5 tier needs
M1 + M2 + M5 aligned instead of M1 + M5, and every higher tier inherits M2
because the chain grows through it on the way up. It also joins the cloud gate
beside the M5 tier's existing M1 check.

There is deliberately **no M2 tier**: no risk row, no ATR handle, no exit of
its own, and the level → timeframe mapping is unchanged (levels are still
M5…H4). The stack array simply grows a step, and every level-to-timeframe
lookup now goes through `TfIdxOfLevel()` rather than spelling `+1` at each
site — M2's arrival is exactly the kind of change that leaves one of those
sites behind.

**M1 stays the only timeframe that must fully agree.** M2 is checked *beside*
it, never instead of it, because loosening the rule this build is named for
would be a silent change of character. Whether M2 itself takes the full
current+future check or the M5+ future-only rule is `InpM2CloudFull`
(default: full, since a 2-minute bar is close in character to M1).

**A broker without M2 is not a failure.** M2 is optional and skips itself
rather than blocking: a symbol that refuses an M2 handle at init, or that has
no M2 bars yet, drops the rung with one journal note and runs its chain as
M1 + M5 and up. That matters because `CheckAlign` returns 0 on unreadable
data — an M2 rung *enforced* without an M2 feed would fail every chain check
and stop every entry on the symbol, leaving the EA silent with nothing in the
journal to say why. The rung re-joins automatically if the history arrives.

`InpUseM2 = false` reproduces the parent build exactly, so the two settings
are a clean A/B.

### Gate 3 — the PO3 level gate

`po3-levels.mq5` draws levels at `m × 3ⁿ` and, when several grids land on the
same price, lets the **highest** power own it — *"the higher the power,
stronger the level"*. That rule has a closed form, which is what makes it
cheap enough to run on every entry:

```
strength(R) = 3 ^ v3(R)          v3(R) = how many times R divides by 3
```

Gold at 4374 divides by 3 seven times, so it is a 2187 level — the same answer
the indicator reaches by drawing every ticked grid and letting the strongest
win, and the same label it writes on the line. The EA therefore names levels
exactly as the chart does. The formula was checked against a reproduction of
the indicator's own merge: **222 level assignments, no disagreements.**

Two consequences the gate uses:

1. The levels of power ≥ k are exactly the **multiples of 3^k**, so "the next
   level worth considering" is the next multiple — one division, no grid
   walking. (The next-multiple arithmetic was also checked against the parent
   PO3 build's `PO3NextLevel()`: identical on every case tried.)
2. Its **actual** power may be higher than k — a multiple of 243 that is also
   a multiple of 729 *is* a 729 level — so the EA resolves and journals the
   real power, capped at `InpPO3MaxPower` to match the indicator's top grid.

Gate 3 is a **take profit and a room filter, and nothing else** — it does not
fade levels or trade their breakouts. Structure supplies the direction; PO3
supplies the exit and the veto.

- **ROOM.** Distance to the next level is measured in units of the same
  reference risk the sizing uses — `ATR(tier TF) × InpRiskATRMult` — so "room"
  means room in units of what the trade is actually risking, not in points.
  Closer than `InpPO3MinRR` and price is trading *into* a level: the entry is
  skipped (`InpPO3RoomFilter`, on by default).
- **TARGET.** Inside the band `[InpPO3MinRR, InpPO3MaxRR]` the level becomes
  the trade's take profit, placed `InpPO3BufferATR × ATR` **in front** of it
  so the fill happens before the level can reject price.
- **RUNNER.** Beyond `InpPO3MaxRR` the level is too far to be a target, so the
  trade opens with no TP and is left to the parent's exits (kumo touch, BE,
  chandelier).

A TP the broker would reject (inside its minimum stop distance, or on the
wrong side of entry once the buffer is applied) degrades to a runner rather
than failing the entry — the same way the disaster stop degrades. An
unevaluable gate (ATR not readable) **blocks**, taking the same stance the
cloud gate takes on unreadable buffers.

### Why the level power is per tier

This is the one part of the design that is not obvious, and getting it wrong
disables the upper half of the stack.

The band is measured in each tier's own ATR, and those differ by about an
order of magnitude across the stack — on gold `ATR(M5)` is a couple of dollars
and `ATR(H4)` a few dozen. A single global power cannot serve both ends. With
`ATR` scaled as `sqrt(TF)` from an assumed `ATR(M5)` of `$2.00`, simulating
the share of price positions where the room filter reads "no room":

| Global power 3 (step 27) | M5 | M15 | M30 | H1 | H4 |
|---|---|---|---|---|---|
| **blocked** | 22% | 38% | 54% | **77%** | **100%** |

The H4 tier would never trade again and H1 nearly never. So `InpPO3Power`
takes one power per tier (M5, M15, M30, H1, H4); a single number applies to
every tier. The default `"3,3,4,4,5"` gives, on the same illustration:

| tier | ref risk | step | no room / target / runner |
|---|---|---|---|
| M5 | 4.00 | 27 | 22% / 78% / 0% |
| M15 | 6.93 | 27 | 38% / 62% / 0% |
| M30 | 9.80 | 81 | 18% / 79% / 3% |
| H1 | 13.86 | 81 | 26% / 74% / 0% |
| H4 | 27.71 | 243 | 17% / 74% / 9% |

Those ATRs are an **illustration, not a measurement** — the point is the shape,
not the numbers. The startup read-out prints the step, the next level and the
rr each tier actually sees at the current price, so the powers should be set
from that output rather than from this table.

### Deliberately not implemented — the reaction

A kihon time landing on a strong PO3 level is where a move often **reverses**
and sometimes carries on, and an earlier draft of this file carried fade and
break-and-hold entries for exactly that. They were dropped on the user's
instruction to start simple, and should not be added back without being asked.

Two things are worth reading first, because they say the two outcomes are not
symmetric:

- **§7 measured the analogous fade and it won 0/13.** Fading a breakout back
  to the H4 Kijun — even conditioned on high ADX or a large extension — lost
  every time, while the *same* level-touch entered **with** the trend won
  **61.6%** against 26.5% for the opposite close.
- **§1 already implements the rejection as a directional veto.** `PO3Bias()`
  detects price acting off a major PO3 level and allows only trades *away*
  from it. That is the family's existing answer, and it restricts entries
  rather than generating them.

### Verification performed

There is no MQL5 compiler on this machine, so the build was verified
statically and the numbers were verified independently:

- **Fork integrity.** All 29 parent functions compared after comment and
  whitespace normalisation: **19 identical**, 0 removed. Of the 10 that differ,
  5 change only by the `TfIdxOfLevel()` index remap and nothing else
  (`CloseLevelPositions`, `ExitLevel`, `LevelComment`, `ManageLevelProtection`,
  `SyncStateFromPositions`), and the other 5 are the ones that must change for
  the gates and the M2 rung (`ChainAligned`, `LevelCloudBiasOK`, `OnInit`,
  `OnTick`, `OpenLevel`). Every function was token-audited to confirm no
  change beyond the index remap and the M2/gate logic.
- **M2-off equivalence.** `ChainAligned` and `LevelCloudBiasOK` were *proved*
  against the parent symbolically, not eyeballed: with `InpUseM2=false` the
  chain checks exactly the same set of timeframes for all five tiers
  (M5; M5+M15; …; M5…H4) and the cloud gate checks exactly the same
  timeframes with the same strictness (M5 tier: M5 future + M1 full; every
  other tier: its own TF future + the TF below future). With M2 on, the M5
  tier gains M2 beside M1 and the higher tiers are byte-for-byte unchanged in
  the cloud gate.
- **Index arithmetic.** Every level → timeframe mapping checked against the
  parent: level *l* now resolves through `TfIdxOfLevel(l)` = `tfs[l+2]`, which
  is the same timeframe the parent reached with `tfs[l+1]` for all five levels.
  No raw `+1` index expressions remain.
- **Kihon port.** `KihonOffset`, `KihonCount`, `KihonAnchor` and
  `KihonPeriodOpen` diffed against `po3-levels.mq5`: identical. The number
  series and `KIHON_SIMPLE` / `KIHON_COUNT` / `KIHON_SPAN_CAP` match.
- **PO3 strength.** `3^v3(R)` against a reproduction of the indicator's
  merge rule: 222 assignments, no disagreements.
- **Next-level arithmetic.** Against the parent PO3 build's `PO3NextLevel()`
  on 126 price/step/direction cases: no differences.
- **Structure.** Brace, paren and bracket balance; all 14 `PrintFormat` /
  `StringFormat` calls audited for specifier-versus-argument count.

### Status & caveats

- **Not deployed, and not compiled.** No MQL5 toolchain was available, so this
  build has never been through MetaEditor. Expect to fix compile errors on
  first load, then backtest on demo before reading anything into a result.
- **The production VPS file is untouched** — magic `20260865` shares positions
  with nothing, and specifically not with the live build's `20260858`, so this
  can run beside production without either managing the other's trades.
- **Gate 1 is now a single fixed rule, so its correctness is a question about
  the rule, not about configuration.** Daily H1, candles 9 and 17, ±2. There is
  no ladder to mistype and no N-of-M to get wrong; what remains to check is
  whether the rule is *worth having*, which is what the run is for.
- **The daily H1 gate is open roughly 40% of the session** (10 of ~23–24
  candles) at the default `InpTimeTol = 2`. That is a wide window by design —
  it is a tolerance around a turn that is *due*, not a precise trigger — but it
  is worth knowing before reading a marginal result as evidence the time filter
  works. `InpTimeTol = 0` takes only candles 9 and 17 exactly, for a much
  tighter test, and the two settings bracket the useful range.
- **Test weight.** Gate 1 is a single `Bars()` window per symbol per M1 bar,
  down from five when the ladder was present. If a backtest is still slow the
  other two levers are `InpUseM2=false`, which removes the extra M2 alignment
  leg, and `InpPO3Enabled=false`, which removes gate 3 without touching the
  structure gate.
- **M2 is on by default and does change the default behaviour.** With
  `InpUseM2=true` the M5 tier needs one more timeframe to agree than the
  parent did, so fewer entries — which is the point, but it means a result
  cannot be compared against the parent without turning the rung off first.
  Check the journal's per-symbol M2 line at startup: if a symbol reports the
  rung UNAVAILABLE, that symbol is silently running the parent's chain and an
  A/B across symbols would not be comparing like with like.
- **M2 is the thinnest data in the stack.** A 2-minute bar is close to the
  spread on a retail gold feed, and its ATR, its cloud and its kihon count are
  all built from far fewer ticks than the M5 rung beside them. Treat an M2
  agreement as a timing confirmation, not as evidence of structure.
- **`InpPO3Power` needs setting from the read-out before any result means
  anything.** The defaults are scaled to gold's ATR by tier as an illustration;
  on another instrument, or another volatility regime, they will put the gate
  in the wrong place — too fine and every entry is blocked, too coarse and
  every trade is a runner.
- **The TP changes the character of the trade.** The parent's winners run to
  the kumo edge or the chandelier; a PO3 take profit caps them at a level.
  That is the intended experiment, but a lower average win with a higher win
  rate is the expected shape, not a bug — and `InpPO3TpEnabled=false` isolates
  the room filter from the target to tell the two effects apart.

---

## 39. M1+M2 / M1+M2+M5 — fixed 90/120 targets and a session window

**File:** `experimental-m1-m2-fixed-tp-ea.mq5`
**Magic number:** `20260866`

A minimal fork that keeps the parent's alignment test and throws away almost
everything else. Two questions only: does **M1+M2** align, and does **M1+M2+M5**
align. The first fires the **M2 tier**, the second the **M5 tier**. Nothing
above M5 is read, and no directional gate sits on top — no cloud bias, no H4
bias, no H1 stand-in, no D1 filter. The chain is the whole entry condition, in
both directions.

The second change is the exit. The deployed build has **no profit target at
all**: it exits when price touches the tier's kumo edge and protects the trade
with a break-even stop and a chandelier trail. This build replaces that with two
fixed levels, one position, and nothing else:

| Level | Distance | Where it lives |
|---|---|---|
| SL | 90 pips | On the order at entry, hard |
| TP | 120 pips | On the order at entry |

Both ride on the order, so the **broker** closes the trade — the EA never
trails, never scales out, never moves a stop and has no break-even layer. A
trade is opened and it either stops out at 90 or targets out at 120; there is no
intermediate state to manage. The only defensive work left in the EA is
re-attaching a stop that has gone missing, because an unstopped position is
unbounded and the 90-pip stop is the entire risk definition of the build.

Because the stop is a fixed 90 pips rather than an ATR multiple, the money at
risk on a stop-out is *exactly* the configured percentage — there is no
ATR approximation to drift against the actual stop.

### One position at a time

A tier opens only when it is flat, and the entry scan runs **highest tier
first**, so when both chains align on the same minute only the M5 tier opens.
Any M2 trade still running is closed into it as a supersede. The account
therefore never holds more than one position per symbol, and never two.

### Pips on a gold feed

"1 pip" is `InpPipPoints` × the symbol's point, default **10**. On a feed
quoted to 2 decimals that makes one pip 0.10 of price, so the user's anchors
hold exactly: `4000.00 → 4012.00` is 120 pips and `4000.00 → 4009.00` is 90.
On a 3-decimal gold feed the same 120-pip move is 12000 points, so
`InpPipPoints` must be **100**. The EA prints `1 pip = <x> price units` and
the two resolved distances at startup so a wrong setting is visible in the
journal before it costs anything, and it refuses to start on a non-positive
value.

### The session filter

Entries are allowed only while the **daily H1 count** sits in one of two
windows — **7–11** and **15–19**, both inclusive, counted from the day open
with the candle in progress counted as its own candle. Those two windows are
the ±2 tolerance around kihon suchi **9** and **17**, the only two counts a
~23–24 candle trading day can reach (see §38 for why 26 is deliberately not in
the set); on a 24-candle day they cover ten candles, about 40% of the session.

The day open is read from the D1 bar itself (`iTime(sym, PERIOD_D1, 0)`) rather
than from a fixed hour, so a broker that rolls on a different clock, and the
weekend gap, need no special case. The count uses `Bars()` over the window
`[day open, now]` — the same method as §38, chosen because a bar *before* the
anchor is simply not in the window, which keeps candle 1 on the correct side of
the open where `iBarShift` with nearest-earlier rounding would put it on last
night's close and shift every mark by one.

The filter gates **entries only**. An open trade keeps running and can still
reach its stop or target outside the windows, which is exactly right here:
because both levels live on the order, a trade opened at candle 10 is the
broker's to close and does not need the window to stay open. A chain that
aligned while the window was shut is logged once every 15 minutes rather than
silently dropped, so suppressed signals are visible in review.

An unknown or implausible count (history still loading, no D1 bar, or a count
above 30) **blocks** rather than waves the trade through — the same stance the
cloud gate takes on unreadable buffers. It clears itself as soon as the history
lands.

### M2 is a real tier here, and it is optional

Unlike §38, where M2 was a *rung* in the chain with no tier of its own, this
build makes M2 tradable: it has a risk row, its own exit and its own comment
(`Exp Buy M2`). That is the point of the experiment — a 2-minute chain is the
fastest entry the alignment test can produce.

Some brokers do not serve a 2-minute feed. M2 is therefore **skipped rather
than enforced**: a symbol that refuses an M2 handle at init, or that has no M2
bars yet, drops the M2 tier with one journal line per symbol and runs the M5
chain as M1+M2+M5 only. This matters because `CheckAlign` returns 0 on
unreadable data — a rung enforced without data would block every entry on the
symbol and the EA would go silent with nothing in the journal to say why.

### Risk ladder

Sizing is a fixed % of actual equity measured against the **full 90-pip stop**,
so the money at risk is exact rather than ATR-approximated, in the parent's
three de-risking regimes:

| Equity | M2 tier | M5 tier |
|---|---|---|
| < `InpRiskTier2At` ($7,000) | 0.5% | 2.0% |
| $7,000 – `InpRiskTier3At` ($13,000) | 0.25% | 1.0% |
| ≥ $13,000 | 0.1% | 0.5% |

M5 is the higher-conviction chain — it needs M2 to agree as well — so it
carries four times the M2 risk. **The ladder is a judgement call, not a tested
result.** It is the first thing to change, and the two tiers can be equalised
by setting the four M5 values to the M2 values.

### What it deliberately does not have

Not hardened, and not for the VPS without more work: no robustness pack, no
disaster stop, no kumo-touch exit, no rejection exit, no chandelier trail, no
bias gates, no unknown-position guard and no margin cap. It exists to answer
one question — does the M1+M2 / M1+M2+M5 chain carry an edge when the exit is a
fixed 90/120 target instead of a touch — and it should be read as nothing more
than that.

### Reading a result

- **A fixed target changes the character of the trade.** The parent's winners
  run to the kumo edge; here every winner is capped at 120 pips and every loser
  is cut at 90. A lower average win with a higher win rate is the expected
  shape, not a bug — and with no break-even layer the win rate has to carry the
  edge on its own, since a trade that goes 100 pips into profit and reverses
  gives all of it back.
- **The M2 tier is the thinnest data in the build.** A 2-minute bar on a retail
  gold feed is close to the spread, so an M2 entry can be a spread artifact.
  Compare the M2 tier's results against the M5 tier's before drawing any
  conclusion from either.
- **The session filter roughly halves the trading day.** Only ~40% of a day's
  candles are eligible, so the trade count is not comparable to the parent
  without turning `InpSessionFilterEnabled` off first.
- **`InpMaxSpreadPoints` (60) and the 90-pip stop interact.** Gold's spread is
  a meaningful fraction of a 2-minute bar; a wide-spread M2 entry is much worse
  than a wide-spread M5 entry at the same 90-pip stop.
- **One position per symbol, always.** A tier opens only when flat and the scan
  runs highest-first, so when both chains align on the same minute only the M5
  tier opens and any running M2 trade is closed into it. The two tiers cannot
  both be long or short at the same time, so their results are not additive.
- **Restart recovery is exact here.** Both levels are on the position at fixed
  distances, so a mid-trade restart inverts either one to recover the entry —
  there is no partial-fill or break-even state to reconstruct, unlike the
  earlier split-target draft of this experiment.

---

## 40. Bottom-Up Stack EA — PO3 reaction veto + dealing-range zone veto

**File:** `experimental-bottomup-stack-kihon-po3-veto-ea.mq5`
**Magic number:** `20260867`

A fork of the kihon-suchi + PO3 gate experiment (§38, magic `20260865`), which
is itself a fork of the live VPS build. Gates 1–3, the M1-strict cloud bias, the
robustness pack and the M2 rung are all unchanged. What is new is **two
location vetoes** at the end of the entry chain, so an entry now answers five
questions, cheapest first:

| | Gate | Question | Source |
|---|---|---|---|
| 1 | **TIME** | Is a kihon suchi turn due, within ±2? | §38 |
| 2 | **STRUCTURE** | Does Ichimoku point a direction? | the parent |
| 3 | **PRICE** | Is there a PO3 level worth acting on, and room to it? | §38 |
| 4 | **REACTION** | Has price just been *rejected* at a major PO3 level? | **new** — §1's `PO3Bias()` ported |
| 5 | **LOCATION** | Is price on the right side of its PO3 dealing range? | **new** — §1 computed it for display only |

Gates 1, 4 and 5 are market-wide (they do not depend on the tier) and are read
once per symbol per minute; gates 2 and 3 are per-tier.

### Why a veto, and not an entry

This is the design decision the whole build rests on, and it is deliberately the
*conservative* half of the idea. The model being implemented is: a level acts as
resistance, is tested, and once broken becomes support; price approaches a
strong level, closes short of it, and reverses. That describes **two** possible
responses — trade the reaction (fade it, or trade the break-and-hold retest), or
refuse to trade *into* it. §38 recorded the first as deliberately not
implemented, on the user's instruction to start simple, and said it should not
be added back without being asked. **It is still not added back here.**

What this build adds is the second response, which is also the one §1 had
already implemented and §38 had already pointed at. The reason is §7's
measurement, quoted in §38: fading the analogous H4-Kijun breakout **won 0/13**
— even conditioned on high ADX or a large extension — while the *same*
level-touch entered **with** the trend won **61.6%** against **26.5%** for the
opposite close. The reversal and the continuation are not symmetric. So the
useful action at a level is not "trade the bounce", it is "do not be the
liquidity": a trade pushing *into* a level that has just rejected price is
refused, while trades *away* from it are still allowed. Both new gates restrict
entries; neither generates one.

### Gate 4 — the reaction veto

The level arithmetic is §38's, unchanged: a price is `raw = price ×
InpPO3Scale`, a level's strength is `3^v3(raw)`, and the levels of power ≥ k are
exactly the multiples of `3^k`. A **2187 level is a multiple of `3^7 = 2187`** in
raw space.

**Why a tag test and not a distance test.** On gold at ~4000 with `InpPO3Scale =
1` the only 2187-grade levels in view are 2187 and 4374. "Is price near a 2187
level *right now*" would therefore almost never be true, and a per-bar distance
check would be dead code. A tag-with-memory is not: the lookback extreme stays
near the level for as long as the rejection stands, so the veto covers the whole
period during which the level is doing its work.

The test, ported from §1's `PO3Bias()`:

1. scan the last `InpPO3VetoBars` (180) **closed H4** bars for the highest high
   and the lowest low;
2. round that extreme to the **nearest** multiple of `3^InpPO3VetoPower`
   (default 7 → 2187) and call it a **tag** when the extreme came within
   `InpPO3VetoTolFrac × 3^InpPO3VetoBasePower` of it;
3. for a high tag, the level is **rejecting** while the latest closed H4 close
   is still back inside it by that same tolerance. The low side is the mirror.

Three consequences worth stating, because each is a design choice rather than an
accident:

- **The tolerance comes off the BASE rung, not the level's own grade.** It is
  "how close counts as a tag" in the instrument's fine-grid terms — a fixed
  distance in price. Scaling it by the level's grade would give `0.4 × 2187 =
  875` on gold, roughly a quarter of the instrument's whole range, and every bar
  would tag every level. The base default is 4 (81 raw units), so the tag window
  is about **±32 dollars on gold**. §1 uses the same basis and the same 0.4.
- **Reclaim clears the veto by construction.** The rejection test is applied to
  the *latest closed* H4 bar on every read, so the moment price closes back
  through the level the tag simply stops being true. There is no separate
  reclaim state, and therefore no chance of one drifting out of step with the
  test that is supposed to maintain it.
- **The newer tag supersedes the older.** When both sides tag inside one
  lookback, the more recent extreme wins (series order: the lower index is the
  newer bar). That is §1's rule, kept.

**The verdict is directional.** A tagged HIGH means shorts only — no longs into
that resistance. A tagged LOW means longs only — no shorts into that support. A
lookback that tags neither leaves both directions open. This is what makes it
the asymmetry §7 measured rather than a flat block on both sides.

**It is cached on the H4 bar.** The verdict can only change when a new H4 bar
closes, so the closed H4 bar time *is* the cache key and the `CopyRates` of 180
bars runs **once per symbol per four hours**. §1 recomputes it on every M1 bar,
which §38 flagged as a cost; this build does not carry that cost. Only a
*successful* read is cached — a failure is retried on the next entry check
rather than remembered, so the gate clears itself the moment the history lands.

**An unreadable history blocks.** `CopyRates` returning nothing means the H4
series is not there yet, and the gate answers `VETO_UNKNOWN`, which blocks. That
is the stance gates 1 and 3 already take on unreadable data. Its consequence is
real and is called out under caveats: a symbol with fewer than 180 closed H4
bars cannot open a trade until it has them.

### Gate 5 — the dealing-range zone

The other half of the PO3 picture: not "is a level nearby" but "where inside its
range is price". `floor(price / step) × step` opens the range price is in and
the next rung closes it; the fraction of the way across that range is the
position. The thirds of it are the model's own reading — lower third
**discount**, middle **equilibrium**, upper **premium**.

As a gate it is the classic location rule, *buy discount and sell premium*,
written as two independent thresholds:

- a **long** is refused above `InpPO3ZoneLongMaxPct` of the range;
- a **short** is refused below `InpPO3ZoneShortMinPct`.

Both default to **50**, the equilibrium line — the loosest sensible setting: no
buying in premium, no selling in discount. Set them to **33.3 and 66.7** for the
strict three-thirds model, where only the discount third is bought, only the
premium third is sold, and the equilibrium middle is not traded at all.

The **label** in the journal is always the model's thirds, whatever the
thresholds are set to, so a journal line means one thing; the thresholds are the
gate and are free to be looser than the thirds. The range grade is
`InpPO3ZonePower` (default 5 → 243 on gold) and **not** the per-tier search
power: the zone is a property of where price is, not of which tier is asking, so
every tier reads the one range. The user's literal "9 range split into three 3s"
reading is `InpPO3ZonePower = 2` with the 33.3 / 66.7 thresholds.

The zone is read off the **bid** for both directions. The spread is a rounding
error against a range of hundreds of units, and using one price keeps the tiers'
readings comparable.

**Gate 5 is off by default**, so a first run measures gate 4 alone. The two are
independent and can be A/B'd separately against each other and against §38.

### Inputs

| Parameter | Default | Description |
|---|---|---|
| `InpPO3VetoEnabled` | `true` | Gate 4 (reaction veto) on/off |
| `InpPO3VetoPower` | `7` | Major level = `3^7` = **2187** |
| `InpPO3VetoBars` | `180` | Closed H4 bars scanned for the tagging extreme |
| `InpPO3VetoBasePower` | `4` | Tag tolerance is a fraction of `3^4` = 81 |
| `InpPO3VetoTolFrac` | `0.4` | ... that fraction — about ±32 dollars on gold |
| `InpPO3VetoLogSetup` | `true` | Journal the current tag state per symbol at startup |
| `InpPO3ZoneEnabled` | `false` | Gate 5 (dealing-range zone) on/off |
| `InpPO3ZonePower` | `5` | Range grade = `3^5` = 243; one range, read by every tier |
| `InpPO3ZoneLongMaxPct` | `50.0` | A long is refused **above** this % of the range |
| `InpPO3ZoneShortMinPct` | `50.0` | A short is refused **below** this % |

### Deliberately not implemented

- **Break-and-hold / retest entries** — "a level once broken becomes support" as
  a *signal*. Still not here, for the reason §38 gives: it is the entry half of
  the reaction and it has not been asked for. §7's 0/13 on the analogous fade is
  the standing argument against reading a level touch as a reason to trade.
- **Neither new gate is written into the position comment.** The comment names
  the trade's level and `SyncStateFromPositions()` parses it back; the R2 guard
  turns a comment that no longer names a level into a *blocked symbol*, so the
  comment format is load-bearing. It is left exactly as the parent had it. The
  new gates are visible in the journal instead — the startup read-out, and the
  throttled `BlockNote` line when one of them refuses a trade.

### Verification performed

There is no MQL5 compiler on this machine, so the build was verified statically
against the committed parent (§38 at `HEAD`, not the mid-edit working copy):

- **Fork integrity.** 43 functions in the parent, **none removed** in the fork.
  After comment and whitespace normalisation, **40 are identical**, **3 differ**
  (`OnInit`, `BlockNote`, `OnTick`) and **5 are new** (`PO3Px`,
  `PO3VetoReadSym`, `PO3VetoTag`, `PO3ZoneReadSym`, `PO3VetoLogSetup`).
- **The three changed functions were token-diffed.** `OnInit` has exactly two
  hunks — the gate-4 cache reset inside the per-symbol loop, and the
  `PO3VetoLogSetup()` call after `PO3LogSetup()`. `OnTick` has exactly two — the
  two symbol-wide reads beside gate 1, and the gate-4/gate-5 block inserted
  after gate 3's "room unknown" check and before the `topPo3` bookkeeping.
  `BlockNote` has one: its line no longer says "gate 3", because all three gates
  now share the one throttle.
- **Balance.** Braces 159 / 159, parentheses 903 / 903, brackets 464 / 464;
  nesting never goes negative.
- **Declaration order.** `PO3Step` is defined up in the PO3 core section, well
  above every new caller; the new enums and structs are declared before
  `OnInit`; and `PO3VetoRead` / `PO3ZoneRead` are plain data structs, returned by
  value the same way the parent already returns `PO3Read`.
- **Format strings.** All 12 `PrintFormat` calls in the fork audited for
  specifier-versus-argument count: **0 mismatches**. The two new read-out
  branches that would have used an inline string ternary were rewritten to
  assign to a local string first, matching the parent's own style.
- **Magic.** `20260867` is used by nothing else in the repo.

### Status & caveats

- **Not deployed, and not compiled.** No MQL5 toolchain was available, so this
  build has never been through MetaEditor. Expect to fix compile errors on first
  load, then backtest on demo before reading anything into a result.
- **The production VPS file is untouched**, and `20260867` shares positions with
  nothing — specifically not with the live build's `20260858`, §38's `20260865`
  or §39's `20260866`.
- **An unreadable H4 history blocks every entry on that symbol.** 180 H4 bars is
  about five weeks of trading, so a freshly added symbol is silent until it
  loads. The startup read-out prints `veto UNKNOWN` for it, and `BlockNote` says
  so once per streak rather than once a minute — but a silent symbol is the
  failure mode to watch for, and the reason the read-out exists.
- **Gate 4 defaults to the 2187 grade, which is rare on gold.** Expect very few
  blocks: at ~4000 the only 2187 multiples in view are 2187 and 4374. If the
  gate never fires, drop `InpPO3VetoPower` to `6` (729) — §1's default — and
  measure again. The two settings bracket the useful range.
- **Gate 5 is a large restriction when switched on.** Its 50/50 default refuses
  a long anywhere in the top half of a 243-unit range, so the trade count will
  move visibly. That is the point, but it means gate 5's effect should be read
  as its own A/B, not folded in with gate 4's.
- **The veto is a state, not an event.** It holds for as long as the level keeps
  rejecting price and clears when price closes back through it, so the journal
  will show long stretches of one block reason. That is the design; the reason
  string only reprints when it changes.
- **Clean A/B/C.** `InpPO3VetoEnabled = false` with `InpPO3ZoneEnabled = false`
  reproduces §38 exactly; turning on gate 4 alone isolates the reaction veto;
  both together is the full build.

---

## 41. Bottom-Up Stack EA — the tier set: a lean M5 + M15 + H1 stack

**File:** `experimental-bottomup-stack-m5-m15-h1-vps-ea.mq5`
**Forked from:** `ichimoku-h4-m1-vps-ea.mq5` (the live VPS build, magic
`20260858`), which is left untouched.
**Magic number:** `20260868` — held across all three drafts of this experiment
(the two M2 drafts and the eight-tier draft are deleted). Nothing else in the
repo uses it, so this build never adopts or manages the live build's positions
(`20260858`), the desktop twin's (`20260860`) or any fork's.

The parent trades **five** tiers — M5, M15, M30, H1, H4. This build trades
**three**, picked for separation rather than coverage:

| Tier | Chain that must align before it opens |
|---|---|
| M5 | M1 + M5 |
| M15 | M1 + M5 + M15 |
| H1 | M1 + M5 + M15 + H1 |

Plus **H4 as a bias, not a tier**: `tfs[]` still carries H4 and the H4 bias
filter still requires it aligned with the trade before any entry (the H1
stand-in covers M5 and M15 while H4 is flat). H4 has no risk row, no ATR handle,
no exit and no position of its own. M30 is gone entirely — neither a tier nor
read.

### Why three, and why these three

The chain is a strict **AND**, so the tier count is not a neutral choice. Every
tier added to the middle of the stack multiplies the rarity of every chain above
it while buying less and less independent information — adjacent timeframes are
highly correlated, and a rung earns its place by what it *adds*, not by existing.
Two observations drove the lean set:

1. **H4 was already doing the work.** The H4 bias runs the identical
   `CheckAlign(H4)` test an H4 *rung* would run, so for the H4 tier the rung was
   literally redundant with the bias, and for every other tier H4's direction was
   already required. Dropping H4 as a tier costs nothing in direction — it only
   removes a tradable level.
2. **M30 sat too close to its neighbours.** M15 → M30 is 2×, so an M30 rung
   largely repeated what M15 had already said, at the cost of a full extra
   condition on the H1 tier above it.

What is left is 3× then 4× spacing, which also keeps the Ichimoku horizons on
recognisable market rhythms — the periods are counts of *bars*, so 26 bars means
something different on every timeframe:

| Tier | Kijun = 26 bars | What that horizon is |
|---|---|---|
| M5 | ~2.2 h | intraday |
| M15 | 6.5 h | a session |
| H1 | 26 h | one trading day |
| (H4 — bias only) | 104 h | one trading week |

### The level space is small now, and every by-number test names its level

Three levels — **M5 = 0, M15 = 1, H1 = 2** — with `tfs[] = { M1, M5, M15, H1, H4 }`
and the parent's `lvl + 1` offset intact. Two by-number tests had to follow the
top tier as it moved from H4 to H1:

- the **D1 filter** now gates H1 (see the caveats — this is a real behaviour
  change for H1);
- the **tight break-even / full chandelier** bucket was `lvl >= 3` in the parent,
  meaning "H1 or H4". It is now `lvl >= LEV_H1`, so H1 keeps exactly the treatment
  it had and M5/M15 keep the looser spike-gated trail. Nothing moves.

One test changed shape: the H1-bias ceiling is level-relative, so
`ENUM_H1_BIAS_TIER` shrank to `{ M5 = 0, M15 = 1, H1 = 2 }` and its default moved
from M30 to **M15** — the tier below the top, which is what the parent's default
meant within its own stack. The H1 tier is deliberately excluded: the stand-in
*is* H1's direction, so letting H1 fall back on it would validate H1 against
itself.

### What the lean stack does to the trade count

Removing tiers is not symmetric with adding them, and the direction here is the
opposite of the eight-tier draft:

- **every chain gets shorter**, so every surviving tier fires more often. H1's
  chain drops from five rungs (M1 + M5 + M15 + M30 + H1) to three, and M15 loses
  M30 underneath it as well;
- **two tradable levels disappear** — M30 and H4 — so those entries are gone
  entirely. That is the cost of the change: fewer distinct setups, each firing
  more often;
- **H4's direction is not lost with the H4 tier.** The bias still requires it, so
  what disappears is H4 *entries*, never H4 *influence*.

The intended shape is a few well-spaced tiers each getting a fair share of the
bars, instead of five tiers where the top two almost never qualify and the bottom
one carries the count.

There is **no input that re-adds a tier**: the tier set *is* the level space, so
changing it is a code change. For a clean A/B against the five-tier parent, run
`ichimoku-h4-m1-vps-ea.mq5` itself on the same window.

### The cloud gate followed the tiers automatically

The parent's gate reads (a) the **tier's own timeframe** at the far end of the
future cloud and (b) the **timeframe directly below the tier**, the same way —
except where that timeframe is M1, which takes the full current+future check.
Both are index lookups (`tfs[lvl + 1]`, `tfs[lvl]`), so a shorter `tfs[]`
re-points them with no code change:

| Tier | own TF checked | "TF directly below" — what it now checks |
|---|---|---|
| M5 | M5 future | **M1 full (current + future)** |
| M15 | M15 future | M5 future |
| H1 | H1 future | **M15** future (was M30) |

M1 is still the only timeframe that must fully agree, and only for the M5 tier —
exactly the parent's rule. H4 is not referenced by the gate at all, because it is
not a tier.

### What the earlier drafts of this section established

Three tier sets have now been tried on this fork. The first two builds are
**deleted**; what they taught is kept here, because it is what motivated the lean
set:

1. **The M2 rung** (`-m2-rung-`, deleted). M2 as an extra *rung* between M1 and
   M5 could only ever filter — a rung is a timeframe that must agree, so it holds
   the entry count level or reduces it, never raises it. §38 found the same thing.
   It also needed real machinery: MT5 lists `PERIOD_M2`, but non-standard periods
   are built from the M1 series, so a symbol whose feed carries no M1 has no M2,
   and an *enforced* M2 rung would have failed every chain check in silence. The
   draft therefore had to skip the rung rather than require it.
2. **The M2 tier** (`-m2-tier-`, deleted). Making M2 tradable did add entries, but
   the earliest and thinnest ones: taken before M5 confirms, on the shallowest
   pullbacks, where a 2-minute bar sits closest to the spread.
3. **The eight-tier stack** (`-m10-m20-h2-tiers-`, deleted). M10, M20 and H2 as new
   tiers with M2 removed. This is the draft that showed the cost of the
   conjunction plainly: each added tier is also a rung above itself, so the three
   additions *tightened* every existing tier while adding three new ones, and the
   tier-1 risk rows summed to 55.5% of equity.

The lean stack is the response to (3): fewer tiers, wider spacing, and no tier
that merely repeats what its neighbour already says.

### Status & caveats

- **RESULT — user report: it does not perform as well as the live VPS build.**
  This is the only empirical datapoint the tier-set question has, and it points
  at the parent rather than at the lean set: **the five-tier stack stays the
  better tier set on the evidence so far.** The magnitude, the instrument, the
  window and whether it was a backtest or a forward test were not recorded, so
  read it as a direction rather than a measurement. It is enough to say the
  structural argument above — chain rarity, rung redundancy, the Kijun horizons
  — did not survive contact with the data, and **this build should not be
  promoted** on the strength of that argument. The obvious next test is which
  tier the performance was lost to: if it was H4's entries, H4 is the tier to
  put back first; if it was M30's, the parent's middle rung was doing more work
  than its 2x spacing suggested.
- **Not compiled, not backtested.** No MQL5 toolchain was available here. The
  fork has been statically audited — brace, paren and bracket balance; every
  level-to-timeframe index site converted; and a full `diff` against the parent
  showing only the intended changes — but it has never been through
  MetaEditor. Expect to fix compile errors on first load, then backtest on
  demo before reading anything into a result.
- **This is a fork, not a promotion.** The live build is untouched, and this
  build carries magic `20260868`, so nothing here can manage the live build's
  positions or vice versa.
- **Do not run it beside the live build on the same account and symbol.** The
  magics are distinct, which means both EAs would trade that symbol
  independently and the account's exposure would double. Use a demo account or
  a separate terminal.
- **The risk ladder is the parent's, not an invention.** M5 1%, M15 1%, H1 10% —
  the parent's own rows for those three tiers, with the M30 (5%) and H4 (20%) rows
  removed along with those tiers. The tier-1 total therefore falls from the
  parent's 37% to **12%** if all three ran at once.
- **That aggregate is still reachable.** Per §24 the "one position per symbol"
  claim is not enforced: a higher tier already running is never closed by a
  smaller signal, so all three can be open together. The R3 disaster stop sits at
  8 x ATR while sizing assumes 2 x, so the worst case on a full stack is four
  times the nominal risk.
- **H1 now carries a D1 filter the parent's H1 did not have.** The D1 gate was
  written as "the top tier" (`LEVELS - 1`), which was H4 in the parent and is H1
  here, so H1 entries additionally need the daily aligned. This is the one
  behaviour change beyond the tier count. `InpD1Filter = false` restores the
  parent's H1 exactly, and it is the first input to try if H1 trades look too
  rare.
- **Judge it on the pair, not on the count.** Shorter chains mean more entries at
  every surviving tier, but two levels are gone, so the net count could move
  either way. Compare win rate, average trade and worst drawdown against the
  parent on the same window, and read the M5/M15 entries separately from the H1
  ones — H1 is now the only tier taking the 10% row.
- **H4 is not a tier, and that is deliberate.** Its direction is still required on
  every trade through the bias, so what was given up is H4 *entries* — the rare,
  largest, longest-held ones. If forward results suggest the big swing trades were
  carrying the account, H4 is the first tier to put back.
- **One parent behaviour is inherited unchanged.** The parent's header claims
  "at most one position per symbol"; §24 shows that is not enforced — a higher
  tier already running is never closed by a smaller signal, so several tiers
  can run at once. This fork corrects the header text but deliberately does not
  change the behaviour.

---

## 42. Bottom-Up Stack EA — M2 as a tradable TIER

**File:** `experimental-bottomup-stack-kihon-po3-veto-m2tier-ea.mq5`
**Magic number:** `20260869`

A fork of §40's kihon + PO3 + veto build (`20260867`), which forks §38's
kihon + PO3 gate experiment (`20260865`), which forks the live VPS build
(`20260858`). Gates 1–5, the M1-strict cloud bias, the robustness pack and the
M2 rung are all unchanged. The one change is a **sixth tradable tier at the
bottom of the stack: M2**.

> **Not the same experiment as §41 — check which one you mean.** §41 has moved on
> twice: its M2 drafts were superseded and deleted, and
> `experimental-bottomup-stack-m5-m15-h1-vps-ea.mq5` (magic `20260868`) is now a
> **lean three-tier** fork of the **live VPS build** — M5, M15, H1, with H4 kept
> as a bias only — and it does not read M2 at all. **This** build is the one that
> keeps **M2 as a tradable tier**, on top of the kihon + PO3 + veto stack (§40's
> build), so its M2 trades must clear gates 1–5 as well. Different parents,
> different magics (`20260868` vs `20260869`) — the magics do not collide, so both
> can run side by side, but they answer different questions and their trade counts
> are not comparable. §41's own conclusion is that a lower tier is worth having
> only if it is *not* redundant with its neighbour; this build's M2 tier sits
> directly under M5, so that question applies to it too.

### What "an M2 tier" means

M2 now plays **two independent roles under two independent switches**:

| Role | Switch | Effect |
|---|---|---|
| **Rung** | `InpUseM2` (default on) | M2 is a step in the higher tiers' chains: the M5 tier needs M1 + M2 + M5, and every higher tier inherits it |
| **Tier** | `InpM2Tier` (default on) | M1 + M2 aligned opens an **M2 trade** — its own risk row, its own ATR handle, its own exits, managed by the same code as M5 |

Both are on by default, so the stack out of the box is:

```
M2 tier   <- M1 + M2
M5 tier   <- M1 + M2 + M5
M15 tier  <- M1 + M2 + M5 + M15
... and so on up to H4.
```

The two roles are genuinely independent. `InpM2Tier = false` reproduces §40
exactly (M2 as a rung only); `InpUseM2 = false` with the tier on gives M2
trading on M1 + M2 while M5 trades on M1 + M5 — a coherent build, just not the
default one.

### Why this is not just a setting

Levels are addressed by **index** (0 = the bottom of the stack), so adding a
tier at the bottom renumbered all five existing tiers:

| Level | Before (§40) | After |
|---|---|---|
| 0 | M5 | **M2** |
| 1 | M15 | M5 |
| 2 | M30 | M15 |
| 3 | H1 | M30 |
| 4 | H4 | H1 |
| 5 | — | H4 |

Every site that hardcoded a level number had to move with it. The four that
mattered, and what would have broken silently:

- **`LevelRiskPct()`** — a 6th row added and all five cases shifted. Left alone,
  every tier would have been sized with the row below it: the H4 tier would have
  risked H1's 10% instead of 20%.
- **`LevelCloudBiasOK()`** — the "this tier sits on M1, so it carries the full
  current+future check" special case was `lvl == 0`. Left alone it would have
  given the **M5** tier the M2 tier's treatment and left the M2 tier's own cloud
  unchecked. It now branches on `LVL_M2` for the new bottom and `LVL_M5` for the
  old one.
- **`ManageLevelProtection()`** — the break-even and chandelier arming
  thresholds split on `lvl >= 3`, where 3 was H1. After the shift 3 is M30, so
  the **M30 tier would have been given the H1/H4 tighter arming rule** and H1
  would have lost it.
- **`ENUM_H1_BIAS_TIER`** — the enum values *are* level indices, so the H1-bias
  ceiling moved from `{0,1,2,3}` to `{1,2,3,4}`. Left alone, the default
  `H1TIER_M30` would have allowed only up to M15 on the H1 stand-in. The M2 tier
  is deliberately not named in the enum but *is* covered by it: M2 is level 0,
  below every setting, so any mode but OFF lets the stand-in carry the M2 tier
  too — the same "lower tiers may stand in" rule read one rung further down.

Those four are the "M2's arrival is exactly the kind of change that leaves one
of those sites behind" trap §38's own comment warned about, and all four were
live. `LVL_M2`, `LVL_M5` and `LVL_H1` now name the three that mean something.

### The rung skip — the subtle one

`ChainAligned()` walks the chain from M1 upward and **skips the M2 rung when it
is inactive** (switch off, no handle, or no history yet). It returns 0 on
unreadable data, so skipping is what makes a broker without M2 non-fatal.

With M2 as the bottom tier, `TfIdxOfLevel(LVL_M2)` **is** `IDX_M2` — the M2
tier reads the very timeframe the rung skip is about. So the skip would have
applied to the M2 tier's own chain, which *is* M2, leaving it validating on
**M1 alone** and opening M2 trades on a single timeframe. The skip is now
level-aware:

```cpp
if(t == IDX_M2 && t < topIdx && !M2RungActive(s)) continue;
```

For the M2 tier `topIdx` is `IDX_M2`, so the guard cannot fire and M2 is
required. For every tier above it `topIdx` is larger and the skip behaves
exactly as it did before. A symbol with no M2 feed needs no special case:
`CheckAlign()` on an unreadable M2 returns 0, so the M2 tier simply never opens.

### Behaviour worth expecting

- **The M2 tier will usually be superseded by M5, not run alongside it.** The
  rung is on by default, so an M5 chain (M1 + M2 + M5) implies an M2
  alignment. The consolidation rule closes lower tiers when a higher one opens,
  so when both align on the same minute the M2 trade is closed into the M5
  entry. The M2 tier therefore opens mainly when **M2 aligns and M5 does not**.
  That is the expected shape, not a bug — but it means the tier's contribution
  is the trades the stack previously declined, not a doubling of the count.
- **An M2 feed is now needed for two things.** Both roles fail independently but
  for the same reason, and both remain non-fatal: a symbol without M2 loses the
  tier *and* the rung and keeps the other five tiers. The startup read-out
  prints both roles per symbol so a silent M2 tier is visible.
- **M2 is sized below M5** (0.5/0.25/0.05 against M5's 1/0.5/0.1). A 2-minute
  bar is close to the noise floor on a wide-spread feed, and a wrong M2 read
  costs the same dollars per lot as a wrong M5 read.
- **M2's PO3 power is 3, the same as M5's** (`InpPO3Power = "3,3,3,4,4,5"`), not
  2. The room filter's blocking fraction is roughly `InpPO3MinRR × refRisk /
  step`, and M2's reference risk is about 0.6 of M5's, so step 9 would read "no
  room" on about 40% of positions where step 27 reads about 14%. Over-blocking
  the thinnest tier is the worse error; the startup read-out prints what M2
  actually sees.
- **Gate 4 and gate 5 apply to the M2 tier too.** They are market-wide and
  directional, tested per tier, so the M2 tier is vetoed by the same rejection
  and zone rules as everything else. Nothing was special-cased for it.

### Inputs that changed

| Parameter | Default | Description |
|---|---|---|
| `InpM2Tier` | `true` | **New.** Let M1 + M2 open an M2 trade, with its own risk row and exits |
| `InpRiskPctM2` / `_T2` / `_T3` | `0.5` / `0.25` / `0.05` | **New.** M2's three equity-tier risk rows |
| `InpPO3Power` | `"3,3,3,4,4,5"` | Was `"3,3,4,4,5"`; M2's power added at the front (see above) |
| `InpH1BiasMaxTier` | `H1TIER_M30` | Enum values shifted to `1=M5, 2=M15, 3=M30, 4=H1` |

Everything else is unchanged from §40.

### Verification performed

No MQL5 compiler on this machine, so this is static verification against §40's
file as the parent:

- **Fork integrity.** 48 functions in the parent, **none removed**. After
  comment and whitespace normalisation **42 are identical**, **6 differ**
  (`OnInit`, `ChainAligned`, `LevelCloudBiasOK`, `LevelRiskPct`,
  `ManageLevelProtection`, `OnTick`) and **1 is new** (`M2TierActive`).
- **Every changed function token-diffed.** `ChainAligned` gains only `t < topIdx
  &&`; `LevelRiskPct` gains one `LVL_M2` case and shifts the other five case
  labels; `LevelCloudBiasOK` gains the M2 branch and changes `lvl == 0` to
  `LVL_M5`; `ManageLevelProtection` changes exactly two tokens, the two `3`s to
  `LVL_H1`; `OnTick` gains one hunk, the M2-tier guard at the top of the tier
  loop; `OnInit`'s three hunks are the M2 handle condition, the optional M2 ATR
  handle, and the two-role startup read-out.
- **A level-index sweep** for bare numbers compared against a level variable
  now finds only `lvl < 0` (a clamp in `PO3Verdict`) and `l >= 0` (a loop
  bound) — no bare level constants remain.
- **Balance.** Braces 164 / 164, parentheses 921 / 921, brackets 468 / 468.
- **Format strings.** All 33 `Print` / `PrintFormat` calls in the fork audited
  for specifier-versus-argument count: **0 mismatches**.
- **Magic.** `20260869`. `20260868` was claimed by the concurrent §41 fork
  *while this build was being written* — §41 held it first, for its M2 drafts
  and now for its eight-tier build — so this one was renumbered rather than
  shipped colliding; the collision was found by the repo-wide magic scan and
  both files now declare distinct numbers.

### Status & caveats

- **Not deployed, and not compiled.** Expect to fix compile errors on first
  load, then backtest on demo.
- **The production VPS file is untouched**, and `20260869` shares positions with
  nothing — specifically not the live `20260858`, §38's `20260865`, §39's
  `20260866`, §40's `20260867` or §41's `20260868`.
- **The tier's effect is mostly a filter, not a new trade stream.** Read the
  trade count before reading the profit: because M5 supersedes M2 whenever both
  align, the M2 tier trades the chains the stack used to decline. If the count
  barely moves, the interesting question is the average trade, not the sample
  size.
- **`TfIdxOfLevel()` now returns different timeframes for the same index than
  §38/§40 do.** Anything that compares this build's journal or comment levels
  against the parent's must map levels, not copy indices. The entry comments
  (`Exp Buy M2`, `Exp Buy M5`, …) are built and parsed by the same function, so
  the EA itself is self-consistent; it is cross-build reading that needs care.
- **An M2 tier inherits M2's data quality.** A 2-minute gold bar is close to
  the spread, and its ichimoku is built from far fewer ticks than M5's. Its
  kumo-touch exit, rejection exit and chandelier all run on that data. Treat it
  as the thinnest tier in the stack, which is why it is sized smallest.

## 43. Bottom-Up Stack EA — M1+M2 scalp tier with an M30 bias

**File:** `experimental-bottomup-stack-m1m2-scalp-m30-bias-ea.mq5`
**Magic number:** `20260870`

A fork of the **live VPS build** (`ichimoku-h4-m1-vps-ea.mq5`, `20260858`) by
direct user request: *"add an additional bias timeframe for scalping with
M1-M2 alignment only alignment. Use M30 for bias."* Read literally that is
three requirements, and the build is exactly those three:

| Requirement | Implementation |
|---|---|
| A new **scalping** tier | A sixth tradable tier at the bottom of the stack — **M2**, level 0 |
| **M1-M2 alignment only** | The tier's chain is `ChainAligned(s, IDX_M2)` — exactly M1 + M2. Nothing higher is read for alignment |
| **M30 for bias** | `M30Bias()` = `CheckAlign(s, IDX_M30)`, applied to the scalp tier and to nothing else |

Nothing in the five live tiers changed. That claim is verified below, not
asserted.

### The one design decision worth arguing about

There were two coherent readings of "use M30 for bias", and they produce very
different EAs:

- **M30 as the scalp tier's own bias** — chosen. The tier answers to M30 and
  nothing else, so it can scalp while H4 is flat and, more controversially,
  **against an aligned H4**.
- **M30 as another stand-in on the existing ladder** — rejected. That is what
  `experimental-bottomup-stack-m30-bias-ea-third-most-profitable.mq5` already
  does: M30 applies only when H4 **and** H1 are both flat, as a last resort.

The second is the more conservative design and reuses proven code, so it is
worth being explicit about why it was not used: it is **not what was asked
for**. A last-resort stand-in by construction cannot scalp against H4, and it
couples the new tier to the H4/H1 ladder the request treats as separate. The
chosen reading makes the scalp tier an independent regime — which is also the
more interesting experiment, because a counter-H4 scalp is a genuinely new
trade stream rather than a subset of one the stack already takes.

**The counter-trend exposure is real and intended.** An M2 long can open while
H4 is aligned bearish. If that turns out to be the wrong call, the switch is
`InpM30ScalpBias = false` (the tier then trades the bare M1+M2 chain), or gate
it explicitly — the note in `M30Bias()` says so at the call site.

### M2 is a TIER, not a rung — the difference from §42

§42 also added an M2 tier at the bottom, which makes it the obvious thing to
compare against twice over. **They are different experiments and their numbers
are not comparable.**

| | §42 (`20260869`) | §43 — this build (`20260870`) |
|---|---|---|
| Parent | §40's kihon + PO3 + veto build | the **live VPS build** (`20260858`) |
| M2 as a **rung** | yes, `InpUseM2` — M5 needs M1 + M2 + M5 | **no** — M5 stays M1 + M5 |
| M2 as a **tier** | yes, `InpM2Tier` | yes, `InpM2ScalpTier` |
| Scalp tier's bias | the parent's H4/H1 ladder | **M30 only, independent of H4** |
| Other gates | gates 1–5 (kihon, PO3, vetoes) | none added — the live build's own gates |

The rung difference is the load-bearing one. Because §42 keeps M2 as a rung,
its M2 tier fires on chains the M5 tier *also* satisfies, so M5 supersedes it
constantly and the tier mostly adds filter behaviour. Here M2 is **only** a
tier: `ChainAligned()` skips the M2 rung for every tier above the scalp tier,
so every M2-tier trade is a chain **no live tier would have taken**. The
contribution is additive by construction.

### The two hazards a fork like this inherits, and what was done about them

An adversarial static review of the first draft found two real defects. Both are
recorded here because both are the kind of thing that looks fine until it costs
money.

**1. The scalp tier could open against a running live-tier position.** The entry
scan *skips* a level that already holds a position rather than evaluating it
(`if(state[s][l] != 0) continue;`), and the supersede loop only walks **below**
the tier that opens (`for(int l = 0; l < topTier; l++)`). So a tier that is
already running neither blocks a new entry nor gets closed by one. For the five
live tiers that is the parent's behaviour. For the scalp tier it is a **new**
hazard, precisely because M30 rather than H4 grants its direction: with an H4
long already open, M1+M2 can align **short** on a later bar, and the scalp would
open against the live position. On a netting account MT5 then nets the two
orders together — shrinking or closing the live trade behind the EA's back while
`state[]` still reports it open, until the next `SyncStatePositions()`.

Fixed for the scalp tier only, via `HigherLiveLevelBusy()` and
`InpScalpNeedsFlatSymbol` (default on). The parent's equivalent case among the
five live tiers is deliberately **not** changed, to preserve parity — so read
the one-position rule narrowly: it now genuinely holds for the scalp tier, and
remains exactly as loose for the live tiers as it is in the parent. The first
draft's header claimed "at most one position per symbol runs at a time" without
qualification; that claim was false in the parent too and is now stated
correctly.

**2. A feed that refuses M2 would have killed the whole EA.** `OnInit` created
the M2 ichimoku and M2 ATR handles inside loops whose every iteration ended in
`if(handle == INVALID_HANDLE) return(INIT_FAILED);` — correct for the five live
timeframes, wrong for the added one. A broker refusing M2 would have aborted
initialisation for the **entire** EA, taking the five live tiers down with it and
printing nothing, because the read-out was after the failing loop. The tier's own
comment claimed the opposite ("non-fatal, and the five live tiers are
unaffected"). Both handle loops now exempt `IDX_M2` / `LVL_M2`: the symbol loses
the scalp tier, keeps everything else, and says so in the journal. This matches
how the repo's other M2 builds already treat a missing M2 feed (§38, §42).

A third, smaller fix: the "tier ACTIVE" read-out was decided in `OnInit`, where
a non-chart symbol's M2 series has often not been built yet and a timeseries
accessor returns 0 — so a healthy feed could report "no M2 history" and never
correct itself. It now fires once, lazily, on the first closed M1 bar where M2
actually carries enough bars to read.

### M2's cloud rule, and why it is a switch

The scalp tier's **own** cloud is governed by `InpM2CloudFull`, default
**`false`** — M2 takes the M5+ future-only rule, i.e. the live build's "M1 full /
M5+ future-only" split simply extended one timeframe down. That is the reading
most faithful to "the live VPS build plus a scalp tier", and it is what the rest
of this section assumes.

`InpM2CloudFull = true` gives M2 the M1-style **full** current+future check
instead, on the argument that a 2-minute bar is close in character to M1. **That
is the sibling M2 build's default** — `experimental-bottomup-stack-kihon-po3-
veto-m2tier-ea.mq5` (§42) ships `InpM2CloudFull = true`. The two builds
therefore disagree on M2's cloud rule out of the box, and **their scalp trade
sets are not comparable until they are set the same way**. Flagged here because
"two M2 experiments, same idea, different numbers" is exactly the kind of
cross-build misreading §42's own notes warn about.

### Level renumbering — the four sites that would have broken silently

Adding a tier at the bottom renumbered all five existing levels (M5 0→1,
M15 1→2, M30 2→3, H1 3→4, H4 4→5). Four sites hardcoded a level number and all
four were live; each fix is one or two tokens.

1. **`LevelRiskPct()`** — the M2 row was prepended and the five `case` labels
   shifted. Left alone, **every tier would have been sized with the row below
   it**: H4 would have risked H1's 10% instead of 20%, H1 would have risked
   M30's 5%, and so on down. This is the most expensive of the four and the
   hardest to see, because the trades and their direction are unchanged — only
   the lot sizes are wrong.
2. **`LevelCloudBiasOK()`** — the "this tier sits directly on M1, so it carries
   the full current+future M1 cloud check" case was `lvl == 0`, and 0 is now
   M2. The trap is that the *obvious* fix (leave it as `lvl == 0`) is wrong in
   a way that looks right: it would have given the M5 tier future-only
   treatment on **M2** — a timeframe its chain does not even contain — and left
   **M1 unchecked for M5 entirely**. The correct condition is `lvl <= LVL_M5`,
   because M2 is not a rung here, so **both** the M2 and M5 tiers sit directly
   on M1. §42 needed a different fix at this same site for the same reason its
   rung differs.
3. **`ManageLevelProtection()`** — the break-even and chandelier arming bucket
   split on `lvl >= 3`, where 3 was H1. After the shift 3 is M30, so M30 would
   have been handed the H1/H4 **tighter** arming rule and H1 would have lost
   it. Now `lvl >= LVL_H1`; the token diff is exactly two `3`s.
4. **`ENUM_H1_BIAS_TIER`** — the enum member values *are* level indices, so the
   ceiling moved from `{0,1,2,3}` to `{1,2,3,4}`. Left alone, the default
   `H1TIER_M30` would have meant "up to M15" and silently dropped the M30 tier
   from the H1 stand-in.

A sweep for any bare numeric literal compared against a level variable now
finds only `lvlMatch < 0` (a clamp) — no bare level constants remain.
`LEVELS - 1` is still the H4 tier in both of its uses.

### Inputs added

| Parameter | Default | Description |
|---|---|---|
| `InpM2ScalpTier` | `true` | Let M1 + M2 aligned open an M2 scalp trade, with its own risk row, ATR handle and exits |
| `InpM30ScalpBias` | `true` | The scalp tier's only directional gate. Off = it trades the bare M1+M2 chain |
| `InpScalpNeedsFlatSymbol` | `true` | Never scalp while any live tier holds a position (hazard 1 above). Off restores the parent's looser semantics for the scalp tier alone |
| `InpM2CloudFull` | `false` | M2's **own** cloud: `true` = M1-style full check, `false` = the M5+ future-only rule. §42 defaults this to `true` — see above |
| `InpRiskPctM2` / `_T2` / `_T3` | `0.5` / `0.25` / `0.05` | The scalp tier's three equity-tier risk rows (a budget, not a lot count — see the caveats). The parent's three-tier ladder is unchanged |

Everything else is unchanged from the live build, including all of its own
inputs.

### Verification performed

No MQL5 compiler on this machine, so this is static verification with the
parent file as ground truth.

- **Fork integrity, function level.** 29 functions in the parent, 30 in the
  fork: **none removed, exactly one added** (`M30Bias`). After comment and
  string-literal normalisation **22 are byte-identical** and **7 differ**:
  `ChainAligned`, `EntryBiasOK`, `LevelCloudBiasOK`, `LevelRiskPct`,
  `ManageLevelProtection`, `OnInit`, `OnTick`.
- **Every changed function token-diffed**, and each diff is only what the
  design calls for: `ChainAligned` gains the rung-skip and two index names;
  `LevelCloudBiasOK` changes two tokens (`== 0` → `<= LVL_M5`, `0` → `IDX_M1`);
  `LevelRiskPct` gains the M2 case and shifts five labels;
  `ManageLevelProtection` changes exactly two `3`s; `EntryBiasOK` gains the M2
  block that returns before the H4/H1 ladder; `OnInit` gains the M2 read-out;
  `OnTick` gains one guard line. **No other function was touched at all.**
- **Chain mapping traced for all six tiers.** M2 = M1+M2; M5 = M1+M5;
  M15 = M1+M5+M15; M30 = +M30; H1 = +H1; H4 = +H4. The five original chains are
  identical to the parent's, which is the whole point of skipping the rung.
- **Cloud gate traced for all six tiers.** M2 and M5 → tier TF future-only +
  **M1 full check**; M15 and above → tier TF future-only + TF-below future-only.
  This reproduces the parent's M5+ behaviour exactly.
- **Position-comment compatibility.** Comments are built by `LevelComment()`
  from `tfName[lvl + 1]`, and `tfName[]` shifted with the levels, so the
  *strings* are unchanged per timeframe (`Exp Buy M5` is still `Exp Buy M5`).
  Positions opened by the live build are not adopted either way (different
  magic), but the naming stays consistent for journal reading.
- **Balance.** Braces 89/89, parentheses 499/499, brackets 376/376.
- **Format strings.** The file contains no `PrintFormat` calls; the two new
  `Print` calls in `OnInit` use concatenation only, so there are no
  specifier-versus-argument pairs to mismatch.
- **Independently reviewed.** An adversarial static review was run against the
  parent as ground truth, hunting specifically for a fifth renumbering escape,
  chain-logic errors, and regressions in the five live tiers. It found no
  renumbering escape and confirmed the five live tiers unchanged — and it found
  the two real defects described above, both now fixed. The review's verdict on
  the first draft was "the renumbering work is genuinely clean; the two things
  worth acting on are the running-position hazard and the fatal M2 handle".
- **Magic.** `20260870` — fresh, shared with nothing. `20260869` was the
  previous highest in use (AGENTS.md said `20260865` and was stale; corrected).

### Status & caveats

- **Not deployed, and not compiled.** Expect to fix compile errors on first
  load, then backtest on demo.
- **The production VPS file and the desktop twin are untouched.** Nothing was
  promoted, and per AGENTS.md no VPS file was modified.
- **`PERIOD_M2` must exist on the broker's feed.** It is a standard MT5
  timeframe, but a symbol whose feed refuses M2 loses the tier: `OnInit` exempts
  the M2 handles from its fatal check, `scalpReady[]` goes false for that symbol
  and the journal says so. **The five live tiers keep running** — that is the
  whole point of the exemption, and it is now true (see hazard 2 above).
- **Read the scalp tier's risk as a budget, not a lot count.** The scalp tier
  carries a smaller *risk budget* than M5 (0.5% vs 1%), but lots scale as
  `riskPct / ATR(tier TF)` and ATR(M2) < ATR(M5), so the scalp tier's **lot
  size is frequently larger** than M5's. What stays smaller is the money at the
  disaster stop (2% vs 4% of equity at 8 × ATR). "Sized below M5" means the
  budget; it does not mean a smaller position.
- **Expect the scalp tier to be rare, and check that first.** It only opens
  when M1+M2 align *and* M30 agrees *and* no live tier passes its gates on that
  same minute *and* (by default) no live tier holds a position. If the journal
  shows almost no `bias M30` entries, the question is those filters, not the
  code.
- **Read the counter-H4 trades separately.** Entries log `(bottom-up, bias M30)`
  and the tier is `Exp Buy M2` / `Exp Sell M2`, so the trades taken against an
  aligned H4 can be isolated. That subset has no precedent in the live build,
  and it is the part most likely to decide whether this build is worth keeping.

---

## 44. Bottom-Up Stack EA — a hard take profit on M2 and M5

**File:** `experimental-bottomup-stack-m1m2-scalp-m30-bias-hardtp-ea.mq5`
**Forked from:** `experimental-bottomup-stack-m1m2-scalp-m30-bias-ea.mq5`
(section 43 — the M1+M2 scalp tier with an M30 bias, magic `20260870`),
which is left untouched
**Magic number:** `20260871` — fresh, so this build never adopts or manages
positions belonging to any other file

### What changed

The whole bottom-up family has **no profit target anywhere**. Every tier
rides a kumo-touch exit with the BE/chandelier layer behind it, and the only
thing attached to the order is the wide disaster stop. This build is the
first to put a **broker-side TP on the ticket at the moment it is sent**, on
the two smallest tiers only:

| Tier | Target | On a 4000.00 gold entry |
|------|--------|-------------------------|
| M2   | `InpTPPipsM2` = 30 pips | long 4003.00, short 3997.00 |
| M5   | `InpTPPipsM5` = 60 pips | long 4006.00, short 3994.00 |
| M15, M30, H1, H4 | none | unchanged from the parent |

`LevelTPPips()` returns 0 for every tier above M5, and 0 is also MT5's own
"no TP" value, so the four upper tiers need no special case — they send the
same order the parent sends.

### Pip size, and why it auto-resolves

A pip here is the **gold convention: 0.10 of price**. The two defaults are
therefore a 3.00 target on M2 and a 6.00 target on M5. In points — the unit
MT5 actually works in — that depends on the feed:

| Feed | 1 point | Points per pip | M2 (30 pips) | M5 (60 pips) |
|------|---------|----------------|--------------|--------------|
| 2-decimal gold | 0.01  | 10  | 300 points  | 600 points  |
| 3-decimal gold | 0.001 | 100 | 3000 points | 6000 points |

`InpPipPoints = 0` (the default) makes `PipPoints()` resolve this from
`SYMBOL_DIGITS` as `round(0.10 / point)`. The fixed-TP sibling (section 38)
instead hard-codes `InpPipPoints = 10` and tells the reader to change it to
100 on a 3-decimal feed — a step that is silent when missed and puts every
target at **a tenth** of the intended distance. Auto-resolving removes that
failure mode: the same pip figure means the same price distance on either
feed. OnInit prints the resolved points-per-pip and the resulting price
distance per symbol, so the number is stated rather than assumed.

The auto rule is **gold-specific by design**. On a 5-digit FX symbol it would
make one pip 0.10 of price — 1000 FX pips — so a non-gold symbol needs
`InpPipPoints` set explicitly (10 for 5-digit FX). `Symbols` defaults to
`GOLDm#`, so the default path is the correct one.

### The target is additive, not a replacement

This was a deliberate choice over the fixed-TP sibling's philosophy, where
the target and the disaster stop are the *only* ways out. Here the
kumo-touch exit, the rejection-candle exit, the BE stop, the chandelier
trail and the disaster stop **all still run on M2 and M5**, and the trade
ends on whichever arrives first. The consequence is worth stating plainly:

- This build can only ever **shorten** an M2/M5 trade relative to the
  parent, never extend one. Any trade that would have run past 30/60 pips
  and been handed to the trail is now cut at the target instead.
- Every other trade in the file — all four upper tiers, and any M2/M5 trade
  that never reaches its target — is **identical to the parent's**. So the
  A/B against section 43 isolates exactly one thing: what capping the two
  scalp tiers costs or saves.
- `InpHardTPEnabled = false` restores the parent exactly.

### Two mechanics that make the anchor hold

1. **Every `PositionModify` now carries the current TP back in.** The parent
   passed a bare `0` in that slot, which was correct when no tier had a
   target but would have **stripped the target the first time BE or the
   chandelier fired** — the trade would have silently reverted to parent
   behaviour mid-flight, and only on the trades that went far enough to arm
   BE. `tpCur` is read once per `ManageLevelProtection()` call and re-read
   before the trail block, since the BE block may have modified the ticket.
2. **A missing target self-heals**, mirroring the disaster stop's R3 path. A
   target rejected at send time by the broker's minimum stop distance, or
   stripped later, is re-attached on the next minute from the **entry**
   anchor — not the current quote — so it lands where it would have at open.
   `SyncStateFromPositions()` restores `entryPrice` from
   `POSITION_PRICE_OPEN`, so this survives a restart mid-trade. The entry
   log says `TP deferred (broker distance)` when the target did not go out
   with the order, so a deferred target is visible rather than silent.

A TP fill needs no bookkeeping of its own: `SyncStateFromPositions()`
rebuilds every level's state from the live positions each minute, so a
broker-side close frees the tier on the next bar exactly as a stop-out does.

### What to watch

- **The reward:risk of M2/M5 now drifts with volatility.** Risk sizing is
  unchanged and still runs off ATR (`InpRiskATRMult`), with the disaster
  stop at ATR x `InpDisasterATRMult` — but the target is a *fixed* pip
  distance. 30 pips is a long way in a quiet session and a short one in a
  fast session, so the effective R:R of these two tiers is not constant the
  way it is in the fixed-TP sibling, where both legs are fixed. This is
  inherent to mixing a fixed target with an ATR stop; judge the two tiers
  against section 43 before reading anything into the numbers.
- **M2 and M5 now have different targets** (30 vs 60), where every previous
  fixed-target build used one number for both. The M5 tier holds a longer
  chain and a longer bar, so the wider target is the intent — but it does
  mean the two tiers are no longer comparable to each other on target size.
- **Check the resolved pip line in the journal before trusting a backtest.**
  It is the one number that silently invalidates every result if the feed is
  not what was assumed, which is exactly why OnInit prints it per symbol.
- **Not yet compiled or backtested.** The file was written and statically
  checked (brace/paren balance, no `PositionModify` left stripping the TP,
  format-specifier arity) but there is no MQL5 compiler on the machine it
  was authored on. MetaEditor is the first step before any test run.

---

## 45. Bottom-Up Stack EA — an M1 tier, re-cut targets, and a five-band risk ladder

**File:** `experimental-bottomup-stack-m1-m2-scalp-tiers-5band-ea.mq5`
**Forked from:** `experimental-bottomup-stack-m1m2-scalp-m30-bias-hardtp-ea.mq5`
(section 44 — the hard M2/M5 take profit, magic `20260871`), which is left
untouched
**Magic number:** `20260872` — fresh, so this build never adopts or manages
positions belonging to any other file

### 1. A seventh tier: M1, alone

The entry condition is `CheckAlign(M1) != 0` and nothing else. No higher
timeframe confirms it. This is a deliberate break with the rule every build
in this family has carried since the beginning — *"M1 alone never trades; it
is only the start of the stack"* — and it sits behind `InpM1Tier`.

Its bias is **M30 alone** (`InpM1M30Bias`), the same gate the M2 scalp tier
uses and for the same reason: the bottom tiers are a separate regime that
does not consult H4 or the H1 stand-in ladder. So the M1 tier trades while
H4 is flat, and **against an aligned H4**. Expect a high trade count and no
higher-timeframe agreement whatsoever; this is the least confirmed entry in
the file by a wide margin, and the honest expectation is that it is the
first thing to switch off if the results disappoint.

**The level index now equals the TF index.** With M1 tradable the level list
`{M1,M2,M5,M15,M30,H1,H4}` is exactly `tfs[]`, so the parent's `lvl + 1`
offset — which existed only because level 0 was M2 — is gone from all 18 of
its call sites. `LVL_*` and `IDX_*` are now equal by construction, and both
are kept because they say different things at a call site (which *tier* vs
which *timeframe*). `ENUM_H1_BIAS_TIER` shifted up by one with them, so
`H1TIER_M5 = 2` where it was 1.

The cloud gate gained a case: the M1 tier has no "TF below" to confirm, so
the M1 cloud checked in full **is** its whole gate.

### 2. Targets re-cut, M1 given one, and a tight hard stop added

| Tier | TP | SL | reward:risk | on a 4000.00 long |
|------|----|----|-------------|-------------------|
| M1   | 30 pips | 20 pips | 1.50 : 1 | TP 4003.00, SL 3998.00 |
| M2   | 40 pips | 25 pips | 1.60 : 1 | TP 4004.00, SL 3997.50 |
| M5   | 50 pips | 30 pips | 1.67 : 1 | TP 4005.00, SL 3997.00 |
| M15+ | none | none | — | 8xATR disaster stop only, as the parent |

A pip is still the gold convention (0.10 of price), still auto-resolved from
`SYMBOL_DIGITS`. The **target** is still additive — every managed exit still
runs on these tiers. The **stop** is not: it *replaces* the wide disaster
stop on M1/M2/M5.

Two details keep "tighter" honest:

- **Clamped to the tighter of the fixed distance and 8xATR.** On a quiet
  feed a fixed 20 pips can exceed 8xATR, which would make the "tight" stop
  *wider* than the parent's — the opposite of the point. `HardStopDistance()`
  takes the minimum of the two, so the clamp bites at low ATR (at ATR 0.10 on
  gold, all three tiers fall back to 8xATR = 0.80) and the fixed figure rules
  everywhere above.
- **The broker minimum stop distance is still the floor.** A stop too tight
  to place is widened to the nearest legal level, not dropped.

#### The sizing change, which matters more than the stop itself

`RiskLots()` sized every tier against `2 x ATR` while the stop sat at
`8 x ATR` — which is why, throughout this family, a stop-out has cost about
**4x** the percentage named in the input. A *fixed* pip stop has no fixed
relationship to 2xATR at all, so leaving sizing untouched would have made
the risk table fiction on precisely the three tiers this change is about:
lots sized for a 2xATR loss, stopped out at whatever ratio 20 pips happened
to bear to 2xATR that minute.

So M1/M2/M5 are now sized on **the stop they will actually run**. The
consequence must be read before comparing any two tiers:

| tiers | sized against | stopped at | a stop-out costs |
|-------|---------------|------------|------------------|
| M1, M2, M5 | their hard stop | their hard stop | **~1x** the stated risk % |
| M15, M30, H1, H4 | 2 x ATR | 8 x ATR | **~4x** the stated risk % (unchanged) |

**The two halves of the risk ladder are no longer on one scale.** The §45
risk table above still describes the *sizing* basis correctly for every
tier, but the money a stop-out costs now differs by a factor of four between
the bottom three tiers and the top four. OnInit prints this split at startup
rather than leaving it to be discovered.

### 3. Three risk bands become five, and 13k+ carries more risk

The parent's ladder cut H4 to 2.0% above 13000, against 10.0% in the
7000–13000 band. That 5x cliff outran the equity growth that triggered it,
so an account crossing 13000 risked **fewer dollars than it had at 7000**:

| | equity | total risk | money at risk |
|--|--------|-----------|---------------|
| parent, band 2 floor | $7,000  | 18.75% | $1,321 |
| parent, band 3 floor | $13,000 | 3.45%  | **$448** |

The new ladder is anchored on **H4 per band**, with every other tier holding
the fixed fraction of H4 that bands 1 and 2 have always used (M1 0.0125,
M2 0.025, M5/M15 0.05, M30 0.25, H1 0.5):

| band | equity | M1 | M2 | M5 | M15 | M30 | H1 | **H4** | total | $ at floor |
|------|--------|----|----|----|-----|-----|----|--------|-------|-----------|
| 1 | < 7000      | 0.25   | 0.5   | 1.0  | 1.0  | 5.0  | 10.0 | **20.0** | 37.75% | $1,132 |
| 2 | 7000–13000  | 0.125  | 0.25  | 0.5  | 0.5  | 2.5  | 5.0  | **10.0** | 18.88% | $1,321 |
| 3 | 13000–17000 | 0.0875 | 0.175 | 0.35 | 0.35 | 1.75 | 3.5  | **7.0**  | 13.21% | $1,718 |
| 4 | 17000–20000 | 0.05   | 0.1   | 0.2  | 0.2  | 1.0  | 2.0  | **4.0**  | 7.55%  | $1,284 |
| 5 | 20000+      | 0.025  | 0.05  | 0.1  | 0.1  | 0.5  | 1.0  | **2.0**  | 3.77%  | $755 |

**Bands 1 and 2 are unchanged.**

Three things about this ladder that are easy to misread:

- **13000 is no longer a de-risking point — it is a step UP.** At H4 7.0%
  the band-3 floor risks **$1,718** against band 2's $1,321, so crossing
  13000 *increases* money at risk by about 30% rather than holding it level.
  The de-risking now begins at 17000. That is the intended shape, but it is
  the opposite of what the parent's ladder did at this edge — and the
  opposite of the "restore dollar continuity" reasoning that motivated the
  first pass at these bands. It is the first thing to re-read if drawdown
  past 13k looks wrong.
- **M30 in band 3 rises 8.75x** (0.2 → 1.75), far more than the H4 anchor
  alone implies. The parent's 13000+ band was the **one place** M30 broke
  the ladder's own shape — `0.10 x H4` where every other band uses
  `0.25 x H4`. The new bands restore the shape, so M30 gains more than its
  neighbours here. `InpRiskPctM30_T3 = 0.7` holds it at the old ratio.
- **Band 5 merely matches the parent's old 13000+ risk** (H4 2.0%) rather
  than going below it. So the most conservative band in this file is no
  tighter than what the parent applied from 13000 upward — the whole ladder
  now sits at or above the parent's everywhere past 13000.

As always the input % is the **sizing** basis (2xATR) and the disaster stop
sits at 8xATR, so a full stop-out costs **4x** the figure: band 1 is 151% at
the disaster stop, band 3 is 52.9%, band 5 is 15.1%. OnInit prints every
band with totals.

### The one-position rule now covers both bottom tiers

`HigherLiveLevelBusy()` became `OtherLevelBusy(s, lvl)`, scanning **every**
other level rather than only the five live ones. The parent's narrower
question was right when M2 was the only M30-biased tier: the only hazard was
M2 opening against a live H4-biased trade. With M1 tradable there are two
tiers taking direction from M30, and they can disagree **with each other** —
a running M2 long and an M1 short would have passed the parent's check,
because it never looked at level 0. On a netting account MT5 nets the
opposing orders, shrinking or closing the live trade while `state[]` still
reports it open. `InpScalpNeedsFlatSymbol` governs both tiers.

### What to watch

- **The M1 tier is the whole experiment.** Everything else here is a
  parameter change. Its entries log `(bottom-up, bias M30)` on tier `Exp Buy
  M1` / `Exp Sell M1`, so they are separable — read them on their own before
  judging the build, and read the counter-H4 subset separately again.
- **M1 will usually be superseded, not run alongside.** The scan is
  highest-tier-first, so any tier that aligns on the same minute beats it;
  and `OtherLevelBusy` blocks it while anything else is open. Its real
  contribution is the minutes when *only* M1 aligns.
- **A 1-minute bar is below the noise floor** for an Ichimoku reading that
  nothing else confirms. Treat a good M1 result with more suspicion than a
  good M5 one, and compare against §44 with `InpM1Tier = false` to isolate
  what the tier actually added.
- **Band 3 changed two things at once** — the H4 anchor *and* M30's ratio.
  If band 3 behaves oddly, test `InpRiskPctM30_T3 = 0.7` before concluding
  anything about the anchor.
- **The equity curve now gets riskier before it gets safer.** Because band 3
  steps up, a run from 7k to 17k raises money at risk the whole way and only
  starts tapering at 17000. Any drawdown statistic taken across that range
  is measuring two different risk regimes, so split it at 13000 before
  comparing against §44.
- **The hard stop makes the bottom tiers cheap to be wrong on, and that may
  change what the tiers are for.** At ~1x risk with 1.5:1 reward, M1/M2/M5
  no longer need the win rate they did when a stop-out cost 4x. Judge them on
  expectancy, not on hit rate, and do not carry conclusions from §44 across —
  its M2/M5 trades were sized and stopped on completely different terms.
- **Not yet compiled or backtested.** No MQL5 compiler on the machine it was
  authored on. It was checked statically (brace/paren balance, `PrintFormat`
  arity, no `PositionModify` stripping a TP), the risk ladder was simulated
  against the intended table, the entry scan was traced through nine
  scenarios covering M1-alone, counter-H4, supersede and both flat-symbol
  blocks, and the stop clamp and sizing were simulated across an ATR range to
  confirm the 1x / 4x split. MetaEditor is still the first step before any
  test run.

---

## 46. Bottom-Up Stack EA — the five-band risk ladder, and nothing else

**File:** `experimental-bottomup-stack-5band-risk-ea.mq5`
**Forked from:** `ichimoku-h4-m1-vps-ea.mq5` — the **live VPS build** (magic
`20260858`), which is left untouched
**Magic number:** `20260873` — fresh, so this build never adopts or manages
positions belonging to any other file

### What this build is, and what it deliberately is not

The trading logic is the live build's, **byte for byte**: five tiers (M5,
M15, M30, H1, H4), M1 as the start of every chain and never a tier of its
own, **no M2 anywhere**, the H4 bias with the H1 stand-in, the D1 filter on
the H4 tier, kumo-touch exits, **no profit target**, the 8xATR disaster
stop, and the robustness pack R2–R6. A `diff` against the live build over
non-comment lines shows only the risk inputs, `LevelRiskPct()` and the new
startup read-out.

It **drops** everything explored in sections 43–45 — the M2 scalp tier
(`20260870`), the hard M2/M5 take profits (`20260871`), and the M1 tier,
re-cut targets and tight hard stops (`20260872`). Those files remain as the
record. The only thing carried across is the band edges and percentages.

That also means the **1x / 4x sizing split of §45 is gone**: every tier here
is sized on `2 x ATR` and stopped at `8 x ATR`, so a stop-out costs about
**4x** the stated risk percent on all five tiers, uniformly, exactly as the
live build has always behaved.

### The ladder

| band | equity | M5 | M15 | M30 | H1 | **H4** | total | $ at floor | at 8xATR |
|------|--------|----|-----|-----|----|--------|-------|-----------|----------|
| 1 | < 7000      | 1.0  | 1.0  | 5.0  | 10.0 | **20.0** | 37.00% | $1,110 | 148.0% |
| 2 | 7000–13000  | 0.5  | 0.5  | 2.5  | 5.0  | **10.0** | 18.50% | $1,295 | 74.0%  |
| 3 | 13000–17000 | 0.35 | 0.35 | 1.75 | 3.5  | **7.0**  | 12.95% | $1,684 | 51.8%  |
| 4 | 17000–20000 | 0.2  | 0.2  | 1.0  | 2.0  | **4.0**  | 7.40%  | $1,258 | 29.6%  |
| 5 | 20000+      | 0.1  | 0.1  | 0.5  | 1.0  | **2.0**  | 3.70%  | $740   | 14.8%  |

**Bands 1 and 2 are the live build's, unchanged.** H4 anchors each band and
every other tier holds the fixed fraction of it the ladder has always used
(M5/M15 `0.05`, M30 `0.25`, H1 `0.5`).

### Why the upper bands moved

The live build cuts H4 from 10.0% to 2.0% at 13000 — a 5x drop that
**outran the equity growth which triggered it**:

| | equity | total | money at risk |
|--|--------|-------|---------------|
| live build, band 2 floor | $7,000  | 18.50% | $1,295 |
| live build, band 3 floor | $13,000 | 3.40%  | **$448** |

An account that grew past 13000 traded *smaller in dollars* than it had at
7000. That is the defect these bands fix.

### Three things about the new bands that are easy to misread

- **13000 is no longer a de-risking point — it is a step UP.** The band-3
  floor risks **$1,684** against band 2's $1,295, so crossing 13000
  *increases* money at risk by about 30%. De-risking now begins at 17000.
  Intended, but it is the opposite of what the live build does at this edge,
  and the first thing to re-read if drawdown past 13k looks wrong.
- **M30 in band 3 rises 8.75x** (0.2 → 1.75), far more than the H4 anchor
  alone implies. The live build's 13000+ band was the **one place** M30 broke
  the ladder's own shape — `0.10 x H4` where every other band uses
  `0.25 x H4`. Restoring the shape means M30 gains more here than its
  neighbours. `InpRiskPctM30_T3 = 0.7` holds it at the old ratio.
- **Band 5 merely matches the live build's old 13000+ risk** (H4 2.0%)
  rather than going below it, so this ladder sits at or above the live one
  **everywhere** past 13000.

### What to watch

- **This is the cleanest A/B in the family.** One variable changed against a
  build with known live results, so any difference is the ladder and nothing
  else. Compare it against `20260858` on identical data before drawing a
  conclusion, and split the statistics at 13000 — above that edge the two
  builds are running materially different risk.
- **The equity curve gets riskier before it gets safer.** A run from 7k to
  17k raises money at risk the whole way. Any drawdown figure taken across
  that range is measuring two regimes at once.
- **A band-1 H4 stop-out still costs ~80% of equity** (20% sized, 4x at the
  disaster stop), and band 1 as a whole is 148%. Unchanged from the live
  build, but it is the number that decides whether the top of this ladder is
  survivable, and raising the upper bands does not touch it.
- **Not yet compiled or backtested.** No MQL5 compiler on the machine it was
  authored on. It was checked statically (brace/paren balance, `PrintFormat`
  arity), the resolved ladder was simulated at every band floor against the
  intended anchors and shape ratios, and a non-comment `diff` against the
  live build was used to confirm nothing but the ladder changed. MetaEditor
  is still the first step before any test run.

---

## 47. Bottom-Up Stack EA — scalp capture on the small tiers, and a per-tier report

**File:** `experimental-bottomup-stack-scalp-capture-vps-ea.mq5`
**Forked from:** `ichimoku-h4-m1-vps-ea.mq5` — the **live VPS build** (magic
`20260858`), which is left untouched
**Magic number:** `20260874` — fresh, so it never manages another file's
positions

### The question

"I am not able to pick up small scalps — are they worth trading?" Sections
39 and 42–45 answered it by adding *new, faster tiers* (M1, M2) and *fixed
targets*. None of them has a recorded result. This build asks the question
the other way round: the live build already *enters* plenty of trades on
M5/M15/M30 — how much of the small profit those trades show does the exit
logic hand back, and does banking it pay?

### Why the live build misses small scalps

Reading the live exit stack for an M5/M15/M30 trade:

| Move in profit, then reverses | Live build's exit | Result |
|---|---|---|
| < +1 x ATR | nothing armed — rides back to the **kumo edge** (or the 8 x ATR disaster stop) | full loss, often more than the 2 x ATR the trade was sized on |
| +1 to +2 x ATR | BE armed — stop at **entry + 15 points** | a scratch, ~$0.15 on gold |
| >= +2 x ATR | spike-lock trail at **peak - 1 x ATR** | a win of >= 1 x ATR |

So a small-tier trade only ever keeps money when it runs at least two ATRs.
Everything between +0.1 and +1.9 ATR is a loss or a scratch. That is the
"missed scalp". It is an exit problem, not an entry problem — the trades are
there; the profit is not kept.

Two structural points shape whether scalps are *worth* it:

- **Entries are late by construction.** Price *and* chikou must clear
  tenkan, kijun and the cloud on M1 and on the tier TF, and the chikou must
  clear the high/low of 26 bars ago. By the time that holds, the easy part of
  a short move is usually over. A trend-follower's edge sits in the few long
  runs, not in the win rate, so hard targets on *every* trade (§§39, 44, 45)
  risk cutting off exactly the tail the $100 → $14000 run was made of.
- **Costs scale against small targets.** Spread plus slippage on gold is a
  fixed cost per round trip; against a 1 x ATR(M5) target it is a
  noticeable fraction, against a kumo-edge winner it is noise. A scalp
  layer only makes sense on tiers whose ATR is many times the spread —
  which is why M1/M2 tiers are not the answer and M5 is the floor here.

### What the build does

Everything from the live build is kept — entries, the H4/H1/D1 bias gates,
the cloud gate, sizing, the kumo-touch exit, BE, the chandelier, the
disaster stop, R2–R6. On tiers **M5 .. `InpScalpMaxTier`** (default M30;
H1/H4 already trail from +0.5 x ATR):

1. At **+`InpScalpTP1ATR` x ATR(level TF, at entry)** (default 1.0) the EA
   closes **`InpScalpClosePct` %** (default 50) of the position.
2. The runner's stop moves to **entry + `InpScalpLockATR` x ATR** (0.3) — a
   locked profit, not the 15-point BE.
3. The runner's chandelier is **armed immediately**, `InpScalpTrailATR`
   (1.0) behind the peak, instead of waiting for the +2 x ATR spike.
4. The runner still has the kumo-touch exit, so a trade that becomes a trend
   still rides it.

The target is measured on the **ATR at entry**, stored per trade, so it does
not drift while the trade is open (the live BE arming uses the current ATR).

`InpScalpClosePct = 100` turns the layer into a pure fixed-target scalp —
the whole trade closes at +1 x ATR. `InpScalpCapture = false` restores the
live exits exactly.

**Unsplittable positions:** GOLDm# has a **0.10 minimum lot**, so anything
under 0.20 lots cannot be halved. `InpScalpUnsplit` decides what happens:
`0` (default) leaves the trade on the live exits, `1` applies the lock and
early trail to the whole position, `2` closes it all. `1` was the original
behaviour and it was ruinous in the backtest (see results) — tightening the
whole trade at +1 ATR strangles exactly the runs the system lives on.

**Identity after a partial close:** MT5 **empties the position comment** on
a partial close. The live family identifies a tier by its comment, so the
first backtest orphaned every runner: R2 flagged it as unknown and blocked
all entries until the disaster stop closed it. The build now matches a
position by comment **or** by the position identifier recorded at entry
(`IsLevelPosition`), and after a restart falls back to the opening deal's
comment (`LevelFromIdentity`). Any future build that partially closes must
do the same.

**Restart:** the entry ATR is approximated by the current ATR, and a
position whose volume is below its entry deal volume is treated as already
banked, so a restart never takes the scalp twice.

### The per-tier report

`OnDeinit` prints one line per tier to the journal (the Strategy Tester
journal after a test run):

```
tier | trades | win% | net | PF | avg win | avg loss | MFE<0.5 / 0.5-1 / 1-2 / 2-3 / 3+ ATR | give-backs | scalps banked
```

- **MFE** is the best open profit the trade reached, in ATRs at entry,
  taken from the level-TF bar highs/lows checked once a minute.
- **give-backs** are trades that reached **+1 ATR** and still closed at or
  below zero — the direct count of missed scalps.
- **scalps banked** counts trades on which a partial close happened.
- Only closed trades are counted; anything the tester force-closes at the
  end of the run is missing.

The report is collected whether capture is on or off, so it is also a
diagnostic for the live logic.

### How to run the test

Same symbol, same window, same deposit, every-tick modelling:

1. `InpScalpCapture = false` — the baseline. Read the M5/M15/M30 lines:
   how many trades sit in the 1-2 ATR MFE bucket, and how many give-backs.
   If give-backs are rare, there is nothing to capture and the answer is
   "no, not worth it".
2. `InpScalpCapture = true`, defaults (50% at +1 ATR). Compare **net and PF
   per tier** and the account's max drawdown against run 1.
3. `InpScalpClosePct = 100` — pure scalping on the small tiers. If this
   beats run 2, the small tiers are scalp tiers; if it loses to both, the
   small tiers earn their keep only on the occasional trend and the scalp
   is not worth taking.
4. Optional: `InpScalpTP1ATR` 0.75 / 1.5 to see how sensitive it is.

Judge the H1/H4 lines too: they should be identical across runs 1–3 *only*
if no small-tier trade changes a later entry. They can differ, because a
small tier that closes earlier frees its level for a new entry sooner.

### Status & caveats

- **Compiled clean in MetaEditor** (0 errors, 0 warnings) and backtested on
  2026-09-23 — results below.
- **Do not run it beside the live build** on the same account and symbol:
  the magics differ, so both would trade and exposure would double.
- **A partial close reduces the win the runner can make.** With 50% banked,
  a trade that would have run to a big kumo-edge exit earns roughly half
  of it plus the scalp. Whether the extra scalps outweigh that is exactly
  what run 1 vs run 2 measures.
- **Inherited from the live build, unchanged:** the risk sizing basis is
  2 x ATR while real losers exit at the kumo edge or 8 x ATR, so a losing
  small-tier trade can cost several times its stated percentage; and the
  BE/trail modify tests for shorts assume a stop already exists (the
  disaster stop provides it — with `InpDisasterStopEnabled = false` a short
  would never get its BE or trail).

### Results — GOLDm#, 2026-01-01 → 2026-09-19, $100, 1:1000, 1-minute OHLC

XM `XMGlobal-MT5 5` history, run from the Bottles MT5 install. The baseline
reproduces the user's live report ($100 → ~$14,000), so the setup is sound.

| Run | Settings | Net | PF | Max balance DD |
|---|---|---|---|---|
| **off** | live exits | **$13,681** | **1.40** | **29.1%** |
| half | 50% at +1 ATR, lock 0.3, early trail | $14,030 | 1.39 | 28.9% |
| bare | 50% at +1 ATR, no lock, live trail | $13,899 | 1.42 | 29.1% |
| full M5 | pure scalp on M5 only | $13,927 | 1.36 | 42.1% |
| full M5+M15 | pure scalp on M5 and M15 | $13,461 | 1.32 | 41.3% |
| full M5–M30 | pure scalp on M5, M15, M30 | $13,421 | 1.23 | 49.6% |
| *(first draft)* | 50%, unsplittable = lock+trail, comment bug | $182 | — | 78% |

Baseline per tier (capture off):

| Tier | Trades | Win % | Net | PF | Give-backs |
|---|---|---|---|---|---|
| M5 | 933 | 64.3 | $912 | 1.11 | 47 (5%) |
| M15 | 515 | 70.5 | $1,143 | 1.27 | 20 (4%) |
| M30 | 325 | 76.0 | $5,002 | 1.51 | 8 |
| H1 | 184 | 83.2 | $4,692 | 1.53 | 1 |
| H4 | 37 | 83.8 | $1,933 | 1.61 | 0 |

Reading:

- **The give-back leak is small.** Only ~5% of M5 and ~4% of M15 trades
  reached +1 ATR and closed at or below zero. Most trades that run 1–2 ATR
  are already scratched at break-even + 15 points (counted as small wins —
  that is where the 64% M5 win rate comes from).
- **Partial banking is roughly neutral**: +1.6% to +2.6% net at the same
  drawdown. On one price path that is inside the noise, not an edge.
- **Pure scalping does not pay.** Net is flat to lower, and drawdown rises
  from 29% to 41–50%. Scalping M5 turns that tier's net negative; the
  money moves to other tiers only because equity paths diverge.
- **M5 is the weakest tier** in every run — PF 1.11, 47% of all trades for
  7% of the profit. M30 and H1 carry the account.

### Results — the same window on real ticks (Model 4)

| Run | Net | PF | Max balance DD | Max equity DD |
|---|---|---|---|---|
| **off** (live exits) | **$13,464** | **1.38** | **21.4%** | **43.5%** |
| half (50% at +1 ATR, lock, early trail) | $13,524 | 1.37 | 35.4% | 47.2% |
| full M5 (pure scalp on M5) | $13,470 | 1.34 | 36.8% | 48.6% |

Per tier, capture off: M5 929 trades, PF 1.10, $836, **116 give-backs
(12.5%)**; M15 512, PF 1.25, $1,081, 66 give-backs; M30 325, PF 1.64,
$6,270; H1 183, PF 1.40, $3,717; H4 37, PF 1.52, $1,559.

On real ticks the give-back count doubles (spread and wicks now hit the
break-even + 15-point stop, which OHLC modelling often skipped). The 50%
partial does cut M5 give-backs from 116 to 50, **but net is unchanged and
the balance drawdown rises from 21% to 35%**. Pure M5 scalping turns the
M5 tier negative (PF 0.94, −$817).

### Verdict

**Scalps are not worth trading with this entry signal.** Across both tick
models and six settings, net profit stays within ±3% of the live build's.
Every scalping variant pays for that with more drawdown, and the pure
scalp loses money on the tier it is applied to. The live exits stay as
they are. The partial-close machinery and the per-tier report stay in this
file for future tests. The per-tier numbers point at a different question
worth testing next: **M5 is 47% of all trades for ~6% of the profit at PF
~1.10**, so removing or restricting the M5 tier may cut drawdown and costs
at little cost to profit.

---

## 48. Bottom-Up Stack EA — the M5 tier tightened

**File:** `experimental-bottomup-stack-m5-tight-vps-ea.mq5`
**Forked from:** `experimental-bottomup-stack-scalp-capture-vps-ea.mq5`
(§47), with scalp capture **off** by default, which makes it the live VPS
build (`20260858`, untouched) plus the per-tier report
**Magic number:** `20260875`

### Why

In §47 the M5 tier was 47% of all trades but made only ~6% of the profit
(profit factor 1.10 on real ticks). This build adds switchable filters that
apply **only to the M5 tier** (`M5TierOK()`, called in the entry loop for
`l == 0`). M15 and above are untouched. With every filter off it
reproduces the live build to the cent ($13,463.81).

| Input | What it requires of an M5 entry |
|---|---|
| `InpM5Enabled = false` | no M5 trades at all (the control) |
| `InpM5NeedH4` | the H4 bias itself, not the H1 stand-in |
| `InpM5NeedH1` | H1 aligned with the trade as well |
| `InpM5CloudFull` | the M5 cloud twisted the trade's way now **and** at the far end (the M1 rule) |
| `InpM5MaxCloudATR` | entry no further than X x ATR(M5) from the M5 cloud edge |
| `InpM5MaxSpread` | a tighter spread cap, in points |

### Results — GOLDm#, $100, 1:1000, real ticks, one filter at a time

**2026-01-01 → 2026-09-19 (the window the M5 problem was found in):**

| Run | Net | PF | Balance DD | Equity DD | M5 trades | M5 PF | M5 net |
|---|---|---|---|---|---|---|---|
| live (all off) | $13,464 | 1.38 | 21.4% | 43.5% | 929 | 1.10 | $836 |
| no M5 | $13,295 | **1.52** | 23.0% | 44.1% | 0 | — | — |
| **NeedH4** | $13,349 | 1.42 | 28.9% | 31.8% | 605 | **1.29** | **$1,319** |
| NeedH1 | $13,320 | 1.41 | 29.1% | 32.2% | 796 | 1.16 | $1,146 |
| CloudFull | $13,413 | 1.41 | 28.9% | 31.9% | 725 | 1.13 | $864 |
| cloud dist ≤ 2 ATR | $13,430 | 1.47 | 30.4% | 41.9% | 188 | 0.80 | −$377 |
| cloud dist ≤ 3 ATR | $9,179 | 1.22 | 55.0% | 59.4% | 344 | 0.89 | −$496 |
| cloud dist ≤ 4 ATR | $14,050 | 1.47 | 27.6% | 30.7% | 505 | 1.11 | $474 |
| spread ≤ 35 | $13,280 | 1.38 | 24.2% | 29.3% | 922 | 1.03 | $250 |

**2025-01-01 → 2026-01-01 (out of sample):**

| Run | Net | PF | Equity DD | M5 trades | M5 PF | M5 net |
|---|---|---|---|---|---|---|
| live (all off) | $14,320 | 1.88 | 29.2% | 1,547 | 1.12 | $592 |
| no M5 | $14,646 | **2.03** | **24.9%** | 0 | — | — |
| **NeedH4** | $13,941 | 1.90 | 29.8% | 1,076 | **1.22** | **$773** |
| NeedH1 | $14,785 | 1.89 | 29.5% | 1,366 | 1.07 | $338 |
| CloudFull | $13,813 | 1.85 | 30.8% | 1,167 | 1.09 | $363 |

### Reading

- **Account totals are noisy.** With 20% H4 risk and compounding from $100,
  one different early trade reshapes the whole equity path. The 3 ATR
  distance cap losing a third of the profit while 2 and 4 ATR do not is
  that noise, not a real effect. Differences of ±5% in net mean nothing.
  The M5 tier's own profit factor is the steadier measure.
- **`InpM5NeedH4` is the only filter that improved M5 in both years**
  (PF 1.10 → 1.29 and 1.12 → 1.22, about 30–35% fewer M5 trades). The trades
  it drops are the M5 entries taken on the H1 stand-in while H4 is flat,
  and they were the weak ones. It is the default here.
- **The distance cap is backwards.** M5 entries close to the cloud are
  the *worse* ones (PF 0.80 at ≤ 2 ATR). The far-from-cloud entries are
  momentum and they carry the tier.
- **Removing M5 entirely is the strongest account-level result**: profit
  factor up in both years (1.38 → 1.52, 1.88 → 2.03), net within noise
  (−1% and +2%), and 40–47% fewer trades, so less spread and commission
  paid. Tightening M5 improves the tier, but at the account level it does
  no better than dropping it.
- The spread cap (35 points) cut M5's profit factor. Gold's typical spread
  sits near that level, so it mostly removed good trades.

### Status & caveats

- Compiled clean (0 errors, 0 warnings); backtested on 2026-09-23 as above.
- One symbol (GOLDm#), one broker feed, two windows.
- **PROMOTED 2026-09-23 (user decision): the M5 tier is dropped from both
  main builds** (`InpM5Tier = false`), not tightened. The new VPS file was
  backtested on the 2026 window and reproduced the "no M5" run exactly
  ($13,294.55, PF 1.52, zero M5 entries). The pre-change builds are
  archived as the `-archived20260923` pair.
- Do not run it beside the live build on the same account and symbol.


---

## 49. M1+M2 kihon / PO3 range scalper

**File:** `experimental-m1m2-kihon-po3-scalper-ea.mq5`
**Magic number:** `20260876`

A standalone scalper, not a fork of the live build. It uses the **top-down**
model: one trade, only when every timeframe agrees. The new parts are *when*
it may trade (kihon suchi times of the day) and *where* it exits (a PO3
number). Three gates, cheapest first:

| | Gate | Question |
|---|---|---|
| 1 | **TIME** | Is the day's H1, M30 or M15 count on a kihon number? |
| 2 | **STRUCTURE** | Are M1 and M2 clear on price and chikou, and do M5–H4 agree? |
| 3 | **PRICE** | Is there room inside the PO3 range to the next level? |

### Gate 1 — kihon times on H1, M30 and M15

Each timeframe is counted from the **day open** (the D1 bar, so the broker's
own rollover). The counting is §38's, ported from `po3-levels.mq5`: inclusive,
so the candle at the open is candle 1, with `Bars()` over `[day open, now]`.
The gate is open while **any** enabled timeframe's count is within
`InpKihonTol` of a kihon number **that a trading day can reach on that
timeframe**:

| TF | candles a day | numbers used |
|---|---|---|
| H1 | ~24 | 9, 17 |
| M30 | ~48 | 9, 17, 26, 33, 42 |
| M15 | ~96 | 9, 17, 26, 33, 42, 51, 65, 76 |

The reach cap is the general form of §38's "26 trap". Without it, a tolerance
would let the gate open near the end of the day on a number the count never
gets to.

With the default `InpKihonTol = 0` the gate is open for the candle carrying
the number and nothing else: one hour for each H1 number, 30 minutes for
each M30 one, 15 minutes for each M15 one. Some of these overlap, because
M30 candle 17 and H1 candle 9 both cover 08:00–08:30. On a midnight-rollover
broker the open windows are roughly:

- H1: 08:00–09:00 and 16:00–17:00
- M30: 04:00, 08:00, 12:30, 16:00 and 20:30, 30 minutes each
- M15: 02:00, 04:00, 06:15, 08:00, 10:15, 12:30, 16:00 and 18:45, 15 minutes each

After removing overlaps that is about 4½ hours a day. Each toggle (`InpKihonH1/M30/M15`) removes one
timeframe's windows, so their effects can be tested separately. An unknown
count (history still loading) does not open the gate.

The gate applies to **entries only**. A running trade has its SL and TP on the
order, and the broker closes it at any hour.

### Gate 2 — M1 + M2 trigger, top-down confirmation

The family's `CheckAlign`, unchanged, on M1, M2, M5, M15, M30, H1 and H4, all in
the same direction. The last closed close must be beyond tenkan, kijun and the
whole cloud, and the chikou must be beyond that bar's high or low and beyond
tenkan, kijun and the cloud as they stood there. M1 is checked first because it
is the cheapest to fail. `InpAlignTop` sets the highest timeframe that has to
agree. `H4` is the full M1-to-H4 alignment, and `M2` leaves only the scalp
trigger.

Unlike §39, **M2 is required**. The build is defined by its M1+M2 trigger, so a
broker without an M2 feed fails init with a journal line instead of quietly
trading a different chain.

### Gate 3 — the PO3 range

The range is the cell between two adjacent multiples of `3^InpPO3Power`, using
the indicator's scale (`InpPO3Scale`, 1 = whole numbers). At the default power
2 that is a **9-dollar cell on gold**.

- **Target:** the next level strictly beyond the fill price in the trade's
  direction, so a price sitting on a level targets the next one. The TP is
  placed `InpTPBufferPips` (5) **in front of** it.
- **Stop:** the level one step behind, plus `InpSLBufferPips` (10) beyond it.
  It is widened to `InpMinSLPips` (20) when price is sitting on that level.
- **Veto:** skipped when the reward is under `InpMinTPPips` (20; raised to 30 below) or reward:risk
  under `InpMinRR` (1.0). A skip is journalled with the reason and the kihon
  reading.

At `InpMinRR = 1.0` this effectively means longs from the lower part of the
cell and shorts from the upper part: the trade must have more room ahead than
behind. The journal labels the target level with its real power, the same
number the indicator shows (e.g. `4374.00 (2187)`).

### Position and risk

- **One position per symbol.** Both levels ride on the order, and the EA never
  trails, never moves the stop and has no break-even. Its only upkeep is
  re-attaching a missing stop. After a restart, that stop is the position's own
  or, if it is already gone, the range stop rebuilt from the open price.
- **Sizing:** `InpRiskPct` (1%) of equity against **this trade's** stop
  distance. That distance varies with where price sits in the cell, so the
  money lost on a stop-out is the same either way.

### What it deliberately does not have

No robustness pack, no bias ladder, no cloud-bias gate, no kumo-touch exit, no
trail and no margin cap. There is also no limit on trades per kihon window: after a
TP or SL the EA can re-enter on the next minute if all three gates still pass.

### Status & caveats

- **Compiled clean in MetaEditor** (0 errors, 0 warnings) and backtested
  on 2026-09-23 with the defaults. The result is below: **it loses**.
- **The defaults are a starting point, not a result.** The power (cell size),
  both buffers, the minimum stop and the minimum rr all interact. A 9-dollar
  cell with a 1.0 rr floor admits longs only in the bottom ~3.75 dollars
  of the cell: a target of $4.75–$8.50 against a stop of $2–$4.75. Try power 3 (27) before concluding the idea does not work.
- **Full H4-to-M1 agreement plus about 4½ hours a day plus a room veto is
  very selective.** Expect few trades. `InpAlignTop` and `InpKihonTol` are the
  first two settings to loosen if a test produces too few trades to read.
- **Minimum lot versus a small account.** On GOLDm# the 0.10 minimum lot
  against a 10-dollar stop risks ~$100. A $100 test account cannot size down to
  1%, so test on a larger deposit to see the idea's real effect.
- Do not run it beside the live build on the same account and symbol.

### Results — GOLDm#, 2026-01-01 → 2026-09-19, $10,000, 1:1000, defaults

| Model | Net | PF | Trades | Won | Avg win / loss | Max balance DD |
|---|---|---|---|---|---|---|
| 1-minute OHLC | −$1,760 | 0.90 | 252 | 26.6% | $231 / −$93 | 40.4% |
| real ticks | **−$2,882** | **0.84** | 253 | 26.1% | $222 / −$94 | 45.1% |

A $10,000 deposit was used so the 1% sizing is not overridden by the
minimum lot. 588 aligned signals at kihon times were skipped by the room
check (349 no room, 239 rr too low). The entries split fairly evenly across
the three clocks: 122 on an H1 number, 149 on M30, 106 on M15.

Breaking down the 1-minute OHLC run's trades by entry rr shows where it
loses:

| entry rr | trades | won |
|---|---|---|
| < 1.5 | 44 | 50% |
| 1.5 – 2.5 | 58 | 22% |
| ≥ 2.5 | 150 | 21% |

**Most trades (60%) are rr ≥ 2.5, and those lose.** A high rr here means
price was sitting on the level behind it, so the stop fell back to the
2-dollar minimum (`InpMinSLPips` 20), which gold's normal M1 noise takes out.
The trades that had to hold a stop beyond a real distance won half the time.
The H1/M30/M15 trigger made no difference (25–28% wins on each), so the time
gate is not what is failing.

Next runs to make, in order:
`InpMinSLPips` 40–60 (or a cap on rr), `InpPO3Power = 3`,
`InpKihonGateEnabled = false` (to measure the time gate), and
`InpAlignTop = M2`. They were not run because the tester needs the local
MT5 window to be closed.

### Revision — the whole kihon candle, confluence, and breakouts

User direction after the first run: a kihon time is the **whole candle**, so a
trade can come at any minute of the H1 hour (or the M30/M15 candle). The
strongest times are when **all three** timeframes are on a number together,
and the EA should **watch for breakouts** during those times.

- **The whole candle was already the rule.** At `InpKihonTol = 0` the gate
  stays open for the full candle. The first run's entries were spread across
  every minute of the hour, not bunched at the open. The header now says so
  explicitly.
- **Confluence — `InpKihonMinTFs` (1–3, default 1).** This is how many of H1,
  M30 and M15 must be on a number at the same moment. On a midnight-rollover
  broker, **all three** coincide at 08:00–08:15 (H1 9, M30 17, M15 33) and
  16:00–16:15 (H1 17, M30 33, M15 65). The journal tags each reading with its
  count, e.g. `H1:9* M30:17* M15:33* x3`. In the first run, the 34 trades taken
  at x3 won **41%**, against 25% at x1 and 23% at x2. With wins averaging 2.4×
  the loss, 41% is profitable. The sample is small, so this needs the
  dedicated runs below.
- **Breakout entry — `InpBreakoutOnly` (default on).** On every closed M1 bar,
  whether or not a window is open and whether or not a trade is running, the
  EA records the bar on which the **M1+M2 pair turns aligned** in a
  direction: from not aligned, or from the opposite side. An entry then needs:
  - that breakout to fall **inside the current kihon window**;
  - the full chain to M5–H4 aligned the same way;
  - the PO3 room check to pass.

  Each breakout is traded **once**. The window being judged starts at the
  **latest** of the hit timeframes' window starts, i.e. when the current
  confluence began. So at x3 the breakout must come inside the 15 minutes
  where all three overlap. A breakout skipped for lack of PO3 room stays
  available for the rest of the window, in case price pulls back into room.
  `InpBreakoutOnly = false` restores the first run's behaviour: any minute the
  chain is aligned.

Compiled clean in MetaEditor (0 errors, 0 warnings). Runs to make:
breakout at x1 / x2 / x3, and state entry at x3. These are not yet backtested,
because the local MT5 window was open.

### Revision — Ichimoku structure targets (gate 2b)

User direction: the multi-timeframe read should look beyond the question
"is it broken out". It should also see where price is **moving toward**. The
example: M1 and M5 have broken out, but M15 is still inside its cloud and
heading for its SSB. The SSB becomes the target, because price will bounce
there. That only holds if M15's price and chikou are free to reach it, and M30,
H1 and H4 are free within that range too.

How it is built (`InpStructTarget`, default on):

- **The chain is walked, not just passed or failed.** `ChainWalk` reports how
  far the M1-upward alignment holds. If it reaches `InpAlignTop` (H4), the
  trade is the fully aligned case and keeps the **PO3 target**, as before.
- **Partial chain.** If it holds at least to `InpStructMinTop` (default **M5**,
  so M1+M2+M5 have broken out) but stops below the top, the first timeframe
  that fails becomes the **target timeframe**. It qualifies when:
  - its price (the fill price) is **inside its cloud**;
  - the cloud edge **ahead** is its **SSB**: for a long, SSB above SSA; for a
    short, below it.

  The TP is that SSB, less `InpTPBufferPips`.
- **"Free" means no Ichimoku structure is in the way:**
  - *Price:* on the target timeframe and every timeframe above it up to
    `InpAlignTop`, none of tenkan, kijun, SSA or SSB (last closed bar) lies
    strictly between entry and the SSB.
  - *Chikou* (`InpStructChikou`, default on): on those same timeframes, the
    chikou (the last close, plotted Kijun bars back) must be able to move the
    same distance. Its path is the column at its position plus the next
    `InpChikouPathBars − 1` columns toward the present (3 in total by
    default). The candle high (long) or low (short), and the four lines as
    they stood in those columns, must not lie on that path.
- **Stop and room are unchanged.** The stop is still the PO3 range stop
  (beyond the level behind, minimum 20 pips), and `InpMinTPPips` / `InpMinRR`
  still veto. The journal names the target: `M15 SSB 4488.20` or
  `4491.00 (9)`.
- **Breakout and kihon rules still apply.** The M1+M2 breakout must fall inside
  the kihon window, and the confluence minimum holds.
- Structure vetoes ("M30 kijun in the way", "price not in its cloud") are
  routine, so they are not journalled. Only a chain that reached a target and
  failed on room is logged.

Design choices that were not specified and are open to change:
- only the **SSB** counts as a target, not SSA or a kijun;
- only the **first** failing timeframe is read;
- the stop stays the PO3 stop rather than an Ichimoku level behind.

Compiled clean in MetaEditor (0 errors, 0 warnings). Not yet backtested.

### Revision — an SSB on a PO3 number targets the PO3 number

User direction: when the non-aligned timeframe's line **coincides with a PO3
number**, the setup is higher probability, and the **PO3 level** is the
target.

- The nearest multiple of the range step (`3^InpPO3Power`) to the SSB counts
  as coinciding when it is within **`InpStructPO3TolPips` (default 10 pips,
  one dollar on gold)** of the SSB and still ahead of entry. The target is then
  the **PO3 number**, not the SSB. The TP sits `InpTPBufferPips` in front of it
  as usual, and the journal reads e.g. `M15 SSB 4490.40 = PO3 4491.00 (9)`.
- The free-road check runs to **whichever comes first** of the SSB and the PO3
  number. If the PO3 number is just past the SSB, the SSB itself is not
  counted as an obstacle. If it is just short, that is where the road ends.
- **`InpStructNeedPO3` (default off)** trades a structure target *only* when its
  SSB sits on a PO3 number. Off, an SSB with no PO3 number near it still
  targets the SSB, so the two can be compared in a backtest.
- On the default 9-dollar grid, a one-dollar tolerance catches about 2 in 9
  SSBs by chance alone (any price is within $1 of a level 2/9 of the time).
  A real edge would show up as those trades beating that base rate. The
  tolerance and the grid are the settings to tune.

Compiled clean in MetaEditor (0 errors, 0 warnings). Not yet backtested.

### Revision — any of the four lines is a target

User direction: the target line can be **SSA, kijun, tenkan or SSB**, not only
the SSB.

- The target timeframe's target is now its **nearest line ahead of price**,
  whichever of tenkan, kijun, SSA and SSB price would reach first. The two
  SSB-only preconditions are gone: price no longer has to be inside the
  cloud, and the SSB no longer has to be the edge ahead. If the timeframe has
  no line ahead of price, there is no structure target.
- Because the target is the nearest line, none of the target timeframe's
  *own* lines can be on the road. Its chikou still has to be free, and the
  timeframes above it still have to be free on price and chikou.
- The PO3 rule from the previous revision applies to whichever line is the
  target: within `InpStructPO3TolPips` of a PO3 number, the PO3 number is the
  target. The journal reads e.g. `M15 kijun 4490.40 = PO3 4491.00 (9)`.
- The earlier sections' mentions of "the SSB" as the only target describe the
  first cut. This revision replaces them.

Compiled clean in MetaEditor (0 errors, 0 warnings). Not yet backtested.


### Revision — 30 pips minimum to the target

User direction: a move of **less than 30 pips is not worth trading** (30 pips
= 4000 → 4003 on gold). `InpMinTPPips` now defaults to **30** (was 20). It is
measured from the fill price to the **TP itself**, i.e. after the 5-pip
buffer in front of the level, so it is what the trade actually earns. The
target level therefore has to be about 35 pips away. The rule applies to every
target: PO3 levels, Ichimoku lines, and PO3 numbers on a line.

Compiled clean in MetaEditor (0 errors, 0 warnings). Not yet backtested.

### Results — the revised build (whole candle, confluence, breakouts, line targets, 30-pip minimum)

GOLDm#, $10,000, 1:1000, **real ticks**, default settings unless the variant
says otherwise. 2026 = 2026-01-01 → 2026-09-19; 2025 = the full year, out of
sample.

| Run | Window | Net | PF | Trades | Won | Max balance DD |
|---|---|---|---|---|---|---|
| **defaults** (breakout, x1, line targets on, chikou on) | 2026 | −$2,668 | 0.78 | 192 | 26.6% | 40.3% |
| **defaults** | **2025** | **+$4,846** | **1.23** | 235 | 35.7% | 13.6% |
| line targets off | 2026 | −$2,056 | 0.78 | 130 | 25.4% | 35.5% |
| line targets, chikou check off | 2026 | −$4,222 | 0.76 | 283 | 23.3% | 54.3% |
| line targets on PO3 numbers only | 2026 | −$2,138 | 0.79 | 145 | 26.2% | 35.5% |
| breakout, x3 confluence | 2026 | −$68 | 0.96 | 23 | 30.4% | 9.8% |
| **no breakout rule, x3** | 2026 | **+$661** | **1.18** | 51 | 35.3% | 11.8% |
| no breakout rule, x3 | **2025** | −$1,026 | 0.79 | 71 | 28.2% | 14.0% |
| no breakout rule, x3, min stop 40 | 2026 | +$462 | 1.16 | 46 | 41.3% | 7.3% |

Per-trade breakdown of the defaults. R is +rr for a win and −1 for a loss:

| Split | 2026 | 2025 |
|---|---|---|
| PO3 target (full chain) | 130 trades, 25% won, −15.2 R | 189, 33%, **+26.6 R** |
| Ichimoku line target | 47, 28%, −5.5 R | 32, 47%, +9.2 R |
| line on a PO3 number | 15, 33%, −1.0 R | 14, 43%, +9.6 R |
| stop ≤ 25 pips | 80, 21%, −4.2 R | 113, 25%, +13.0 R |
| stop 26–45 pips | 83, 24%, −25.1 R | 93, 46%, +31.9 R |
| stop > 45 pips | 29, 48%, +7.7 R | 29, 45%, +0.5 R |
| confluence x1 / x2 / x3 | −14.1 / −7.6 / +0.0 R | +27.7 / +17.0 / +0.8 R |

### Reading

- **Nothing holds across both years.** The defaults lose 27% in 2026 and
  gain 48% in 2025. The best 2026 variant (x3 confluence without the breakout
  rule, PF 1.18) loses in 2025 (PF 0.79). The earlier "x3 wins 41%" finding
  was a 2026 effect.
- **Line targets beat full-chain PO3 targets in both years**, per trade:
  - 2026: −0.10 R vs −0.12 R;
  - 2025: +0.41 R vs +0.14 R.

  This is the only split that points the same way twice. The sample is
  46–62 line trades per year, so treat it as a lead, not a result.
- **A line sitting on a PO3 number is not clearly better** than a plain line:
  33% vs 28% won in 2026, 43% vs 47% in 2025, on about 15 trades each.
- **The chikou check on the free road helps.** Turning it off added 91 trades
  and $1,550 of loss in 2026.
- **The breakout rule cut trades without improving them** in 2026 (x3: 23
  trades, PF 0.96, vs 51 trades, PF 1.18 without it). It was not tested
  separately in 2025.
- **2026 losses are mostly shorts.** In 2026 the defaults' shorts won 23% and
  longs 30%. In 2025 shorts won 47% and longs 33%. That reads as the year's
  trend, not a rule.
- One symbol, one broker feed, two windows. The year-to-year swing is larger
  than any filter's effect, so no default was changed on this evidence.

### Revision — week kihon clocks, and the VPS build's exits

User direction: add a kihon suchi time **for the week**, counting **H4, H1
and M30** from the first candle that opens the week. Let the **SL be the
cloud** and let the **TP run**, both as in the VPS build.

**Week clocks.** Three more clocks count from the week open (the W1 bar), so
candle 1 is the first candle that opens the week. They are capped at what five
trading days reach:

| Clock | Candles a week | Kihon numbers used |
|---|---|---|
| H4 | ~30 | 9, 17, 26 |
| H1 | ~120 | 9 … 76 |
| M30 | ~240 | 9 … 226 |

They sit alongside the day clocks (`InpKihonWeekH4/H1/M30`). The gate is open
when `InpKihonMinTFs` of the six clocks are on a number (now 1–6; default 1,
so any one opens it). The journal tags week readings with a `w`, e.g.
`wH4:17*`.

**VPS exits (`InpExitMode = EXIT_VPS`, the new default).** These are ported
from the live build's `InCloudTouch` and `ManageLevelProtection`.

- **Stop = the cloud.** The trade closes when the bid (long) or ask (short)
  touches the **exit timeframe's cloud**. By the VPS rule, the exit timeframe
  is the **highest timeframe aligned at entry**: H4 for a full-chain trade,
  M5–H1 for a partial-chain (line-target) trade. `InpExitCloudTF` can fix it
  instead. The exit timeframe is written into the position comment
  (`PO3 Scalp Buy H4`) so a restart finds it.
- **No take profit.** Profit is protected the way the live build does it:
  - break-even (entry + 15 points) at +1 ATR;
  - then a chandelier 1 ATR behind the peak from +2 ATR;
  - on an H1/H4 exit timeframe, both arm at +0.5 ATR;
  - an **8 × ATR disaster stop** on the order, re-attached if it goes
    missing.
- **Sizing.** The risk is 1% of equity against the **distance to the exit
  cloud at entry**, floored at `InpMinSLPips`. An entry already touching that
  cloud is skipped.
- **Targets become a room filter.** The PO3/line target is still worked out,
  but only vetoes entries with less than `InpMinTPPips` (30) of room. No TP is
  attached and the reward:risk check is not used.
- `InpExitMode = EXIT_TARGET` restores the fixed TP and PO3 stop.

### Results — week clocks + VPS exits

GOLDm#, $10,000, 1:1000, real ticks, defaults.

| Exits | Window | Net | PF | Trades | Won | Avg win / loss | Max balance DD |
|---|---|---|---|---|---|---|---|
| **VPS** | 2026 | **+$70** | 1.03 | 120 | 60.8% | $31 / −$47 | 4.6% |
| **VPS** | 2025 | **+$910** | 1.39 | 143 | 72.7% | $31 / −$59 | 4.6% |
| target | 2026 | −$2,846 | 0.82 | 259 | 25.9% | $191 / −$81 | 46.6% |
| target | 2025 | +$7,761 | 1.22 | 350 | 34.3% | $357 / −$153 | 20.0% |

VPS-mode trades, by exit timeframe and by how they closed:

| Split | 2026 | 2025 |
|---|---|---|
| H4 exit (full chain) | 59 trades, 54% won, **+$302** | 76, 76%, **+$1,076** |
| H1 exit | 16, 75%, +$42 | 28, 71%, +$269 |
| M30 exit | 7, 57%, +$63 | 10, 60%, −$227 |
| M15 exit | 12, 58%, +$73 | 8, 75%, −$9 |
| **M5 exit** | 26, 54%, **−$410** | 21, 57%, **−$200** |
| closed by the cloud touch | 27, 0% won, −$2,212 | 25, 0%, −$2,294 |
| closed by BE / trail / disaster | 93, 74%, +$2,283 | 118, 86%, +$3,204 |
| longs / shorts | +$217 / −$146 | +$1,561 / −$652 |

### Reading

- **The VPS exits make money in both years, the first version of this
  scalper to do so,** and with a tenth of the drawdown (4.6% vs 20–47%). The
  profit is small: +0.7% and +9% on the year. Most trades are closed early by
  the BE or trail stop for about $31, and every cloud-touch exit is a full
  loss of about $85.
- **The stop is wide.** The median distance to the exit cloud at entry was
  848 pips in 2026 and 417 in 2025 (the H4 cloud on most trades), so 1% risk
  buys small lots. That is why the dollar figures are small next to target
  mode.
- **Consistent in both years:**
  - full-chain trades exiting on the **H4 cloud are the profit**;
  - trades exiting on the **M5 cloud lose**;
  - shorts lose;
  - partial-chain (line-target) trades are net negative (−$232 and −$166),
    which reverses the small lead line targets showed in target mode.
- **Target mode still swings** from −28% to +78% between the years. With the
  week clocks added it trades more (259 and 350 trades) but reads the same as
  before.
- Next to try: drop the M5-exit trades (`InpStructMinTop = M15`), or fix the
  exit cloud at H1 (`InpExitCloudTF`) to shorten the stop on full-chain
  trades.

Compiled clean in MetaEditor (0 errors, 0 warnings).

### Revision — a pullback entry mode, and a 2024 test

User direction, after the recommendation to trade the lower timeframes *with*
the higher trend rather than fade it: build a **pullback mode** and backtest
**2024–2026**.

**`InpEntryMode`:** `ENTRY_BREAKOUT` (default, everything above), `ENTRY_PULLBACK`,
or `ENTRY_BOTH` (pullback checked first; still one position per symbol).
A pullback entry needs:

1. **Trend:** H4 aligned (`CheckAlign`, price and chikou), and H1 aligned the
   same way (`InpPBNeedH1`, default on).
2. **A real counter move:** M1+M2 aligned *against* the trend at some bar
   within the last `InpPBLookbackMins` (30) minutes.
3. **A level:** the extreme of the M1 bars in that window (the low for a
   long) within `InpPBLevelTolPips` (15) of a PO3 number (the 3^power grid),
   or of a tenkan, kijun, SSA or SSB on M5, M15, M30 or H1.
4. **The turn:** M1+M2 turning back *with* the trend inside a kihon window.
   This is the same breakout tracking the breakout entry uses, once per turn.

Exits:
- a hard stop `InpSLBufferPips` beyond the pullback extreme (at least
  `InpMinSLPips`, skipped beyond `InpPBMaxSLPips` = 150);
- no take profit, and no cloud-touch exit, since the dip usually sits in a
  lower cloud;
- the VPS build's BE and chandelier, on `InpPBManageTF`'s ATR (M15).

The position comment carries ` PB ` so a restart manages it the same way.

### Results — 2024–2026, VPS exits

GOLDm#, $10,000, 1:1000, real ticks. 2026 runs to 09-19.

| Entry | 2024 | 2025 | 2026 |
|---|---|---|---|
| **breakout** (default) | **+$680**, PF 1.38, 115 trades, 5.0% DD | **+$910**, PF 1.39, 143, 4.6% | **+$70**, PF 1.03, 120, 4.6% |
| pullback | −$14, PF 0.98, 26 trades | −$28, PF 0.97, 23 | −$588, PF 0.00, 8 |
| both | +$535, PF 1.24, 120 | +$567, PF 1.20, 150 | −$132, PF 0.95, 122 |
| pullback, managed on H1 ATR | +$116, PF 1.11, 26 | −$334, PF 0.59, 23 | −$588, PF 0.00, 8 |

### Reading

- **The breakout entry with VPS exits is profitable in all three years.** 2024
  is a year it was never tuned on. PF runs 1.38 / 1.39 / 1.03 at about 5%
  drawdown. It is still small money (+7%, +9%, +0.7% a year at 1% risk), but
  it is the first setting of this scalper to hold up across three windows.
- **The pullback mode has no edge.** It loses slightly in every year on very
  few trades. Its losers take the full swing stop (about −$80 to −$100),
  while BE and the trail close its winners early (about $55–61, and around $0
  in 2026). Managing on H1's wider ATR does not fix it. Adding it to the
  breakout lowers the result in all three years.
- The levels the dips reached were mostly PO3 numbers (29 of 57 trades),
  then SSA and tenkan.
- **The default stays `ENTRY_BREAKOUT`.** The pullback mode is kept, off, for
  further work. The next lever would be its exit (a target at the prior swing
  extreme instead of BE/trail), not more entry filters.

Compiled clean in MetaEditor (0 errors, 0 warnings).

### Revision — pullback with a swing-target TP

User direction: try the pullback with a **swing target** as the TP.

**`InpPBExit`** (default now `PB_EXIT_SWING`; `PB_EXIT_TRAIL` is the BE +
chandelier version above):
- The TP is the extreme the dip came **from**: the highest high (long) or
  lowest low (short) of the last `InpPBSwingBars` (60) M1 bars, placed
  `InpTPBufferPips` in front of it.
- The swing stop beyond the dip stays. There is no BE and no trail; both
  levels ride on the order.
- Skipped when the target is under `InpMinTPPips` (30), or under
  `InpPBMinRR` × the stop (0 = off).

GOLDm#, $10,000, real ticks, `InpEntryMode = ENTRY_PULLBACK`:

| Variant | 2024 | 2025 | 2026 |
|---|---|---|---|
| swing TP, 60-bar swing, 30-min lookback | −$234, PF 0.25, 4 trades | +$90, PF 1.44, 9 | −$310, PF 0.22, 8 |
| … plus rr ≥ 1.0 | +$3, 2 trades | +$104, 1 | −$299, 3 |
| swing TP, 240-bar swing, 60-min lookback | −$127, PF 0.89, 34 | −$888, PF 0.49, 41 | −$379, PF 0.45, 11 |

### Reading

- **The swing target does not rescue the pullback.** At the default windows it
  finds only 1–9 trades a year. With the windows widened it loses in every year
  (PF 0.45–0.89).
- **The geometry is against it.** The stop sits beyond the dip, typically
  30–130 pips away. The swing the dip came from is usually close, so the target
  is often under 30 pips and the trade is skipped. The trades that are left
  win about $38–44 against losses of about $100. A 56–68% win rate cannot
  carry that.
- Across trail exits and swing targets, the pullback entry has now lost in
  every configuration tried over 2024–2026. **Conclusion: no edge in this
  form. `InpEntryMode` stays `ENTRY_BREAKOUT`.** The code is kept, off, in
  case a different pullback definition is wanted later, e.g. a tighter stop
  at the level itself rather than at the dip's extreme.

Compiled clean in MetaEditor (0 errors, 0 warnings).

---

## 50. The live logic, tier by tier, over 2024–2026 at $100

**File:** `experimental-bottomup-stack-m5-tight-vps-ea.mq5` (the §48 build)
**Magic number:** `20260875`

User direction: stop adding tiers. Simulate the live build with only its
profitable tiers, H4 first, over **2024, 2025 and 2026**, with the VPS
build's risk regime and a **$100** start.

**Method.** The §48 build with `InpM5Enabled = false` reproduces the live VPS
build to the cent: the 2026 run below returns $13,294.55, the §48 figure.
This build gained four tier switches, `InpTierM15/M30/H1/H4` (all on by
default, so behaviour is unchanged). A tier switched off never opens, and
the scan moves on to the next tier down. The risk regime is the live one:
- tier 1 (< $7k): M15 1% / M30 5% / H1 10% / H4 20%;
- then halved to 13k;
- then 0.1 / 0.2 / 1 / 2% above 13k.

The live VPS file was not touched.

GOLDm#, 1:1000, **real ticks**, each year run separately. 2026 runs to 09-19.
The 2024 runs load 2023 history for warm-up (27M ticks), so the data is
complete.

### $100 start

| Tiers | 2024 | 2025 | 2026 |
|---|---|---|---|
| **live** (M15+M30+H1+H4) | **ruin**: −$100.72, stopped out 2024-08-02 | +$14,646, PF 2.03 | +$13,295, PF 1.52 |
| H4+H1+M30 | **ruin**: −$99.99 | +$14,188, PF 2.24 | +$13,378, PF 1.61 |
| H4+H1 | **ruin**: −$99.93 | +$13,176, PF 3.44 | +$226, PF 1.03 (92% DD) |
| H4 only | −$44, PF 0.89, 87% DD | +$303, PF 1.11 | +$76, PF 1.11 |

### 2024 at $10,000 (no minimum-lot distortion)

| Tiers | Net | PF | Max DD |
|---|---|---|---|
| live | +$4,973 | 1.09 | 55.4% |
| H4+H1+M30 | +$4,645 | 1.10 | 52.3% |

### Per tier, from the live runs

| Tier | 2024 ($10k) | 2025 ($100) | 2026 ($100) |
|---|---|---|---|
| **H4** | **+$6,812, PF 2.03** | +$3,965, PF 2.13 | +$1,813, PF 1.61 |
| **H1** | +$1,397, PF 1.08 | +$5,172, PF 2.50 | +$4,495, PF 1.53 |
| M30 | **−$2,137, PF 0.90** | +$4,612, PF 2.00 | +$5,917, PF 1.62 |
| M15 | **−$1,098, PF 0.87** | +$925, PF 1.36 | +$1,070, PF 1.25 |

### Reading

- **At $100, 2024 ruins every combination that includes the H1 tier.** That
  includes the live build, which is stopped out on 2024-08-02. H4 alone
  survives, but only just (87% drawdown). The data is complete, so this is a
  real out-of-sample warning for the live build.
- **The ruin is mostly the account size.** The same 2024 at $10,000 makes
  +$4,973 (PF 1.09), though with a 55% drawdown. At $100, GOLDm#'s 0.10
  minimum lot and the 20% / 10% tier-1 risk on H4 / H1 mean an early losing
  run leaves the account unable to size down. The last two positions stopped
  out were both 0.10 lots.
- **H4 and H1 are the only tiers profitable in all three years.** M30 and M15
  lost in 2024 and won in 2025–26. M15 has the lowest PF of the four tiers
  every year.
- **But H4+H1 alone is not the best account.** In 2026 it made only $226 at a
  92% drawdown. The M30 tier adds most of the 2025–26 compounding.
  **H4+H1+M30 (dropping M15) matched or beat the live build in 2025 and 2026**
  (+$14,188 / +$13,378, PF 2.24 / 1.61 vs 2.03 / 1.52) with fewer trades. It
  was ruined in 2024 at $100 like the live build, and at $10k made about the
  same as live.
- **H4 alone is too slow to compound from $100** (37–67 trades a year,
  +$76 to +$303).
- Each year was run separately from $100. Compounding and the drop from 20%
  to 10% to 2% H4 risk at $7k and $13k make each run strongly path-dependent,
  so differences of a few percent mean nothing. The 2024 ruin and the per-tier
  signs are the robust findings.

## 51. PO3 sweep rejection — a basic false-break test

**File:** `experimental-po3-sweep-rejection-ea.mq5`
**Magic number:** `20260877`

A standalone EA, not a fork of the stack. It tests the user's reading of
Hopi's PO3 dealing ranges on gold, one rule at a time, before any of it goes
near the live logic.

**The reading.** When price breaks a PO3 level, a close beyond it decides
nothing: price often passes the level, runs to the next small level, and is
rejected. It usually does not reach the **midpoint of the next range**. The
user reads the rejection from the candles; the build approximates that with a
turtle soup or an engulfing candle on M1/M5. The minimum range gold plays out
is a 3, New York usually a 9 or a 27, and red news a 27; the higher the power,
the stronger the level.

### The rule

On a 27 range (`InpLevelPower = 3`), level 4077, next range 4077–4104:

| Price | Meaning |
|---|---|
| 4090.5 | **Acceptance line**, `InpAcceptPct` (50) of the next range. A signal-TF close beyond it = a real break |
| 4077–4090.5 | **Sweep zone**, undecided |
| 4077 | **Level**. A close back through it on a rejection bar = a **rejection** |

A sweep starts when a closed bar trades through a level that the bar before
closed on the other side of. It ends:

- **accepted** — a close beyond the acceptance line;
- **rejected** — a close back through the level on a bar where the sweep took
  out the prior `InpTSLookback`-bar extreme (**turtle soup**), or the bar
  engulfs the previous bar's body (**engulfing**), per `InpPattern`;
- **expired** — neither within `InpSweepMaxBars` bars.

The level's **grade** (27, 81, 243, ... — the highest power of three it
divides by, the `po3-levels.mq5` arithmetic) is recorded with every sweep, so
"the higher the power, the stronger the level" can be read straight off the
results.

### The trade

A rejection opens one market order against the sweep: the stop
`InpStopBufferPts` beyond the acceptance line (price there means the break was
real), the target `InpTPPct` (100) of a range back through the level, skipped
below `InpMinRR` (1.0). Filters: `InpBias` (default H4, the last closed close
beyond the cloud in the trade's direction — a fade is taken only against a
counter-trend pop, which is the side §7's evidence favours), a server-hour
session window, and a spread cap. One position at a time; no break-even or
trail.

### Measurement

Every resolved sweep is written to `po3-sweep-<symbol>.csv` in the terminal's
**common** Files folder: start/end time, side, level, grade, acceptance line,
extreme, overshoot as % of a range, bars, outcome, pattern, start hour,
traded. `OnDeinit` prints, per grade, the sweeps, accepted / rejected /
expired counts and the average overshoot of rejected sweeps. With
`InpTrade = false` the EA is only a measurement.

Questions to answer from the first run: what share of 27/81/243 breaks are
rejected versus accepted; whether the rejected ones really stay short of the
midpoint; whether New York hours (start hour) differ; and whether
the rejection trade makes money with and without the bias.

### Caveats

- Compiled and backtested in the local Bottles MT5 install (results below).
- **The turtle soup test is loose when the level sits beyond the prior
  extreme**: crossing the level then takes out the extreme by definition, so
  any close back through the level qualifies. The engulfing-only setting is
  the stricter read.
- A sweep that closes back through the level **without** a pattern stays open
  and can still reject later or expire.
- Levels are fixed multiples of `3^InpLevelPower` scaled by `InpPO3Scale`, as
  in the indicator; check they line up with `po3-levels.mq5` on the chart
  before reading results.

### Backtests

GOLDm#, **real ticks**, $10,000, 1% risk, M5 chart, compiled clean (0
errors, 0 warnings). 2024 and 2025 are full years; 2026 runs to 09-19. The
first eight rows use the original defaults (all hours, either pattern, H4
bias, 27 levels on M5) with one input changed per row.

| Setting | 2024 | 2025 | 2026 |
|---|---|---|---|
| defaults | −$486, PF 0.95 | +$7,759, PF 1.27 | +$1,300, PF 1.03, 36% DD |
| no bias | −$2,593, PF 0.80 | +$2,303, PF 1.06 | −$4,516, PF 0.93, 55% DD |
| H1 bias | −$666, PF 0.92 | +$7,958, PF 1.31 | −$1,397, PF 0.96 |
| engulfing only | −$673, PF 0.92 | +$8,598, PF 1.45 | +$2,561, PF 1.13 |
| New York 15–20 server | +$1,130, PF 1.17 | +$3,225, PF 1.29 | +$1,280, PF 1.10 |
| M1 signals | +$247, PF 1.02 | +$2,633, PF 1.07 | −$1,555, PF 0.98, 51% DD |
| 81 levels | +$17, PF 1.01 (22 trades) | +$895, PF 1.17 | +$333, PF 1.03 |
| 9 levels | −$3,948, PF 0.87 | −$3,175, PF 0.94 | −$3,293, PF 0.91 |
| **New York + engulfing** (new default) | **+$584, PF 1.14, 12% DD** | **+$4,453, PF 1.85, 9% DD** | **+$974, PF 1.20, 7% DD** |
| New York + engulfing, no bias | −$2,134, PF 0.66 | +$1,319, PF 1.14 | +$1,410, PF 1.15 |

**What the sweeps did** (27 levels on M5, every sweep, not only traded ones):

| Year | 27-level sweeps | Accepted (past the midpoint) | Rejected (turtle soup or engulfing) | Avg overshoot of a rejected sweep |
|---|---|---|---|---|
| 2024 | 1,498 | 4% | 74% | 8% of a range |
| 2025 | 2,891 | 14% | 70% | 13% |
| 2026 | 3,946 | 26% | 65% | 20% |

### Reading

- **The midpoint rule holds as a description.** Most breaks of a 27 level
  never close past the next range's midpoint, and the rejected ones turn
  early, 8–20% of a range past the level. Acceptance grows with volatility,
  from 4% in 2024 to 26% in 2026.
- **A rejection alone is not an edge.** Traded at all hours, the rejection
  wins about 40% at R:R ≥ 1 and roughly breaks even. The turtle soup test is
  too loose (see caveats); engulfing-only is better in 2025 and 2026.
- **New York is where it works.** It is the only single change profitable in
  all three years, and with engulfing it is the only setting profitable every
  year at a low drawdown. Sweeps are most frequent at 15–18 server time and
  are *accepted* there most often (about 60% rejected against 65–70% in other
  hours), which fits the user's note that New York plays out bigger ranges.
  The trades that survive the filter are the fewer, larger moves.
- **The cloud bias is required.** Removing it turns every good setting into a
  loser in at least one year (New York + engulfing: 2024 goes from +$584 to
  −$2,134). This agrees with §7: fade a pop only against the trend.
- **The level's power made no difference.** 27, 81 and 243 levels were
  rejected at the same rate in every year (65–74%), and 2187 was, if
  anything, accepted *more* often. On this measure a higher power is not a
  stronger level. Samples above 243 are small.
- **9 ranges lose every year**, which matches "the minimum is a 3, New York is
  a 9 or 27": a 9 range is noise on M5 at these prices. **81 ranges** are
  flat with few trades.
- **Sample size.** The best setting trades 73–110 times a year, so each year's
  PF has a wide error band. Treat it as a lead worth combining with the stack,
  not a finished system.
- **The session window is in server hours** (GOLDm# broker, GMT+3 in summer),
  so 15–20 is New York there and must be re-set for another broker or
  across DST changes.

## 52. Unraided liquidity — part of the PO3 levels indicator

**File:** `po3-levels.mq5` (indicator, no magic number) — the
"Unraided liquidity" input group

The PO3 levels indicator (§38) also marks the swing highs and lows that price
has not yet traded through — the resting liquidity a sweep is expected to
take — as a ray from the tip of the wick to the right edge, **light blue**
for highs (`InpLiqHighColor`, `clrLightSkyBlue`) and **purple** for lows
(`InpLiqLowColor`, `clrMediumPurple`), at width 2 (`InpLiqWidth`), level with the medium PO3 lines (729, 2187) so they
stand out from the thin fine grids. When a level is raided its line is
removed. It was first written as a separate `unraided-liquidity.mq5`, then
folded into `po3-levels.mq5` so the levels, the kihon counts and the
liquidity come from one indicator on one chart.

**The swing.** A fractal with a wider window: a high is a swing when it stands
above the `InpLiqLeft` candles before it and the `InpLiqRight` candles after
it, both 6 by default (a Williams fractal is 2 and 2). Ties are settled one
way so equal highs give one line, not two: the swing must be *strictly* above
its left side but only *as high as* its right side, so of a run of equal highs
the oldest is the swing. A swing is confirmed only once all its right-hand
candles have closed, so a line never appears and then disappears because the
swing failed.

**The raid.** `InpLiqRaid = LIQ_RAID_WICK` (default): any later wick trading
*beyond* the level — matching it is not a raid, equal highs stay liquidity.
This is read off the live candle, so a line goes the moment price trades
through. `LIQ_RAID_CLOSE`: a closed candle beyond the level; the live candle
is ignored until it closes.

**The timeframe.** `InpLiqTF = PERIOD_CURRENT` follows the chart. Any other
value locks the swings (and the raid check) to that timeframe on every chart.
When the locked timeframe is higher than the chart's, the line starts at the
chart candle inside the locked candle that printed the extreme
(`InpLiqSnap`), so it sits on the wick you can see rather than on the locked
candle's open.

**Scope.** `InpLiqLookback` (100) candles of the source timeframe are
searched. One newest-to-oldest pass carries the furthest price traded since
each candle, so every swing's raided/unraided state is settled in the same
pass. It is gated: a rescan runs only when a source candle opens (a swing
confirms, or a close raid lands) or price trades beyond the nearest unraided
level; any other tick costs three reads. The lines are `PO3_U`
objects, a sub-prefix no other sweep in the indicator matches. Hovering a line
shows its price, timeframe and swing time. `InpShowLiq` turns the whole
feature off.

**The price beside each swing.** `InpLiqValues` (on by default) writes each
unraided level's price, and the last raided high's and low's, at its
wick, in the line's colour: above a high and
below a low, so it sits clear of the candles that made the swing. The size
follows the PO3 labels (`InpFontSize`); the face is lighter (`InpLiqFont`,
Segoe UI Light by default) so it reads as a note on the line, not a level of
its own. The text is a `PO3_U…_V` object, pruned with its line when the level
is raided (`PO3_UR…V` for the dashed ones, swept with their dashes).

**The last raided level.** `InpLiqLastRaid` (on by default) keeps the most
recently raided high and the most recently raided low on the chart as a
**dashed** line in the same colour and width, running from the wick to the
candle that raided it (on a locked higher timeframe, the chart candle inside
it that went beyond, or closed beyond for a close raid). "Most recent" is by
the raid candle; when one candle takes several levels, the furthest one is
kept, since price reached it last. Only swings inside the lookback count.
MT5 renders a dashed style **only at width 1**, so at width 1 it is one native
dashed line; wider, it is a row of short solid segments at `InpLiqWidth`,
cut to about 12 px on and 8 px off at the chart's zoom (never shorter than one
bar, never more than 150 dashes) and re-cut when the zoom changes. These are
`PO3_UR` objects; the tooltip gives the level, timeframe, swing and raid
times.

**Lighter redraws (same change).** Three costs elsewhere in the indicator were
cut at the same time, with nothing on the chart changing:

- a price step used to delete and recreate every PO3 line; the rebuild now
  diffs against the last pass, restyling the lines still in the window and
  deleting only the ones that left it;
- a new bar used to trigger that full rebuild just to move the labels; now it
  only slides the labels to the new bar;
- the candle countdown and the session timer set their fixed properties once,
  when created, and afterwards rewrite only the text (and position or colour).

## 53. Liquidity target — take profit at the highest clear unraided level

**File:** `experimental-bottomup-stack-liquidity-target-vps-ea.mq5`
**Magic number:** `20260878`

A fork of the **live VPS build** as it stands on 2026-09-23 (M1-strict cloud
bias, robustness pack, M5 tier off). Entries, bias gates, risk and every
existing exit are the live build's byte for byte. The one addition joins the
live logic to the unraided liquidity of §52: **on the breakout — the moment a
tier's chain aligns and the trade opens — the trade is given a take profit at
an unraided liquidity level.**

### The target

- **Liquidity** is found with the `po3-levels` rules of §52, ported into the
  EA: a swing high stands *strictly* above the `InpLiqLeft` (6) candles before
  it and *at least as high as* the `InpLiqRight` (6) candles after it, within
  the last `InpLiqLookback` (100) candles; lows mirror it. A swing is
  **unraided** while no later wick has traded *beyond* it, the live candle
  included, so a level taken out this minute is no longer a target.
- A **long targets an unraided high** above price, a **short an unraided low**
  below it — the resting stops the move is expected to run into.
- **The highest clear timeframe supplies it.** A timeframe is **clear** when
  it has **broken out**: its last closed price *and* its chikou (that close,
  plotted Kijun bars back) are both beyond the cloud in the trade's
  direction. The stack M1, M5, M15, M30, H1, H4 is climbed from M1 and stops
  at the first timeframe that is not clear. Example: M1, M5 and M15 have
  broken out but M30 is still in its cloud, so M15 is the highest clear
  timeframe and the **nearest** unraided M15 level beyond the entry is the
  target. The test is the cloud half of `CheckAlign` (no tenkan/kijun), and
  the traded tier's chain passed `CheckAlign`, so the target timeframe is
  always the tier's own or higher — an M15 trade whose M30 and H1 have also
  broken out targets H1 liquidity. The level only has to clear the broker's
  minimum stop distance.
- **TP** = the level, pulled `InpLiqTPOffsetPoints` (0) toward price. At 0 the
  TP fills when price *matches* the level, a hair before the raid itself
  (which needs price to trade beyond).
- **No unraided level on that timeframe** (price is beyond every swing in
  the lookback): by default the trade opens without a TP, exactly as the
  live build does. Lower timeframes are not tried. `InpLiqNeedTarget = true` skips that tier instead, and
  the tier loop goes on to the next lower tier, which may then open — so with
  it on, the consolidation rule can open a smaller tier where live would have
  opened a larger one.

The target is fixed at entry and never moved; a restart leaves it on the
position.

### Interaction with the live exits

The target is **additive**: the kumo-touch exit, the (off by default)
rejection exit, break-even, the chandelier trail and the 8 x ATR disaster stop
all still run, so the TP can only shorten a trade. The live build calls
`PositionModify(ticket, sl, 0)`, which would strip a TP on the first BE,
trail or disaster-stop repair; here every modify passes the position's
current TP back in (the same fix §44 needed). The entry journal line and push
now end in `target <TF> <level>` or `target <TF> none`.

`InpLiqTarget = false` reproduces the live build exactly.

### Status

Compiled clean in MetaEditor (0 errors, 0 warnings). **Not yet
backtested.** The questions for the tester: how often each timeframe supplies
the target, how often the TP is hit before the kumo-touch exit, and whether
cutting the H1/H4 runners at the target costs more of the trend tail than it
saves on trades that reverse after taking the liquidity.

## 54. M5-base stack — alignment from M5 up to H4

**File:** `experimental-bottomup-stack-m5-base-vps-ea.mq5`
**Magic number:** `20260879`

A fork of the **live VPS build** as it stands on 2026-09-23 (M1-strict cloud
bias, robustness pack, M5 tier off). The one change: **the bottom-up stack
starts at M5, not M1.** M1 takes no part in alignment.

| Tier | Live build needs | This build needs |
|---|---|---|
| M15 | M1 + M5 + M15 | M5 + M15 |
| M30 | M1 … M30 | M5 … M30 |
| H1 | M1 … H1 | M5 … H1 |
| H4 | M1 … H4 | M5 … H4 |

M5 alone never trades; it is only the start of the stack, as M1 was.
With the M5 tier already off in the live build, the tier set is unchanged
(M15, M30, H1, H4). The difference is that no entry has to wait for M1 to line
up, so the question is whether M1's agreement was filtering out bad entries or
only delaying good ones.

**The cloud gate** stays the live one: the tier's timeframe and the one below
it, future cloud only. Live applies the strict M1 rule (current *and* future
cloud) to no tier since the M5 tier was dropped, so nothing is lost by default.
`InpBaseCloudFull` (off) moves that rule onto the new base: the M15 tier then
needs M5 twisted its way at both the current bar and the far end of the
future cloud.

**Unchanged:** H4 bias with the H1 stand-in, the D1 filter on the H4 tier,
risk tiers, disaster stop, break-even, chandelier trail, kumo-touch exit and
the robustness pack. The loop is still paced by closed M1 bars, so exits are
checked as often as live. The M1 Ichimoku handle is still created but no
longer read for entries. The parent's header comment is kept below a new
experiment banner.

Compiled clean in MetaEditor (0 errors, 0 warnings).

### Results (2026-09-24): worse than the live build, do not promote

GOLDm# (XMGlobal-MT5 5, Micro: 1 lot = 1 oz, 0.1 lot minimum), $100,
1:1000, real ticks, default inputs, each year separately. The user ran it
under the name `earthly-ea` (source identical to this file). Figures are
rebuilt from the tester log: 4,588 positions, summing exactly to each run's
final balance. Drawdown is on closed trades.

| Year | Live build (§48/§50) | M5 base |
|---|---|---|
| 2024 | ruined, 2024-08-02 | **ruined, 2024-07-02** ($401 → $0.43), PF 0.92 |
| 2025 | +$14,646, PF 2.03, 25% equity DD | +$13,990, PF 1.89, **96% DD** ($1,977 → $79, Jun–Aug) |
| 2026 to 09-19 | +$13,295, PF 1.52, 44% equity DD | +$14,196, PF 1.36, **63% DD** ($10,333 → $3,868) |

Per tier (trades, PF): 2026 M15 724 / 1.17, M30 427 / 1.33, H1 224 / 1.36,
H4 42 / 2.02. 2025 M15 1,160 / 1.46, M30 628 / 1.71, H1 316 / 2.22, H4 67 /
2.15. 2024 M15 0.92, M30 0.93, H1 1.12, H4 0.69.

**Reading.** Without M1 in the chain, about a third more trades get through
(2026: 1,417 against about 1,060) at a lower profit factor. Net profit is
about the same, but the drawdowns are far deeper, and 2025 came within $79 of
ruin. M1's agreement was filtering out weak entries, not just delaying good
ones. The live build stays.

## 55. M5-base, keep tiers — a bigger tier no longer closes the smaller ones

**File:** `experimental-bottomup-stack-m5-base-keep-tiers-vps-ea.mq5`
**Magic number:** `20260880`

A fork of the M5-base stack (§54). The live family runs **one position per
symbol**: when several tiers align only the largest opens, and any smaller
tier still running is closed ("superseded"). This build drops that
consolidation. With `InpKeepLowerTiers` on (the default):

- **Every aligned flat tier opens on the same bar.** If M15 and M30 align
  together, both open, each with its own risk % and its own comment.
- **Nothing is superseded.** A running M15 trade keeps going when M30 (or
  H1, H4) opens, and leaves only through its own exits: cloud touch on M15,
  break-even, trail or disaster stop.
- A tier that is already in a trade still does not open a second one; it is
  one position per tier, so at most four per symbol (M15, M30, H1, H4).

**Exposure.** Risk is still sized per tier, but the positions now stack: in
the tier-1 regime (equity below $7000) M15 1% + M30 5% + H1 10% + H4 20% can
all be open at once, 36% of equity against the 2 × ATR reference distance.
The per-order margin cap (80% of free margin) is applied to each order in
turn, so later orders on a busy bar may be cut down.

**Account type.** It needs a **hedging** account: on a netting account the
tiers would merge into one position. Tiers can also end up on opposite sides
(for example, a lower tier opening on the H1 stand-in against an older H4
trade after H4 goes flat). The live build could do this too, but only while
no higher tier fired.

`InpKeepLowerTiers = false` reproduces §54 exactly. Everything else (entries,
cloud gate, bias, risk %, exits) is §54's.

**Result (user report, 2026-09-24): detrimental.** The EA did not perform
well; keeping the lower tiers open alongside the bigger one made it worse than
the M5 base. The one-position-per-symbol supersede rule stays. Do not promote.

Compiled clean in MetaEditor (0 errors, 0 warnings). The questions it was
built to answer: whether the lower-tier trades that used to be
cut at supersede add profit or just add drawdown on top of the higher tier,
and how deep the drawdown goes with 36% stacked.

## 56. M5-base, risk x1.25 — the same stack at a quarter more risk

**File:** `experimental-bottomup-stack-m5-base-risk125-vps-ea.mq5`
**Magic number:** `20260881`

A fork of the M5-base stack (§54), written after the keep-tiers fork (§55)
proved detrimental. The one change: **every risk % is multiplied by 1.25**,
in every tier and every regime.

| Tier | Regime 1 (< $7000) | Regime 2 ($7000–$13000) | Regime 3 ($13000+) |
|---|---|---|---|
| M5 (never trades) | 1 → 1.25 | 0.5 → 0.625 | 0.1 → 0.125 |
| M15 | 1 → 1.25 | 0.5 → 0.625 | 0.1 → 0.125 |
| M30 | 5 → 6.25 | 2.5 → 3.125 | 0.2 → 0.25 |
| H1 | 10 → 12.5 | 5 → 6.25 | 1 → 1.25 |
| H4 | 20 → 25 | 10 → 12.5 | 2 → 2.5 |

**Unchanged:** the regime thresholds ($7000 and $13000), the sizing distance
(ATR × 2, the reference the % is measured against), the 80% free-margin cap,
and everything about entries and exits. Since there is still one position per
symbol, the most at risk at once is the H4 tier's 25% in regime 1 (was 20%).
The margin cap can trim the larger H1/H4 orders on a small account, so the
real increase there may be less than 25%.

The risk figures in the parent's header and `LevelRiskPct` comments are left
as the parent's; a new banner at the top gives the x1.25 values.

Compiled clean in MetaEditor (0 errors, 0 warnings). **Not yet backtested.**
Compare against §54 on the same period: net profit should rise roughly in
proportion, and the question is how much the drawdown grows with it.

## 57. M5-base, five equity regimes

**File:** `experimental-bottomup-stack-m5-base-risk125-5regime-vps-ea.mq5`
**Magic number:** `20260882`

A fork of the risk ×1.25 build (§56). The change is to sizing only: **five
equity regimes instead of three.** The old $13000+ regime is split at $17000
and $20000, and each new regime is half the one before.

| Tier | < $7000 | $7000–$13000 | $13000–$17000 | $17000–$20000 | $20000+ |
|---|---|---|---|---|---|
| M15 | 1.25 | 0.625 | 0.25 | 0.125 | 0.0625 |
| M30 | 6.25 | 3.125 | 0.5 | 0.25 | 0.125 |
| H1 | 12.5 | 6.25 | 2.5 | 1.25 | 0.625 |
| H4 | 25 | 12.5 | 5 | 2.5 | 1.25 |

(M5 carries the M15 figures but never trades in the M5-base stack.) New
inputs `InpRiskTier4At` (17000) and `InpRiskTier5At` (20000) and the
`_T4` / `_T5` risk inputs; `LevelRiskPct` picks the regime from the equity at
entry.

**History.** The first version of this build (filed as `…-risk250-5regime-…`)
also doubled every figure, ×2.5 of the M5 base, which put H4 at 50% below
$7000. At 50% against a 2 × ATR sizing distance, a trade run to the 8 × ATR
disaster stop would lose about twice the account. The user had it reduced
back the same day: regimes 1–2 returned to §56's figures, and the three
regimes above $13000 kept the figures they had (so regime 3 is twice §56's
old $13000+ tier).

Everything else (entries, the M5-base chain, cloud gate, bias, exits, the
80% margin cap) is §54's.

Compiled clean in MetaEditor (0 errors, 0 warnings). **Not yet backtested.**
Against §56 it only differs once equity passes $13000, so compare on a period
long enough to get there.

## 58. M1/M5 liquidity scalper — M1+M5 alignment, unraided M5 target, fractal stop

**File:** `experimental-m1m5-liquidity-scalper-ea.mq5`
**Magic number:** `20260883`

A standalone scalper written on user request (2026-09-24), not a fork of the
bias stack. There is **no higher-timeframe bias**: no H4/H1 bias, D1 filter,
cloud-twist gate or tier ladder. Only M1 and M5 matter.

### The rules

- **Entry.** On each closed M1 bar, when the symbol has no position of this
  magic, M1 and M5 must both pass the live build's `CheckAlign` in the same
  direction: price above (below) tenkan, kijun and the cloud, and chikou
  above (below) the high (low), tenkan, kijun and cloud Kijun bars back.
  The spread filter (`InpMaxSpreadPoints`, 60) is kept.
- **Take profit: unraided M5 liquidity.** The nearest unraided M5 swing
  beyond the entry: a high above price for a buy, a low below it for a sell.
  This is the `po3-levels` scan of §52, ported as in §53: a swing must stand
  out from 6 candles on the left (strictly) and 6 on the right, the scan
  covers the last 100 M5 candles, and a level counts as raided once a later
  wick trades beyond it. `InpLiqTPOffsetPoints` (0) pulls the TP in front of
  the level. The distance is measured from the side that triggers the TP
  (the bid for a buy, the ask for a sell) and must clear the broker's
  minimum stop distance.
- **Stop loss: two fractals back.** Williams fractals (`iFractals`) on
  `InpFractalTF` (M1 by default) are walked from the newest confirmed one
  (bar 3, since a fractal on bar 2 still depends on the live candle) back
  through `InpFractalLookback` (200) candles. Only fractals beyond the
  entry count: lows below it for a buy, highs above it for a sell. The
  `InpFractalCount`-th one (2) is the SL. In a clean uptrend this is the
  higher low before the latest one, and so the lower of the two.
  `InpSLBufferPoints` (0) pushes the SL further beyond the fractal.
- **No target or no stop means no trade.** The reason is journalled once per
  aligned run instead of every minute.
- **Size: the live VPS build's risk regime for an M5 trade.** Risk is a
  % of the actual equity at entry, reduced as the account grows:
  `InpRiskPctM5` 1% below `InpRiskTier2At` ($7000), `InpRiskPctM5_T2` 0.5%
  up to `InpRiskTier3At` ($13000), and `InpRiskPctM5_T3` 0.1% above that.
  The % is measured against **the distance from the entry to the fractal
  stop**, so a trade stopped out loses that % of equity. The stop is
  placed first and never moved to suit the size. Live, which has no stop,
  measures against ATR × 2 instead. Two limits bend the %: a very close
  fractal gives a large size, which the margin cap then limits, and a very
  far one can round down to the broker's minimum lot, which then risks more
  than the %. The order is capped to `InpMarginUsePct` (80%) of free
  margin, and `InpFixedLots` (0.10) is the fallback when sizing data is
  missing. The first version traded a fixed 0.10 lots on every trade.
- **Exits.** One position per symbol, and it closes only at its SL or TP.
  There is no kumo-touch exit, break-even or trail. While alignment holds,
  a new trade opens on the next closed M1 bar after the last one closes,
  targeting the next unraided level.

### History (2026-09-24)

An M15 tier (M1+M5+M15 aligned, TP at unraided M15 liquidity, superseding
the M5 scalp) was added and then removed the same day at the user's
request. The build is M1+M5 only again. At the same time the fixed 0.10 lots
were replaced by the live risk regime, first measured against ATR(M5) × 2
as live does, then (the same day, at the user's request) against the
fractal stop distance as above.

### Choices made where the request was open

- The fractal timeframe defaults to **M1**, the scalping timeframe. Set
  `InpFractalTF = PERIOD_M5` for a wider stop on the same timeframe as the
  target.
- "Two fractals" is counted back in time among the fractals beyond the
  entry, not by price rank.

### Status

Compiled clean in MetaEditor (0 errors, 0 warnings). **Not yet
backtested.** Questions for the tester: the win rate against the reward:risk
that the M5 target and M1 stop give, how often an aligned bar finds no
unraided M5 level, and whether an M5 fractal stop does better.

---

## 59. XAUUSDc cent fork — the live build on an Exness cent account

**File:** `experimental-bottomup-stack-xauusdc-cent-vps-ea.mq5`
**Magic number:** `20260884`

A copy of the live VPS build (`ichimoku-h4-m1-vps-ea.mq5`: M1-strict cloud
bias, M5 tier off, robustness pack on) for trading **`XAUUSDc` on an Exness
cent account**. It will be backtested in the strategy tester before any live
use. **None of the trading logic changes.** Entries, bias gates, the kumo-touch
exit, break-even, the chandelier and the disaster stop are all live's. The
four changes are about the account and the instrument:

1. **`Symbols` = `XAUUSDc`.**
2. **Live's risk regime at half the %, on a cent account.** The three
   regimes are live's, but every % is **halved** (user decision
   2026-09-24):

   | Regime (equity in USC) | M15 | M30 | H1 | H4 |
   |---|---|---|---|---|
   | tier 1, below 7000 | 0.5 | 2.5 | 5 | 10 |
   | tier 2, 7000–13000 | 0.25 | 1.25 | 2.5 | 5 |
   | tier 3, 13000 and up | 0.05 | 0.1 | 0.5 | 1 |

   The M5 figures are halved too, although the M5 tier stays off. Each % is
   measured against ATR × 2, as live. On a cent account the equity and the symbol's tick value are
   both in USC, so a % of equity becomes the same number of lots with no
   change. The regime **thresholds** are read in account units: **cents
   are treated like live's dollars**, so the risk steps down at
   `InpRiskTier2At` = **7000 USC** and `InpRiskTier3At` = **13000 USC**
   (user decision 2026-09-24). A first version converted them to 700 000 /
   1 300 000 USC to match live's real money. That was dropped at the
   user's request.
   **Minimum 0.01 lots:** a size below the broker minimum is rounded **up**
   to 0.01, the same clamp live uses, so on a small account a low-% tier can
   risk more than its %. `InpFixedLots` (0.01) is only the fallback when
   sizing data is missing.
3. **Point inputs scaled to the feed.** Live's point inputs were tuned on
   `GOLDm#`, which quotes to 2 decimals (1 point = 0.01). Exness quotes gold
   to 3 decimals (1 point = 0.001), so unscaled they would cover a tenth of
   the price distance. The BE stop (15 points) would sit inside the spread,
   and the 60-point spread cap would block nearly every entry, the same
   failure as the BTCUSD fork (§35). `Slippage`, `InpMaxSpreadPoints` and
   `InpBECoverPoints` are therefore now in **2-decimal gold points (0.01 of
   price)**, and `PtScale()` (`round(0.01 / point)`) multiplies them by 10 on
   a 3-decimal feed and by 1 on a 2-decimal one. The defaults (30 / 60 / 15)
   keep live's price distances: $0.30 slippage, $0.60 spread cap and $0.15
   BE cover. The ATR-based distances (BE arming, trail, disaster stop) needed
   no change.
4. **Fresh magic `20260884`.**
5. **Minimum-lot guard** (user decision 2026-09-24). On a practice start
   of **100 USC** ($1), every % sizes below 0.01 lot and is rounded up, so
   the lot floor sets the risk, not the %. At 0.01 lot, $1 of gold is 1 USC,
   which is 1% of the account. The table estimates the loss over 2 × ATR
   with typical gold ATRs:

   | Tier | Target % (tier 1) | 0.01 lot risks | At the 8 × ATR disaster stop |
   |---|---|---|---|
   | M15 (ATR ≈ $3) | 0.5 | ~6% | ~24% |
   | M30 (ATR ≈ $4.5) | 2.5 | ~9% | ~36% |
   | H1 (ATR ≈ $7) | 5 | ~14% | ~56% |
   | H4 (ATR ≈ $15) | 10 | ~30% | ~120% |

   `MinLotGuardOK()` takes the **final** lots (after the minimum-lot
   rounding and the margin cap) and computes the loss over
   `ATR(tier TF) × InpRiskATRMult`. It skips the tier when that loss is
   above `InpMaxTradeRiskPct` (**10%**) of equity. The selection loop then
   **falls through to the next lower aligned tier**. That tier's chain is
   part of the higher one, so it is usually aligned too. At 100 USC, M15
   and M30 trade while H1 and H4 wait. Each tier unlocks by itself as
   equity grows: H1 at about 140 USC and H4 at about 300 USC with the ATRs
   above. Unreadable sizing data blocks the tier. A skip is logged once per
   tier-TF bar. `InpMaxTradeRiskPct = 0` switches the guard off.

   Leverage was considered and rejected as the control. It changes only
   the margin held, not the loss per $1 of gold, and it blocks trades
   without regard to their risk.

OnInit prints one line per symbol: digits, point scale, the resolved spread
cap / BE cover / slippage, the regime thresholds in account units, the
minimum lot and the account currency.

### Backtesting it

- Tester symbol `XAUUSDc` from an Exness cent login, with **Every tick based
  on real ticks**. The practice start is a **100 USC** deposit ($1). Set the
  tester's leverage to the real account's.
- Check the OnInit journal line first. It should read `digits 3, point scale
  x10`, `regimes at 7000 / 13000 USC`, `min-lot guard 10.0%` and `min lot
  0.01`. Early on, expect `skipped by min-lot guard` lines for H1/H4.

### Status & caveats

- **Not yet compiled or backtested.** Compile with F7 in MetaEditor.
- On a cent account, 0.01 lots is 1/100 of the real exposure 0.01 lots has on
  a standard account. The 0.01 floor is therefore far less of a constraint
  than live's, and a small account can follow the % closely. That is what
  makes the cent account suitable for this regime.
- **Risk at the disaster stop.** The stop sits 8 × ATR away while sizing
  uses 2 × ATR, so a trade that runs to it loses about 4× its %. At the
  halved figures that is about 40% on an H4 trade and 20% on an H1 trade
  below 7000 USC, and 20% / 10% between 7000 and 13000 USC. Live's figures
  are double that.
- **Lot value.** `XAUUSDc` is 100 oz per lot with profit in USC, so 1 lot
  moves $1.00 of real money per $1 of gold, the same as live's `GOLDm#` (1 oz
  per lot, in $). The 0.01 minimum is $0.01 per $1, a tenth of live's 0.1-lot
  floor, so rounding up to the minimum rarely adds risk here.
- The 60 (×10) spread cap is live's price distance. If Exness's cent gold
  spread is wider, entries will be blocked, and the tester will show no
  entries at all. The fix is to raise `InpMaxSpreadPoints`, not to switch it
  off.

## 60. Unmitigated fair value gaps — part of the PO3 levels indicator

**File:** `po3-levels.mq5` (indicator, no magic number, v1.46) — the
"Fair value gaps" input group

The PO3 levels indicator (§38, §52) also shades every **fair value gap** that
price has not yet filled, as a box from the gap's middle candle to the right
edge: **dark green** for bullish gaps (`InpFvgBullColor`, `C'0,64,48'`) and
**dark red** for bearish ones (`InpFvgBearColor`, `C'80,24,32'`). The boxes
sit behind the candles, and MT5 gives a rectangle no transparency, so the
fills are dark on purpose — tuned for a black chart; pick pale fills on a
light one.

**The gap.** Three candles in a row. Bullish: the third candle's low is above
the first candle's high, and the gap is the range between them — the middle
candle moved so fast that nothing traded it both ways. Bearish mirrors it:
the third's high below the first's low. A gap is confirmed only once its third
candle has closed, so a box never appears and then vanishes because the live
candle wicked back. `InpFvgMinPts` (0) drops gaps narrower than that many
points.

**Mitigation.** Read off the wicks of every candle after the third, the live
candle included, so a box goes the moment price reaches it.
`InpFvgMit = FVG_MIT_FULL` (default): price trades to the far edge — the whole
gap filled. `FVG_MIT_HALF`: price reaches the middle (the consequent
encroachment). `FVG_MIT_TOUCH`: any trade into the gap.

**The timeframe and scope.** `InpFvgTF = PERIOD_CURRENT` follows the chart, so
the gaps are always the ones on whatever timeframe is open; any other value
locks the gaps and the mitigation check to that timeframe on every chart, and
the box starts at the locked middle candle's open. `InpFvgLookback` (200)
candles of the source timeframe are searched. One newest-to-oldest pass
carries the lowest low and highest high since each gap, so every gap's state
is settled at once. It is gated like the liquidity: a rescan runs only when a
source candle opens, a chart candle opens (the boxes' right edges move to it)
or price reaches the nearest mitigation price on either side. The boxes are
`PO3_F` objects, a sub-prefix no other sweep in the indicator matches; hovering
one shows its range, timeframe and middle-candle time. `InpFvgBull` /
`InpFvgBear` hide one side; `InpShowFvg` turns the whole feature off.

Compiled clean in MetaEditor (0 errors, 0 warnings); not yet checked on a live
chart.

## 61. Kihon panel buttons — show or hide the timetables from the chart

**File:** `po3-levels.mq5` (indicator, no magic number, v1.47) — the
"Kihon panel buttons" input group

The three kihon blocks of the PO3 levels indicator (§38) — the count panel,
the segment panel and the schedule panel — now **start hidden**
(`InpShowPanel`, `InpShowSeg`, `InpShowSched` default to `false`). The schedule
alone is taller than most charts have room for. A row of three buttons,
**Count / Segments / Schedule**, at the bottom left of the chart
(`InpButtonCorner`, `InpButtonX`, `InpButtonY`) shows or hides each block with
one click, without the properties dialog. A lit button (the panel's hit
colour, pressed) means its block is showing. Hiding a block hands its place to
the one after it, as the input switches always did.

The three inputs set how the blocks start. The buttons flip them from there,
and the choice **survives a timeframe change**: OnDeinit keeps it in a terminal
global keyed by chart id (`PO3_Toggle_<chart>`), the same trick the session
timer uses. Any other reload, including an input change, starts from the
inputs again, so a value set in the dialog always does what it says.
`InpShowButtons` removes the button row.

Charts that already carry the indicator keep their stored inputs (on); re-add
it to get the hidden defaults. Compiled clean in MetaEditor (0 errors,
0 warnings).

**Fine grids off by default (v1.48).** The PO3 grids 3, 9 and 27 now default
to off, joining 1, so a fresh chart opens with only 81 and up drawn. Tick them
in "PO3 levels to show" for the whole nest; no level moves either way. As with
the panels, charts that already carry the indicator keep their stored inputs
until it is re-added.

**Count panel shown by default (v1.49).** `InpShowPanel` defaults to `true`
again, so a fresh chart opens with the kihon count panel showing; the segment
and schedule panels still start hidden. The Count button hides it as before.
Charts that already carry the indicator keep their stored inputs until it is
re-added. Compiled clean in MetaEditor (0 errors, 0 warnings).

## 62. Chikou exit — close when the tier's chikou falls back into price

**File:** `experimental-bottomup-stack-chikou-exit-vps-ea.mq5`
**Magic number:** `20260885`

A fork of the **live VPS build** as it stands on 2026-09-25 (M1-strict cloud
bias, robustness pack, M5 tier off). Entries, bias gates, risk and protection
are the live build's byte for byte. The one addition is a **second exit
condition on every tier**.

The live build closes a trade only when price touches the tier TF's cloud
edge (plus the BE / chandelier / disaster stops). Here a trade **also closes
when the tier TF's chikou closes back inside price**:

- The chikou is the last closed tier-TF bar's close, plotted Kijun (26) bars
  back — the same reading `CheckAlign` uses at entry.
- Entry required it **clear of the candle 26 bars back**: above its high for
  a long, below its low for a short. The exit fires once it is not: **long
  exits when close <= that candle's high, short when close >= its low**. A
  chikou that falls straight through the candle counts too.
- Each tier watches **its own timeframe**: an H1 trade closes on the H1
  chikou, an M30 trade on the M30 chikou, M15 on M15, H4 on H4.
- It is evaluated once per closed M1 bar, but only reads closed tier-TF bars,
  so its answer changes only when a tier-TF bar closes. A trade opens only
  while its chikou is clear, so it cannot fire on the entry's own bar.
- The kumo-touch exit stays; whichever comes first closes the trade. The
  journal / push reason is `chikou in price`.

`InpChikouExit = false` reproduces the live build exactly. The expected
effect is earlier exits: the chikou test fails well before price reaches the
cloud in most pullbacks, so trades should be shorter with smaller give-backs
and more exits near break-even. Not yet compiled or backtested.

## 63. Segment panel opens on its own while a kihon candle runs

**File:** `po3-levels.mq5` (indicator, no magic number, v1.50) —
`InpSegAuto` in the "Kihon segment panel" input group

The kihon segment panel (§61) starts hidden, and it only has rows while an
H4 or H1 stands on a kihon number, which is a small part of any session. Kept
hidden it was missed at the one time it matters; kept on it mostly said
"none". Now, with **`InpSegAuto = true`** (the default), a hidden segment
panel **opens by itself for as long as an H4 or H1 kihon candle is running**
and hides again when that candle ends. The test is the one the panel already
used to decide what to show (`SegIsKihon`, H4 against the month and week, H1
also against the day, `InpSegH4` / `InpSegH1` respected), checked on every new
M1 bar, so it opens and closes within a second of the candle changing.

- The **Segments** button lights while the panel is up, whether you opened it
  or it opened itself.
- A click while it is auto-shown hides it **until that kihon candle ends**;
  the next kihon candle opens it again. The dismissal is keyed by the kihon
  candle's open time (the H4's when an H4 is on a number, so it holds for the
  whole H4), and like the button states it survives a timeframe change.
- Switched on with the button (or `InpShowSeg`), the panel stays up all the
  time and says "none" between kihon candles, as before.
- `InpSegAuto = false` restores v1.49's behaviour.

Charts that already carry the indicator pick the new input up at its default.
Compiled clean in MetaEditor (0 errors, 0 warnings); not yet checked on a live
chart.

**Bold level labels (v1.51).** The PO3 number written on each level was drawn
in the terminal's default regular face, which at size 7 and in the level's
own colour was hard to read against the candles. A new `InpLabelFont` input in
the "Labels" group sets the face, default **Arial Black**; "Arial" restores
the old look. Only the level labels change: the liquidity prices keep
`InpLiqFont` and the panels keep Consolas. Compiled clean in MetaEditor.

**Yellow level labels (v1.52).** The labels are now written in one colour,
`InpLabelColor` (default **yellow**), instead of each level's own grid colour;
the lines keep their grid colours. Set it to None to go back to per-level
colours. Compiled clean in MetaEditor.

**Labels moved right (v1.53).** `InpLabelShift` now defaults to **5 bars**
instead of 0, so the level numbers sit in the chart-shift margin past the
developing candle rather than ending on it. They are still right-anchored, so
they need chart shift on (or at least 5 bars of margin) to stay on screen; 0
puts them back at the last bar. Compiled clean in MetaEditor.

**Fair value gaps end on a close, not a wick (v1.54).** Changes the
mitigation rule of §60. A new `InpFvgMit` choice, **`FVG_MIT_CLOSE`**, is now
the default: a bullish gap is removed only when a **closed** candle after its
third candle **closes below the gap's bottom**, and a bearish gap only when one
**closes above its top**. A wick through the gap that closes back inside or
behind it leaves the box standing, and the live candle cannot remove a gap
until it has closed. Because nothing can change before a source candle closes,
the live-price check in the refresh gate is skipped in this mode. The three
wick rules (`FVG_MIT_FULL`, `FVG_MIT_HALF`, `FVG_MIT_TOUCH`) are still there;
`FVG_MIT_FULL` is the old default. Compiled clean in MetaEditor.

## 64. M1 kumo-breakout FVG scalper — limit in the gap, fractal stop, opposing-gap exit

**File:** `experimental-m1-kumo-fvg-scalper-ea.mq5`
**Magic number:** `20260886`

A standalone M1 scalper written on user request (2026-09-25), not a fork of
the bias stack. Only M1 is read: no higher-timeframe bias, no tenkan/kijun
test, no tier ladder.

### The rules

- **Breakout.** On each closed M1 bar, price **and** chikou are tested
  against the M1 cloud only. Long: the close is above the cloud at that bar
  and the chikou (the same close, plotted Kijun 26 bars back) is above the
  cloud there; short mirrors it. A bar that passes where the bar before did
  not is a **breakout** and arms a setup in that direction. The setup is
  dropped as soon as a closed bar fails the test (price or chikou back in
  the cloud, or through it), and after `InpSetupMaxBars` (30) bars if no
  order has been taken.
- **The fair value gap is the po3-levels indicator's** (§60, v1.54), ported
  with the same scan: three candles, bullish when the third's low is above
  the first's high, bearish when the third's high is below the first's low,
  confirmed only when the third candle has closed. Mitigation uses the same
  `ENUM_FVG_MIT` values with the same default, **`FVG_MIT_CLOSE`**: a gap
  ends only when a closed candle closes beyond its far edge. The wick modes
  (`FULL`, `HALF`, `TOUCH`) are there too. `InpFvgMinPts` (0) drops small
  gaps, as in the indicator.
- **Entry.** While a setup is armed and the symbol has no position or
  order of this magic, the EA looks for the newest **standing** gap in the
  setup's direction whose **middle candle is the breakout bar or later**, so
  the breakout candle itself can be the displacement that makes the gap. A
  **limit order** goes in the gap: the middle by default (`InpEntryIn`,
  near edge / middle / far edge). If price is already back at that level
  (a limit would sit on the wrong side of the market), the gap is skipped.
  Each gap gets one order. The spread filter (`InpMaxSpreadPoints`, 60) is
  kept.
- **Stop loss: the nearest fractal.** The newest confirmed Williams
  fractal (`iFractals` on `InpFractalTF`, M1) beyond the limit price: a
  fractal low below it for a buy, a fractal high above it for a sell.
  `InpSLBufferPoints` (0) pushes it further out. No fractal means no order.
  There is **no take profit**.
- **Unfilled orders.** A limit is cancelled when a closed bar fails the
  kumo test, or after `InpLimitExpiryBars` (15) M1 bars. If the setup is
  still armed and inside its 30 bars, the next new gap can take an order.
- **Exit: one opposing gap that holds.** Once filled, the setup is dropped
  (one trade per breakout) and the trade runs until an **opposing** gap (a
  bearish gap for a long, a bullish one for a short) whose third candle
  closed after the fill has stood unmitigated for **more than
  `InpHoldSeconds` (120 s = 2 minutes)** from the close of its third candle.
  With the close rule this means the two candles after the gap both closed
  without closing back through it; the trade is then closed on the first
  tick after the two minutes. In the wick modes the gap is rechecked on
  every tick, so a wick through it resets the wait. Otherwise the trade
  ends at its fractal stop.
- **Size.** The §58 regime: 1% of equity below $7000, 0.5% to $13000, 0.1%
  above, measured against the distance from the limit price to the SL,
  capped to 80% of free margin at the limit price, `InpFixedLots` (0.10) as
  the fallback.

### Choices made where the request was open

- **"Breakout"** is a fresh transition: the bar before must not have had
  price and chikou beyond the cloud in that direction. A trend that is
  already running does not arm a setup.
- **"Formed after breakout"** counts a gap whose middle candle is the
  breakout bar or later.
- **"Nearest fractal"** is the newest confirmed fractal beyond the entry,
  counted back in time (as §58 counts), not the closest by price.
- **"Holds for more than 2 minutes"** is timed from the gap's confirmation
  (the close of its third candle), and "holds" uses the indicator's
  mitigation rule.
- Setup window, order expiry and the entry point in the gap were not
  specified; they are inputs (30 bars, 15 bars, middle).

### Status

Compiled clean in MetaEditor (0 errors, 0 warnings).

**Backtest (GOLDm#, M1, 100% real ticks, 2026-09-01 to 09-25, $10k,
default inputs): −$3,880, PF 0.63, 41% drawdown.** 722 limits were placed
and 459 filled (64%). 28% of trades won, and the average trade was held
9 minutes.

- **The fractal stop is the main loss.** 183 trades (40%) ended at the SL for
  −$8,203, an average of −1.16R (fills beyond the stop add the 0.16). The
  median stop was $3.18 of price, the tightest $0.02. Split into quarters by
  stop size: under $2 the SL was hit 74% of the time (−0.74R a trade,
  −$2,570); $2–3.2, 48% (−0.26R); $3.2–5.2, 33% (−0.19R); **over $5.2, 5%
  (+0.17R, +$937)**. The only profitable quarter is the widest stops.
- **The opposing-gap exit only breaks even.** 276 exits made +$4,322: mean
  +0.35R but **median −0.02R**. 146 of them closed at a loss, and only 49
  reached 1R. It cuts trades at a scratch about as often as it lets them
  run.
- By hour (server time) only 12:00–16:00 was net positive, and every hour
  has fewer than 32 trades, so this is a lead, not a result.

One month is a small sample. The stop-size split is the strongest signal:
next are a minimum stop distance (for example ATR or several spreads) and
an exit that needs a larger or longer-standing opposing gap.

## 65. M15-H1-H4 tiers — the live build cut to two tiers on an M15 base

**File:** `experimental-m15-h1-h4-tiers-ea.mq5`
**Magic number:** `20260887`

User request (2026-10-01): "just h4-m1 align, no other tiers". A fork of the
live VPS build (`ichimoku-h4-m1-vps-ea.mq5`, which was not touched) with every
tier except H4 removed. With one tier left, the bottom-up stack becomes a
single H4 → M1 alignment again: M1, M5, M15, M30, H1 and H4 must all agree
before the one trade opens. The same day the D1 filter was turned off and
the chain was cut to M15..H4, the disaster stop became a tight stop loss,
and an M15-H1 tier was added (all below). The file was renamed twice to
match: `experimental-h4-m1-align-only-ea.mq5` →
`experimental-h4-m15-align-only-ea.mq5` → `experimental-m15-h1-h4-tiers-ea.mq5`.

### What was removed (first version)

The H1 tier and the consolidation came back later; see "M15-H1 tier added".

- The M5, M15, M30 and H1 tiers, with their risk inputs.
- Entry consolidation and supersede-closes: with no smaller tier there is
  nothing to supersede.
- The H1 stand-in bias. The live build never let the H4 tier use it.
- The H4 bias gate as a separate check. H4 is part of the chain, so the
  chain already requires H4 aligned with the trade.

### What is kept, exactly as the live H4 tier has it

- **Entry:** price and chikou above/below tenkan, kijun and cloud on every
  timeframe of the chain, in one direction, on the last closed bar.
- **Cloud bias** (`InpCloudBiasEnabled`): the future cloud of H4 and of the
  timeframe below it, H1, must be twisted the trade's way. The current
  cloud may be either direction.
- **Spread cap** of 60 points.
- **Exit:** price touches the H4 cloud edge. The rejection-candle exit is
  there but off, as in the live build.
- **Protection:** disaster SL at ATR(H4) × 8 (now a tight × 1 stop, below), break-even at +0.5 ATR(H4)
  (entry + 15 points), chandelier 1 ATR(H4) behind the peak once +0.5 ATR(H4).
- **Risk:** the live H4 regime, 20% below $7,000, 10% to $13,000 and 2%
  above, against ATR(H4) × 2, capped to 80% of free margin.
- **Robustness pack** R2–R5. R6 (the twin rule) does not apply; there is no
  desktop twin.
- Position comments stay `Exp Buy H4` / `Exp Sell H4`. The magic is new, so
  this EA never touches live positions.

### D1 filter off (2026-10-01)

The live H4 tier also needs D1 to agree: buys only when D1 is bullish,
sells only when D1 is bearish, nothing while D1 closes in its cloud. On user
instruction `InpD1Filter` now defaults to **false**, so the trade needs only
H4 down to the bottom of the chain. Setting it to `true` restores the live
H4 tier's rule.

### Chain cut to M15..H4 (2026-10-01)

On user instruction the chain is now **M15, M30, H1 and H4**; M1 and M5 no
longer take part in the entry. The cloud bias is unchanged (H4 and H1
future clouds), as are the exits, protection and risk. The EA still wakes
on every closed M1 bar, so the cloud-touch exit and the stops react within
a minute, and a fresh M15..H4 alignment is caught within a minute of the
M15 close that completes it. Without the M1 and M5 rungs the entry fires
more often and earlier than the live H4 tier's, so expect more trades.

### Smaller disaster stop (2026-10-01)

On user instruction `InpDisasterATRMult` drops from 8 to **4**: the hard SL
now sits 4 × ATR(H4) from entry. Lots are still sized as if the stop were
2 × ATR(H4) away (`InpRiskATRMult`), so a full disaster-stop hit costs about
twice the risk %: roughly 40% of equity at the 20% tier-1 risk, against
about 80% with the old × 8 stop. The stop also comes into play more often,
cutting trades that the H4 cloud-touch exit would otherwise have held.

### Tight stop loss (2026-10-01)

Asked to cut the H4 losses, the user had the disaster stop turned into a
**tight stop loss at 1 × ATR(H4)** from entry. The inputs are renamed to
`InpStopLossEnabled` / `InpStopATRMult` (1.0). Lots are still sized on
2 × ATR(H4), so a stop-out costs about **half the risk %**: roughly 10% of
equity at the 20% tier-1 risk (it was about 40% at × 4 and 80% at × 8).
The mechanics are unchanged: anchored at entry, re-attached if missing,
and break-even (+0.5 ATR) and the chandelier take over from it and only
tighten. Expect more and smaller losers: a 1-ATR adverse move inside an H4
trend is common, so trades the cloud-touch exit used to ride through will
now be stopped out. If the hit rate is too high, 1.5–2 is the next step;
at 2 a stop-out costs exactly the risk %.

### M15-H1 tier added (2026-10-01)

On user request a second tier: **H1 = M15 + M30 + H1 aligned**, next to
**H4 = M15 + M30 + H1 + H4 aligned**. The EA is a bottom-up stack again,
with the live build's per-tier layout and consolidation: tiers are scanned
largest first and only the largest aligned one opens; when H4 opens, a
running H1 trade is closed first; an open H4 trade does not stop the H1
tier from opening.

The H1 tier takes the live H1 tier's settings:

- **Cloud bias:** the future clouds of H1 and M30 (the tier TF and the one
  below).
- **Risk:** 10% / 5% / 1% (live H1). The H4 inputs are now `InpRiskPctH4*`.
- **Exits and protection:** H1 cloud touch, with BE, the chandelier and the
  tight stop loss all on ATR(H1).

**One deliberate difference: the H4 gate.** The live H1 tier only trades
with an aligned H4. Here, M15..H1 aligned plus an aligned H4 is the H4
tier's own chain, so with that rule the H1 tier would only fire when the
H4 tier is blocked by its cloud bias or already open. `InpH1H4Gate`
therefore defaults to **off**, and the H1 tier trades M15..H1 on its own,
even against H4. `1` (not against an aligned H4) and `2` (H4 aligned with
it, the live rule) are there for A/B.

`InpH1Tier` / `InpH4Tier` switch each tier off. With `InpH1Tier = false`
the EA is the previous H4-only version.

### Both tiers at once, one stop size (2026-10-01)

Three user instructions:

- **H1 and H4 may fire at the same time.** The consolidation is gone. Each
  tier opens on its own signal, so both can open on the same bar, and an
  H4 entry no longer closes a running H1 trade. Each tier still holds at
  most one position per symbol.
- **The H1 tier's tight stop is the H4 tier's.** Both tiers put the stop
  loss `InpStopATRMult` (1) × **ATR(H4)** from entry, so the H1 stop is now
  wider than before (it was 1 × ATR(H1)). H1 lots are still sized on
  2 × ATR(H1), so an H1 stop-out costs about the H1 risk % times
  ATR(H4) / (2 × ATR(H1)): roughly the full risk % when ATR(H4) is about
  twice ATR(H1). BE and the chandelier keep using the tier's own ATR.
- **Risk stays as in the live VPS build.** It already matched: H1
  10 / 5 / 1%, H4 20 / 10 / 2%, steps at $7,000 and $13,000, sizing on
  ATR(tier TF) × 2, lots capped to 80% of free margin. With both tiers
  open the account carries both, **30% at tier 1**.

With no consolidation, `InpH1H4Gate = 2` (the live "H4 aligned with it"
rule) is no longer pointless: the H1 tier would then mostly open next to
an H4 trade, as a second position.

### Status

Compiled clean in MetaEditor (0 errors, 0 warnings). Not yet backtested.

§50 already ran the live H4 tier (D1 filter on, chain M1..H4) through the tier
switches of the §48 build ("H4 only", real ticks, $100 start): −$44 in
2024 (PF 0.89, 87% drawdown), +$303 in 2025 (PF 1.11), +$76 in 2026 to
09-19 (PF 1.11), from 37–67 trades a year. Those figures no longer apply to
this file: with the D1 filter off and the chain cut to M15 it is a new,
untested setup.

## 66. Quarter disaster stop — the live build with the hard SL at 2 × ATR

**File:** `experimental-bottomup-stack-quarter-disaster-stop-vps-ea.mq5`
**Magic number:** `20260888`

User request (2026-10-01): the current VPS EA with a disaster stop half the
size. A copy of `ichimoku-h4-m1-vps-ea.mq5` as of `3b26578` (the live file was
not touched) with one input changed, `InpDisasterATRMult`. It was first
halved, 8 → 4 (`experimental-bottomup-stack-half-disaster-stop-vps-ea.mq5`).
The next day (2026-10-02) the user had it cut to **a quarter of the live
size, 8 → 2**, and the file was renamed to match. Every tier's hard SL now
sits ATR(tier TF) × 2 from entry instead of × 8. The only other difference
is the magic number, so it can run beside the live build without touching
its positions. `diff` against the live file shows those two lines and the
added header block, nothing else.

### What it changes

- **Loss on a full stop-out.** Lots are sized as if the stop were ATR × 2
  away (`InpRiskATRMult`), so a hit costs about stop / 2 times the tier's
  risk %. At × 8 that was about 4× the risk % (80% of equity on an H4 trade
  at the 20% tier-1 risk, 40% on H1). At × 2 the stop is the sizing distance
  itself, so a hit costs about **the risk % and no more** (20% on H4, 10% on
  H1, 5% on M30, 1% on M15 at tier 1). At the half-size × 4 it was about 2×.
- **How often it is hit.** The live disaster stop is meant for gaps and a
  dead VPS, and almost never trades. At 2 × ATR it is an ordinary stop loss:
  trades that dip 2 ATR and then recover to the cloud-touch exit or
  break-even will be stopped out instead. On the lower tiers 2 × ATR(M15) or
  ATR(M30) is a short distance, so expect many more stop-outs there than on
  H1/H4. A backtest will show whether the smaller losses outweigh that.
- Unchanged: entries, the H4/H1 bias gates, the D1 filter, the cloud-touch
  and rejection exits, break-even, the chandelier, the risk regimes, the
  robustness pack and the dropped M5 tier.

### Status

Compiled clean in MetaEditor (0 errors, 0 warnings). Not yet backtested. The
comparison to run is this file against the live build on the same data, as
in §48/§50 (GOLDm#, real ticks, $100 start, 2024, 2025 and 2026); running it
at `InpDisasterATRMult = 4` as well covers the half-size step.

**Simulated (2026-10-06, `utilities/vps-sim`, notes §69):** live risk bands,
$100 started every week from 2023-04 to 2025-09, 12 months each:

| Disaster stop | Ruined | Below $100 | Median end | 75th percentile end |
|---|---|---|---|---|
| 8 × ATR (live) | 60% | 62% | $0 | $14,207 |
| 4 × ATR (half) | 47% | 59% | $13 | $14,509 |
| **2 × ATR (quarter)** | **30%** | 41% | **$698** | $15,842 |

The quarter stop halves the ruin rate and keeps the upside. It does not
remove ruin on its own; halving the risk bands does (§69). The two have not
yet been simulated together. Not yet run in MT5.

## 67. Kumo-dwell kihon breakout — the one kihon strategy with an edge

**File:** `experimental-kumo-dwell-kihon-ea.mq5`
**Magic number:** `20260889`

User request (2026-10-05): explore high-probability ways to trade the kihon
suchi times with Ichimoku, then build the best one "as is" for testing. A
standalone build; it shares no code path with the live EA.

### The study behind it

Seven strategies were tested in Python on Yahoo data: daily bars 2000–2026
and two years of H1 resampled to H4, for gold (GC=F), silver (SI=F),
EURUSD, GBPUSD, USDJPY, AUDUSD, the S&P 500, the Nasdaq 100 and BTC. Each
strategy was first run with no time rule. The kihon version keeps the
trades whose bar count is within ±1 of 9, 17, 26, 33, 42, 51, 65 or 76. As
a control, the same trades were filtered by 400 **placebo** number sets,
each kihon number moved 3–5 bars either way, so the placebos have the same
spacing and reach the same part of the count range. "Pctile" is the share of
placebo sets the kihon set beat. Trades used a structure stop; the win rate
is at a 1R target and the expectancy at 2R. Swing points are 5-bar fractals.

| # | Strategy | D1 result | vs placebo | Verdict |
|---|---|---|---|---|
| 1 | Trend pullback lasting a kihon count from the swing extreme, entered on the close back over Tenkan | 1,116 trades, 50% win, +0.07R | pctile 100, but bootstrap p = 0.12; held in 2000–12, not 2013–26; H4 pctile 71 | weak; only count 17 stands out |
| 2 | Exhaustion fade: impulse a kihon count old, > 2 ATR from Kijun, fade the first Tenkan break | 49% win, −0.04R | pctile 40 (H4 40) | no edge, as in §2 |
| 3 | Three ships: ≥ 3 counts from earlier swings land on the bar of a confirmed reversal | 50% win, +0.04R | pctile 99.5; 77 with 3-bar fractals; H4 24 | real but about +0.06R; a filter at most |
| 4 | **Kumo-dwell breakout**: closed in/behind the cloud a kihon count of bars, then breaks out | **166 trades, 59% win, +0.34R** | **pctile 100**; both halves | **this EA** |
| 5 | Equal time (taito): leg C→D as long as A→B (±15%) | 12.5% of legs | 11–12% for other nearby legs | no forecasting value |
| 6 | Kihon time exit after a trend TK cross | R grows smoothly with holding time (+0.07 at 9, +0.24 at 26, +0.53 at 90 bars) | peaks on kihon bars at placebo rate (pctile 60; H4 13) | trail instead |
| 7 | H1 candles 9 and 17 from the server-day open (the §38/§49 gate) | gold: candle 9 holds the day's high or low 2.3%, candle 17 7.6% (4.2% if even) | candles 16–19 all high; BTC the same | session timing (NY open), not kihon |

Under all of it: 27% of swing-point pairs sit a kihon distance apart against
24.5% for the placebo distances, on both timeframes and with 3-, 5- and
8-bar fractals. Kihon timing exists, but it is small.

**Strategy 4 in detail.** Dwell 2–6 bars: +0.04R. Non-kihon dwell 7–80
bars: 376 trades, 52% win, +0.06R. Kihon dwell: 166 trades, 59% win,
+0.34R (2000–12 +0.41R, 2013–26 +0.29R; longs +0.35R, shorts +0.33R; better
than non-kihon dwells in 7 of 9 markets, not GBPUSD or USDJPY). Bootstrap
95% interval of the kihon − non-kihon difference: +0.03 to +0.53R. Exact
counts (tolerance 0): 58 trades, 66% win, +0.36R. Dwells of 9 and 17 only:
37 trades, 70% win, +0.79R — chosen after seeing the per-count profile,
so a hint, not a result. On H4 (two years, 0.05 ATR cost) the kihon subset
lost to the placebos (113 trades, pctile 0.5).

Caveats: Yahoo gold is the futures contract, daily bars carry no spread,
trades on different markets overlap in time, and the sample is small. It is
**rare**: gold had 10 kihon breakouts in 26 years, so the EA is meant to run
on a list of symbols.

### The rules, as tested

Read once per new bar of `InpTF` (default **D1**) on the last closed bar.

- **Breakout:** the close is above the cloud drawn under it and the bar
  before closed at or below the cloud top (mirror for a sell).
- **Dwell:** the number of consecutive closes before the breakout bar at or
  below the cloud top (at or above the bottom for a sell), counted up to
  `InpMaxDwell` (200). It must be within `InpKihonTol` (1) of a number in
  `InpKihonNumbers` (`9,17,26,33,42,51,65,76`).
- **Filters:** Tenkan above Kijun (`InpTKFilter`) and the close above the
  close Kijun bars back (`InpChikouFilter`), below for a sell.
- **Stop:** the lower of the Kijun and the cloud bottom minus
  `InpStopBufferATR` (0.2) × ATR(14), no further than `InpMaxStopATR` (3) ×
  ATR from the breakout close. ATR is MT5's `iATR`, the same simple mean of
  true range the study used.
- **Entry:** at market on the next bar, as the study entered at its open.
  The D1 open is the rollover, when spreads are widest, so the signal stays
  pending through that bar and fills on the first tick at or under
  `InpMaxSpreadPoints` (60); it expires with the bar. An entry whose
  distance to the stop is under `InpMinRiskATR` (0.2) or over
  `InpMaxRiskATR` (6) × ATR is skipped, as in the study. A rejected order is
  retried twice, then the signal is dropped.
- **Exit:** `EXIT_TARGET` (default) puts a take profit at `InpTargetR` (2)
  × the risk on the order. `EXIT_KIJUN` closes on a closed bar beyond the
  Kijun instead. Either way the trade closes after `InpMaxHoldBars` (60)
  bars. The study's other numbers: 1R target 59% win; Kijun exit +0.14R.
- **Risk:** `InpRiskPct` (1%) of equity on the real stop distance, or
  `InpFixedLots`; capped to `InpMaxMarginPct` (80%) of free margin. One
  position per symbol. The order filling mode is taken from the symbol.
- **Logging:** every cloud break that does not qualify is printed with its
  dwell count (`InpLogSkips`), so a backtest journal shows the counts the
  rule is turning down.

### Status

Compiled clean in MetaEditor (0 errors, 0 warnings). Not yet backtested in
MT5. Suggested first run: D1, every symbol the broker offers from the study
list (gold, silver, the four FX pairs, US500, US100, BTC), 2010 onward, 1%
risk, once with `EXIT_TARGET` and once with `EXIT_KIJUN`.

## 68. M1/M5 kihon-time kumo scalper — ten intraday kihon scalps, none with an edge

**File:** `experimental-m1m5-kihon-kumo-scalper-ea.mq5`
**Magic number:** `20260890`

User request (2026-10-06): first, can §67 be tuned for lower timeframes?
Then: build a kihon EA that watches an **M1 and M5 price + chikou breakout
of the kumo** happening at **kihon times of the day on M15, M30 and H1**,
and explore ten high-probability scalps (trend or reversal) to trade at
those times. A standalone build; it shares no code path with the live EA.

### Part 1 — §67 on lower timeframes

§67's lab, rerun on two years of Yahoo H1 and H4, with a D1 bias filter
(the close beyond the D1 cloud and Tenkan past Kijun, from the previous
completed day), an inside-only dwell (closes strictly inside the cloud),
and tolerance 0. Pctile is against the same 400 placebo number sets.

| TF | Variant | Kihon trades | E @ 2R | Placebo median | Pctile |
|---|---|---|---|---|---|
| H4 | as §67 | 113 | −0.06R | +0.12R | 0 |
| H4 | + D1 bias | 29 | −0.43R | +0.11R | 0 |
| H4 | inside-only dwell | 41 | +0.10R | −0.06R | 70 |
| H1 | as §67 | 421 | −0.05R | +0.04R | 1 |
| H1 | + D1 bias | 169 | +0.02R | +0.03R | 44 |
| H1 | tol 0 + D1 bias | 58 | +0.30R | −0.00R | 97 |

The only pass (H1, tol 0 + D1 bias) is one of about eight variants tried on
58 trades, and on H1 the per-count profile is jagged (count 51: 31 trades,
19% win), so it is not a result. The D1 bias filter lifts **all** H1
breakouts (+0.09R vs +0.04R) whatever the dwell, so it helps through
trend, not the count. **The kihon dwell does not carry down from D1.**

### Part 2 — the intraday study

Data: **HistData M1** (bid, 2023-01 to 2026-09, 3.75 years) for XAUUSD,
XAGUSD, EURUSD, GBPUSD, USDJPY, AUDUSD, SPXUSD and NSXUSD, moved to
EET/EEST server time so the day opens at 00:00 as on XM. (Dukascopy
rate-limited the download; Yahoo keeps only 7–30 days of M1.) **HistData
stamps are New York local time and follow US daylight saving**, despite the
"EST" label. The first version of this section read them as fixed UTC−5,
which put every summer month an hour late. That was found while
calibrating §69 against MT5 (gold's daily break sat at 01:00 server time in
summer instead of 00:00), and every number below is from the corrected
rerun.

**Kihon windows** are §49's day clocks at tolerance 0: M15 candles 9, 17,
26, 33, 42, 51, 65, 76; M30 candles 9, 17, 26, 33, 42; H1 candles 9 and 17,
counted from the day open. A signal counts as kihon when its M1 bar sits in
any of them (about 4½ hours a day).

**Method.** Every scalp is simulated at every hour. The kihon subset is then
compared with all other hours and with **200 placebo timetables**: each
number moved 3–5 candles, capped at the day's reach. Signals fire on an M1
close and enter at the next M1 open. There is one signal per side per M15
candle. Risk must be 0.25–3 × ATR(M5) and at least 3 spreads. Outcomes are
at 1R, 1.5R, 2R and an M1-Kijun trail, with a 90-bar time stop and the stop
checked before the target inside a bar. Costs are a round trip per market
(gold $0.30, EURUSD 1.2 pips, US500 0.6, US100 2.0, …). "Clear" is the
family's `CheckAlign`: the close beyond Tenkan, Kijun and the cloud, and
beyond the high/low, Tenkan, Kijun and cloud 26 bars back.

| # | Strategy | All trades | Kihon trades | Kihon win @1R | Kihon E @1.5R | Other hours | Pctile |
|---|---|---|---|---|---|---|---|
| T1 | **M1 price+chikou turn clear of the kumo, M5 clear** (the requested trigger) | 130,169 | 27,107 | 47.6% | −0.156R | −0.152R | 19 |
| T2 | **M5 price+chikou turn clear, M1 clear** | 18,443 | 4,175 | 49.1% | −0.102R | −0.127R | 86 |
| T3 | Continuation: M1+M5 clear at the first minute of an M15 candle | 73,778 | 15,389 | 47.0% | −0.158R | −0.149R | 17 |
| T4 | M1 chikou turns clear while price is already clear, M5 clear | 43,537 | 8,795 | 47.9% | −0.168R | −0.153R | 8 |
| T5 | Break of the previous M15 candle's range, M1+M5 clear | 91,279 | 19,695 | 47.9% | −0.210R | −0.182R | 5 |
| T6 | M1 Kijun pullback, close back over Tenkan, M5 clear | 51,100 | 11,050 | 49.3% | −0.201R | −0.195R | 22 |
| R1 | 60-minute extreme, then a close back through the M1 Kijun | 117,951 | 25,473 | 49.3% | −0.168R | −0.169R | 70 |
| R2 | Failed M1 kumo break: back through the far edge within 5 bars | 92,657 | 19,586 | 49.6% | −0.169R | −0.183R | 76 |
| R3 | Stretch fade: > 2.5 ATR(M5) from the M5 Kijun, M1 TK cross back | 12,748 | 2,295 | 44.4% | −0.281R | −0.174R | 0 |
| R4 | Sweep of the previous M15 candle's extreme, closed back inside | 98,328 | 21,461 | 50.1% | −0.187R | −0.197R | 93 |

**Before costs every scalp is close to a coin flip:** E @ 1.5R between
−0.04R and +0.03R at kihon times and at other hours alike (R3 −0.10R at
kihon times), with a 47–50% win rate at 1R. The cost is **0.13–0.20R a
trade**, and that is the whole loss.

**Kihon windows add nothing tradable.** No scalp beats 95% of the placebo
timetables pooled (best R4 93, T2 86). Taking M15, M30 and H1 windows
separately gives 30 readings, and four pass 95: T2 on M15 (98.5), R4 on
M15 (97) and H1 (96), R1 on H1 (100). That is about what chance gives in
30 tries, and every one of them still loses −0.09 to −0.18R a trade after
costs. The kihon effect also flips sign by year and by market.

**Gold on its own shows nothing.** The first, wrong-clock version of this
section found gold's trend scalps at pctile 97–100, from H1 candle 17. With
the corrected clock gold sits at pctile 9–84 for every scalp (T2: 42).
That reading was an artefact of the timestamp error, not a New York-open
effect.

Verdict: **at M1/M5 scale there is no edge to time.** The kumo/chikou
breakout, the continuation, the pullback and the four reversals all sit at
50/50 before costs. Kihon times are no better than any other 4½ hours of
the day. As in §67, kihon timing is real only where the bars are large
enough for it to beat the spread (D1).

### The EA, as tested

Built because it was asked for, with the three trend triggers that share
the M1/M5 kumo machinery. The default is the least-bad one (T2). It is for
an MT5 confirmation of the study, not for the VPS.

- **Read** once per new M1 bar, on the bar that just closed (shift 1).
- **`InpTrigger`**: `TRIG_M5_BREAK` (T2, default) fires only on the M1 bar
  that closed an M5 bar: M5 is clear at shift 1 and not at shift 2, and M1
  is clear in the same direction. `TRIG_M1_BREAK` (T1) is M1 turning clear
  with M5's last closed bar clear. `TRIG_CANDLE_OPEN` (T3) is the first
  minute of an M15 candle with M1 and M5 clear.
- **Kihon gate**: the signal bar's open time is counted on M15, M30 and H1
  from the D1 open with `Bars()` (inclusive, §49), on the reachable
  numbers, within `InpKihonTol` (0). `InpKihonM15/M30/H1` switch each clock.
  **`InpKihonGate = false` trades every hour** — the control run that
  shows whether the gate does anything.
- **Stop:** the further of the Kijun and the cloud edge + `InpStopBufferATR`
  (0.2) × ATR — M5 lines and ATR(M5) for `TRIG_M5_BREAK`, M1 lines and
  ATR(M1) for the other two.
- **Entry:** market, first tick of the next M1 bar inside
  `InpMaxSpreadPoints` (40). The signal expires with that bar. Skipped
  when the stop is under `InpMinRiskATR` (0.25) × ATR(M5) or 3 spreads, or
  over `InpMaxRiskATR` (3) × ATR(M5). One trade per side per M15 candle,
  one position per symbol (the study let trades overlap).
- **Exit:** `EXIT_TARGET` (default), a TP at `InpTargetR` (1.5) × risk;
  or `EXIT_KIJUN`, an M1 close back beyond the M1 Kijun, the entry bar
  excepted. Either way the trade closes after `InpMaxHoldBars` (90) M1 bars.
- **Risk:** `InpRiskPct` (0.5%) of equity on the stop, or `InpFixedLots`,
  capped at `InpMaxMarginPct` (80%) of free margin. Order filling from the
  symbol.

### Status

Not compiled here: there is no MetaEditor on the dev machine. Compile it
in MetaEditor before testing. Suggested check: GOLDm#, Jan–Sep 2026, real
ticks, run twice, `InpKihonGate = true` and `false`. The study predicts
the same loss per trade either way, with the gated run trading about a
fifth as often.

## 69. The live VPS EA simulated on HistData M1, 2023–2026

**File:** `utilities/vps-sim/vpssim.py` (data: `utilities/vps-sim/download.py`).
A Python port of `ichimoku-h4-m1-vps-ea.mq5` as live (M5 tier off); the live
file was not touched.

User request (2026-10-06): simulate the current live VPS EA on the XM Ultra
Low Micro account (GOLDm#, 1 lot = 1 oz, 0.1 lot minimum).

### The port

Minute by minute on HistData XAUUSD M1 bid, server time (see the §68
timestamp note), constant $0.30 spread, 1:1000. At each M1 open the port does
what `OnTick` does on a new closed M1 bar:
- kumo-touch exits at that open's bid or ask;
- break-even (1 ATR, 0.5 on H1/H4, + 15 points);
- the chandelier (2 ATR spike lock, 0.5 on H1/H4, 1 ATR behind the peak of
  the forming tier bar, 0.3 ATR minimum step);
- entries, scanning H4 down to M15. Each needs:
  - the M1→tier chain aligned;
  - the future-cloud gate on the tier TF and the TF below;
  - H4 with the trade, or a flat H4 with H1 and its future cloud with it
    (M15/M30 only);
  - D1 with the trade on the H4 tier.

Smaller tiers are closed into a new bigger one (supersede). Sizing is the
live bands on equity with floating P/L, against 2 × ATR, floored to 0.01 and
lifted to 0.1. The 8 × ATR disaster stop is a broker stop, checked against
each bar's range. No swaps and no slippage are modelled.

### Calibration against MT5 real ticks (§50, $100 each year)

| Year | MT5 | Port |
|---|---|---|
| 2024 | ruined 2024-08-02 | ruined **2024-08-02** |
| 2025 | +$14,646, PF 2.03 | **+$14,658, PF 2.05** |
| 2026 to 09-19 | +$13,295, PF 1.52 | +$1,396, PF 1.04 |

2026 diverges in the account path, not the edge. Run at a fixed 0.1 lot,
the port's 2026 tier profit factors are H4 2.21, H1 1.57, M30 1.53, M15 1.24
(MT5 money PFs: 1.61, 1.53, 1.62, 1.25). In every start-date and spread
variant the port reaches about $11k by June 2026, then a June–August run of
stacked H4/H1/M30 losses takes it to about $1.5k. On 2026-06-30 H4, H1 and
M30 opened short within three minutes and lost 34% of equity together. A
few big trades decide the year, so the compounded figure is fragile in both
directions.

### Results

**Edge at a fixed 0.1 lot** (profit factor on price points):

| Year | All | M15 | M30 | H1 | H4 |
|---|---|---|---|---|---|
| 2023 (Apr–Dec) | **0.95** | 0.89 | 0.84 | 1.00 | 1.92 |
| 2024 | 1.05 | 0.96 | 1.05 | 1.18 | 1.26 |
| 2025 | 1.41 | 1.21 | 1.31 | 1.61 | 2.71 |
| 2026 | 1.46 | 1.24 | 1.53 | 1.57 | 2.21 |

2023 has never been run in MT5. Only H4 made money that year.

**With the live risk bands:**
- From $100, mid-April 2023: ruined 2023-07-28.
- One continuous account from 2023-04-15: $100 ruined 2023-07-28; $1,000
  ruined 2023-09-20; $10,000 down to $245 by the end of 2023 and ruined
  2024-09-04.
- A new account every two weeks from 2023-04 to 2025-09 (65 starts), each
  run for 12 months:

| Risk plan | Start | Ruined | Below start | Median end | Median max DD |
|---|---|---|---|---|---|
| **live** (M15 1 / M30 5 / H1 10 / H4 20%) | $100 | **60%** | 62% | $0 | 100% |
| live | $1,000 | 9% | 52% | $412 | 98% |
| live | $10,000 | 0% | 12% | $22,355 | 47% |
| live × 0.5 | $100 / $1,000 | 0% / 0% | 26% / 29% | $317 / $3,234 | 78% / 78% |
| live × 0.25 | $100 / $1,000 | 0% / 0% | 3% / 3% | $229 / $2,601 | 53% / 49% |
| tier-3 bands everywhere (0.1/0.2/1/2%) | $100 / $1,000 | 0% / 0% | 0% / 0% | $186 / $1,514 | 35% / 19% |

A continuous $1,000 account from April 2023 to September 2026 ends at
$16,675 at × 0.5 (92% max DD), $14,168 at × 0.25 (68%) and $4,348 on the
tier-3 bands (28%). At the live bands it is ruined in 2023.

### Reading

- **The entries have an edge in 2024–2026 but not in 2023.** The losses
  come from the sizing. Below $7k, H4 risks 20%, H1 10% and M30 5% of
  equity on a 2 × ATR reference. The kumo-touch exit and the 8 × ATR
  disaster stop let one trade lose several times that. Several tiers can be
  open the same way at once (M30 does not supersede a running H1, and so
  on), so a reversal hits them together.
- **The live bands ruined 60% of $100 starts within a year.** Halving every
  band removed ruin across all 65 starts while keeping most of the upside.
  This is a risk-input change only: the `InpRiskPct*` inputs can be set in
  the EA's properties on the terminal, so no code edit is needed.
- **From the live balance, $100 (user, 2026-10-06).** Every plan was started
  from $100 each week from 2023-04 to the end of the data (weekly starts
  overlap, so they are not independent). Twelve months ahead:

  | Plan | Ruined | Below $100 | Median end | Reached $1k | Median max DD |
  |---|---|---|---|---|---|
  | live | 60% | 62% | $0 | 36% | 100% |
  | live, 2025+ starts only | 23% | 23% | $19,522 | 77% | 96% |
  | live × 0.5 | 0% | 23% | $303 | 43% | 78% |
  | live × 0.5, 2025+ starts | 0% | 0% | $9,928 | 100% | 72% |
  | live × 0.25 | 0% | 2% | $249 | 33% | 53% |
  | tier-3 bands | 0% | 0% | $188 | 0% | 35% |

  At $100 the 0.1-lot minimum lifts the smaller plans' M15/M30 orders above
  their nominal %, which the simulation includes.
- Caveats: one data feed (HistData, not XM's), constant spread, no swaps (they
  would hurt the multi-day H1/H4 trades) and no slippage. A real-tick MT5
  run of 2023 is the check to make before acting on the 2023 finding.

## 70. M1 chikou breakout to unraided liquidity

**File:** `experimental-m1-chikou-liquidity-ea.mq5`
**Magic number:** `20260891`

A standalone EA on **one timeframe, M1**. No bias timeframe, no stack, no
higher-timeframe filter. It joins three ideas: the live build's chikou
test, the unraided liquidity of §52 as the target, and a "free to move" road
from the entry to that target. It runs once per closed M1 bar, holds one
position per symbol and exits only at its SL or TP.

### Entry: the chikou span breakout

The live VPS build's chikou test (`CheckAlign`), applied to the chikou alone.
For the last closed bar, the chikou (its close, plotted `Kijun` = 26 bars
back) must, for a **buy**, be:

- above the **cloud** where the chikou is plotted (above both spans there),
- above the **price** 26 bars back (that candle's high),
- above the **tenkan and kijun** 26 bars back.

A **sell** is the mirror: below the cloud, the low, the tenkan and the kijun.
`InpChikouBothLines = false` accepts the tenkan *or* the kijun instead of
both. It is a **breakout**, so the test must be newly true: it passes on the
closed bar and did not pass the same way on the bar before.

### Target: unraided M1 liquidity

The nearest unraided M1 swing beyond the entry becomes the broker-side TP: a
high above for a buy, a low below for a sell. It is found with the
`po3-levels` rules (§52), ported verbatim from §53/§58: strictly beyond the 6
candles before, at least as far as the 6 after, within the last 100 candles,
and unraided while no later wick (the live candle included) has traded beyond
it. No level means no trade. `InpLiqTPOffsetPoints` pulls the TP in front of
the level.

### Free to move

A level counts as an obstacle only when it lies **strictly between** the
start and the target. Anything beyond the target is never reached, because
the TP fills first.

- **Price** (`InpPriceFree`): the M1 tenkan, kijun and both cloud edges at
  the closed bar must not lie between the entry and the target.
- **Chikou** (`InpChikouFreeBars`, 9): over the bars the chikou walks into
  next (shifts 26, 25, ...), no candle (its high for a buy, low for a sell),
  tenkan, kijun or cloud edge may lie between the chikou and the target.
  `0` turns the chikou road check off.

- **Forming swings** (`InpFormingFree`, on): a swing needs 6 closed candles
  on its right before it counts, so the newest level the chart or the EA can
  see is 7 bars old. A high (low) on one of the candles from shift 2 to
  shift 6 that already beats the 6 candles to its left, and that nothing
  newer (the live candle included) has traded beyond, is liquidity the chart
  will mark a few minutes later. If one lies between the entry and the
  target, the trade is skipped. The breakout candle's own wick (shift 1) is
  left out, because it is the breakout, not resting liquidity.

The "no unraided level against the trade on the way" condition holds
automatically for *confirmed* levels, since the target *is* the nearest
unraided level in the trade's direction. Forming swings are what that misses.

**Why the forming-swing rule.** On HistData gold M1, 2023 to Oct 2026, a
study of the EA's trades (spread ignored, touch before the kijun stop) found:

| EA trades | Share | Forming swing | Target | Target before stop |
|---|---|---|---|---|
| No nearer forming swing | 22% | — | — | 63% |
| Forming swing from the 5 candles before the breakout | 22% | 0.6 ATR | 1.6 ATR | 52% |
| Only the breakout candle's own wick | 55% | 0.19 ATR | 1.2 ATR | 62% |

The middle row is the one the rule removes. 12% of breakouts have no
confirmed level at all (skipped), and in 96% of those a swing is forming.

### Stop loss and size

`InpSLMode` places the stop behind the M1 kijun (`SL_KIJUN`, default), the
far edge of the M1 cloud (`SL_CLOUD`), or the further of the two
(`SL_FURTHER`), at the closed bar, pushed out by `InpSLBufferPoints`. The line
must sit behind the entry by at least the broker's stop level, or there is no
trade. Size follows the §58 regime: 1% of equity below $7000, 0.5% to $13000
and 0.1% above, measured on the distance to the stop and capped at 80% of free
margin.

### Simulated: no edge

`utilities/m1_chikou_liquidity_sim.py` replays the EA's rules on the
`vps-sim` data (HistData gold M1 bid bars, Jan 2023 to Oct 2026). It decides
on the closed bar, enters at the next open, uses a constant $0.30 spread, and
takes SL first when SL and TP fall in the same bar. Results are in R (the
entry-to-stop distance).

| Run | Trades | Win | Per trade | PF |
|---|---|---|---|---|
| The EA as built (kijun SL, forming rule on) | 18,071 | 52% | −0.23R | 0.52 |
| Same, forming rule off | 20,869 | 50% | −0.23R | 0.53 |
| Same, zero spread | 19,285 | 62% | −0.02R | 0.94 |
| Best M1-only variant: further of kijun/cloud SL, stop ≥ 2 ATR, price also beyond the lines and cloud | 21,461 | 70% | −0.12R | 0.61 |
| Best variant, zero spread | 22,610 | 76% | −0.01R | 0.96 |
| Best variant + H1 and H4 CheckAlign bias agreeing | 3,204 | 72% | −0.10R | 0.64 |

Per year the EA as built ran −0.38R / −0.28R / −0.16R / −0.10R
(2023 → 2026). Nothing tried turned it positive, in sample (2023–24) or
out (2025–26). That covers: SL mode, a minimum stop in ATR, a minimum
reward:risk (1 or 2), the TP at 50% or 80% of the way, break-even at 0.5R or
1R, time stops (30, 120 bars), sessions (9–17, 15–19, 10–13 server time),
swing sizes 3/3, 12/12 and 24/24 with a 300-bar lookback, long only, short
only, and H1/H4 bias.

**The reason is the signal, not the exits.** After an M1 chikou breakout,
price is further in the trade's direction only 48–50% of the time at every
horizon from 5 to 480 minutes. The mean move is a few cents (−0.02 to
+0.2 ATR, the long end being gold's uptrend), against a $0.30 spread. The
liquidity target sits closer than the kijun stop (median reward:risk 0.47),
so the high win rate is bought with small wins, and at zero spread it nets
to about nothing. That matches §64 and §68: M1 Ichimoku breakouts on gold are
a coin flip before costs.

**Status:** compiled clean in MetaEditor (0 errors, 0 warnings); simulated,
not backtested in MT5. Not worth running live in this form.

## 71. M1 liquidity sweep, then chikou breakout

**File:** `experimental-m1-liquidity-sweep-chikou-ea.mq5`
**Magic number:** `20260892`

The follow-up to §70. There, unraided liquidity was the *target* of a chikou
breakout, and the breakout turned out to be a coin flip. Here the liquidity is
the *reason to enter*: a stop hunt through an unraided level, then the turn
back. One timeframe, M1, nothing above it.

### Rules

- **Sweep:** closed bar 1's wick trades beyond an unraided M1 swing, found
  with the `po3-levels` rules of §52 (strictly beyond the 6 candles before,
  at least as far as the 6 after, all 6 right-hand candles closed, within the
  last 100 candles). The level must have been unraided until bar 1. A swept
  **low arms a long**, a swept **high arms a short**.
- **Trigger:** a chikou breakout in the armed direction within
  `InpSweepWindow` (90) bars of the sweep, the sweep bar included. It uses
  the live VPS build's chikou test (§70): above the cloud, the high, the
  tenkan and the kijun 26 bars back, newly true on the closed bar. Entry at
  the next open. The oldest live sweep is kept, so the stop covers the whole
  run; when it ages out, the newest sweep inside the window takes over.
- **SL:** the sweep's extreme, the furthest wick from the sweep bar to the
  trigger bar. A sell's stop is lifted by the spread, since it trips on the
  ask. A stop under `InpMinStop` (2.0 in price, $2 on gold) is skipped.
- **TP:** `InpTargetR` (3) times the stop distance.
- **Size:** the live VPS build's regime for its lowest tiers (M5/M15): 1% of
  equity below $7000, 0.5% to $13000, 0.1% above, capped at 80% of free
  margin. On M1 it is measured on the **actual stop distance**
  (`InpM1SizeBasis = SIZE_STOP`), so a stop-out loses exactly that %.
  `SIZE_VPS_ATR` sizes it as the VPS does, against ATR(tier) ×
  `InpRiskATRMult` (2); the M5 tier uses that by default (see below). One position per symbol, exits at SL or TP only. A
  sweep seen while a position is open does not arm.

### Sizing basis

The VPS build has no entry stop, so it sizes on a reference distance of
2×ATR. This EA has a real stop, and the sweep stop is usually wider than that
reference: stop / (2×ATR(M1)) is 1.6 / 2.2 / 3.0 / 3.9 / 4.9 at the 10th / 25th
/ 50th / 75th / 90th percentiles. On the VPS basis a nominal 1% trade
therefore loses about 3% at its stop. The trades from the table below,
compounded with GOLDm#'s contract (1, 0.1 minimum lot, 0.01 step, 1:1000):

| Start | On the actual stop (default) | VPS basis (2×ATR) |
|---|---|---|
| $100 | $2,356, max DD 35%, worst loss 4.6% | $6,649, **max DD 96%**, worst loss 15% |
| $10,000 | $17,934, max DD 5% | $27,042, max DD 20% |

At $100 the 0.1-lot minimum lifts 20 of the stop-based trades above 1%
(hence the 4.6% worst loss). The user kept the stop basis (2026-10-06); the
VPS basis stays as a switch.

### Simulated

`utilities/m1_sweep_chikou_sim.py`, same data and conventions as §70 (HistData
gold M1, Jan 2023 to Oct 2026, $0.30 spread, SL first on a tie, results in R).

| Year | Trades | Win | Per trade | PF | Max DD |
|---|---|---|---|---|---|
| 2023 | 449 | 30% | +0.18R | 1.25 | 36R |
| 2024 | 620 | 27% | +0.10R | 1.13 | 35R |
| 2025 | 793 | 28% | +0.10R | 1.14 | 38R |
| 2026 | 703 | 30% | +0.19R | 1.27 | 22R |
| **All** | **2,565** | **29%** | **+0.14R** | **1.19** | **38R** |

Longs made +0.24R per trade (PF 1.35) and shorts +0.03R (PF 1.04).

**How the setting was chosen.** The first grid (566 configurations over
2023–24) included the §70 liquidity target, sweep-and-close-back entries,
stop buffers, minimum stops in ATR and swing sizes 6/12/24. Only 9 of them
were positive, and the best of those lost in 2025–26. Two things worked:

- A **minimum stop in dollars**. Small M1 stops are mostly spread.
- A **wide fixed target** instead of the next liquidity level.

In the 80-configuration neighbourhood (window 20–90 bars, minimum stop
$2–$5, target 3–6R), 53 were positive overall and 25 in all four years. The
one carried into the EA (90 bars, $2, 3R) was picked after seeing all four
years, so the table above is not an out-of-sample result.

**What the sweep adds — the placebo.** The same rules with every sweep moved
500–5000 bars at random (20 seeds) still made **+0.075R** per trade (range
+0.017 to +0.136R), nearly all on longs. Wide targets on longs paid in gold's
2023–26 bull run whatever the timing. The real sweeps beat all 20 placebos,
so the sweep timing adds about **+0.06R** per trade. The rest is gold's
trend, which the shorts (+0.03R) do not share.

Other findings:

- **Zero spread** gives +0.15R. With $2+ stops the spread costs little.
- **The plain breakout of §70** has −0.01R gross. The sweep is the first M1
  entry in this repo with a positive gross edge, small as it is.
- **Sweep and close back inside** (no chikou) is +0.016R gross and −0.33R
  after spread, with a sweep-extreme stop and the liquidity target.

### The M5 tier (added 2026-10-06)

The same rules also run on **M5** as a second tier (`InpM5Tier`, on). Swings,
the 90-bar window and the lookback count M5 candles, and the minimum stop
($2) and the 3R target are the M1 values, not tuned for M5. Each tier holds
one position, tagged by its comment (`M1 sweep chikou` / `M5 sweep chikou`),
so an M1 and an M5 trade can run side by side, each risking the regime's %.
A position of this magic whose comment names neither tier blocks both.

Simulated on M5 bars resampled from the same HistData M1 (`prep(5)` in
`m1_chikou_liquidity_sim.py`):

| M5, 90 bars, $2, 3R | Trades | Per trade | PF | Max DD |
|---|---|---|---|---|
| All, 2023–Oct 2026 | 696 | +0.135R | 1.19 | 39R |
| Per year 2023 / 24 / 25 / 26 | | −0.09 / +0.36 / +0.22 / +0.04R | | |
| Longs / shorts | | +0.29R / −0.03R | | |
| Zero spread | 691 | +0.154R | 1.21 | 30R |
| **Placebo (sweeps moved at random, 20 seeds)** | | **+0.163R** (+0.08 to +0.25) | | |

**On M5 the sweep adds nothing.** The real sweeps beat 7 of 20 placebos
(13 of 20 with a 60-bar window and $3 stop). Of a 120-setting grid, 104 were
positive overall and none in all four years, since 2023 lost in every one.
The M5 profit is gold's uptrend on longs, which random timing earns too. The
stops are wide (median $11, 2.6×ATR(M5)), so the trades hold long enough to
ride the trend.

Account effect (stop-based sizing, GOLDm# contract, trades merged by time):

| Tiers | Trades | From $100 | From $10,000 |
|---|---|---|---|
| M1 only | 2,565 | $2,356, max DD 35% | $17,934, max DD 5% |
| M5 only | 696 | $158, max DD 50% | $13,573, max DD 18% |
| M1 + M5 | 3,261 | $5,324, max DD 34% | $19,238, max DD 19% |

`InpM5Tier = false` runs the M1 tier alone.

**M5 on the live VPS sizing (2026-10-06).** At the user's request the M5 tier
sizes exactly as the live VPS M5 tier does: the same 1% / 0.5% / 0.1%,
measured against 2×ATR(M5, 14) (`InpM5SizeBasis = SIZE_VPS_ATR`, the
default; `InpATRPeriod` 14). M1 stays on its actual stop
(`InpM1SizeBasis = SIZE_STOP`). The sweep stop on M5 is 1.4 / 2.6 / 4.9×
that reference (10th / 50th / 90th percentile), so an M5 stop-out loses
about 2.6× the nominal %:

| M5 sizing | M5 alone from $100 | M5 alone from $10,000 | M1 + M5 from $100 | M1 + M5 from $10,000 |
|---|---|---|---|---|
| Actual stop | $158, DD 50% | $13,573, DD 18% | $5,324, DD 34%, worst loss 4.6% | $19,238, DD 19% |
| **VPS 2×ATR (default)** | $119, DD 78% | $14,127, DD 64% | **$3,178, DD 68%, worst loss 19%** | $20,664, DD 41% |

`InpM5SizeBasis = SIZE_STOP` puts M5 back on the actual stop.

### M15, M30 and H1 tiers (added 2026-10-06)

Three more tiers run the same rules on their own candles (`InpM15Tier`,
`InpM30Tier`, `InpH1Tier`, all on). They use the same untuned settings (90-bar
window, $2 minimum stop, 3R), so an H1 sweep may wait up to 90 hours for its
breakout. Every tier holds one position, tagged `M15 sweep chikou` and so on.

**Risk.** The user chose 1% / 0.5% / 0.1% on every tier, measured on the
actual stop (`InpM15SizeBasis` / `InpM30SizeBasis` / `InpH1SizeBasis =
SIZE_STOP`), rather than the live VPS figures. M5 keeps the VPS sizing
chosen earlier. The VPS's own M30 (5%) and H1 (10%) on 2×ATR were simulated
first and **wipe out a $100 account** on either tier alone. With all five
tiers, $10,000 suffers a 100% drawdown (worst single loss 60%), because the
sweep stops are about 2.5× that reference.

Simulated per tier (same data and settings):

| Tier | Trades | Per trade | PF | 2023 / 24 / 25 / 26 | Longs / shorts | Placebo | Beats placebo | Median stop |
|---|---|---|---|---|---|---|---|---|
| M15 | 265 | +0.26R | 1.37 | −0.14 / +0.33 / +0.52 / +0.21 | +0.55 / −0.08 | +0.26R | 12/20 | $19 |
| M30 | 128 | +0.31R | 1.46 | −0.08 / +0.27 / +0.55 / +0.88 | +0.71 / −0.25 | +0.27R | 12/20 | $25 |
| H1 | 69 | +0.22R | 1.31 | +0.25 / +0.39 / +0.07 / +0.07 | +0.82 / −0.33 | +0.32R | 6/20 | $37 |

Same story as M5: the sweep adds nothing above M1. Random timing earns as
much, all of it on longs, and shorts lose on every tier. H1 has only 69 trades.

Account (trades merged by entry time; the 0.1-lot minimum included):

| Tiers, as built | From $100 | From $10,000 |
|---|---|---|
| M1 + M5 | $3,178, DD 68%, worst loss 19% | $20,664, DD 41% |
| M15 + M30 + H1 | $227, DD 80%, worst loss 21% | $13,911, DD 14% |
| **All five** | **$7,866, DD 93%, worst loss 19%** | $22,086, DD 56% |
| All five, M5 also on the stop | $9,344, DD 50%, worst loss 8% | $21,705, DD 21% |

From $100 the higher tiers are dominated by the **0.1-lot minimum**. A $25–37
stop at 0.1 lot is $2.50–3.70, 25–37% of the account, whatever the %. Their
risk only reaches the intended 1% once the account is a few hundred dollars
per tier.

The file name still says `m1`. It is kept so the references stay valid.

### Profitability adjustments (2026-10-06)

Three changes from a round of tests, plus one tier switched off, are now the
defaults:

1. **M5 sized on its actual stop** (`InpM5SizeBasis = SIZE_STOP`). VPS sizing
   made an M5 stop-out lose about 2.6× its %.
2. **Shorts on M15, M30 and H1 only while H4 is bearish**, using the live
   build's `CheckAlign` on the last closed H4 bar (`InpM15ShortH4` /
   `InpM30ShortH4` / `InpH1ShortH4`). Longs, and the M1 and M5 tiers, are not
   filtered.
3. **Minimum-lot guard** (`InpMinLotRiskMult = 2`): a trade is skipped when
   the broker's minimum lot would lose more than 2× the regime's % at its
   stop.
4. **M5 tier off** (`InpM5Tier = false`), since the sweep has no edge there.

The H4 short filter, per tier, 2023–24 / 2025–26:

| Tier | Before | With the filter |
|---|---|---|
| M15 | +0.10 / +0.42R | +0.33 / +0.65R |
| M30 | +0.10 / +0.52R | +0.38 / +0.75R |
| H1 | +0.23 / +0.20R | +0.63 / +0.44R |

On M1 every direction filter tried hurt, in at least one half:

| M1 filter | 2023–24 / 2025–26 |
|---|---|
| None | +0.13 / +0.14R |
| Long only | −0.01 / +0.05R |
| H4 bias on both directions | −0.08 / +0.03R |
| D1 bias on both directions | −0.03 / +0.09R |
| H4 short filter | +0.01 / +0.05R |

Other tests, not adopted:

- TP 2R or 4R: mixed by tier.
- Trading hours on M1: no stable pattern.
- Spread $0.15 instead of $0.30: little change at $2+ stops.

Account effect (stop-based sizing except where noted, trades merged by entry
time):

| Version | From $100 | From $10,000 | Per trade, 2023 / 24 / 25 / 26 |
|---|---|---|---|
| Five tiers, M5 VPS-sized (before) | $7,866, DD 93% | $22,086, DD 56% | +0.08 / +0.17 / +0.17 / +0.18R |
| 1 only | $9,344, DD 50% | $21,705, DD 21% | |
| 1 + 2 | $14,192, DD 38% | $24,771, DD 6% | +0.15 / +0.20 / +0.21 / +0.16R |
| 1 + 2 + 3 | $14,340, DD 37% | $24,911, DD 6% | |
| **1 + 2 + 3, M5 off (new defaults)** | **$13,181, DD 32%** | **$22,228, DD 6%** | +0.22 / +0.17 / +0.21 / +0.18R |

The H4 short filter was picked after seeing the data, from about 100 trades
per tier per half. Above M1 the profit still rides gold's 2023–26 uptrend.

### MT5 tests (2026-10-06): the simulation did not hold up

The user ran the EA in the MT5 tester: GOLDm#, XMGlobal-MT5 5, "every tick"
(ticks generated from M1 bars, not real ticks), 2026-01-01 to 2026-10-05,
$100 at 1:1000.

| Run | Final balance |
|---|---|
| M1 only | $126.51 |
| M1 + M5, both on the stop | $220.79 |
| M1 + M5, M5 sized the VPS way (2×ATR) | $373.37 |
| All five tiers, M5 VPS-sized | **−$0.06** (wiped out) |
| The "profitability" defaults: M1, M15, M30, H1, H4 short filter, min-lot guard 2× | **$21.75** |

Per tier, from the EA's journal (entries matched to their SL/TP fills):

| Tier | Run | Trades | Per trade |
|---|---|---|---|
| M1 | M1 only | 764 | −0.02R |
| M1 | profitability defaults | 942 | −0.09R |
| M5 | all five | 168 | **+0.29R** |
| M15 | all five | 49 | −0.10R |
| M30 | all five | 22 | −0.09R |
| H1 | all five | 20 | −0.20R |

**What went wrong:**

1. **The minimum-lot guard broke M1.** At $100 a stop over $20 cannot be
   sized down to 2% even at the 0.1-lot minimum, so the guard skipped
   almost every wide-stop M1 trade: 4 kept against 127 without it.
   On XM's feed those are the trades that pay (stops over $40: +0.53R).
   Losses then shrank the account and the guard skipped more. In the
   simulation, which started in 2023, the account grew out of that zone
   within months, so the guard barely bound. The recommendation was
   wrong for a small account starting now.
2. **M1 has no edge on XM's feed.** M1 lost −0.02R per trade in MT5 against
   +0.19R in the simulation for 2026. Only 123 of 942 MT5 M1 trades also
   appear in the simulation (same minute and side); 97% of those have the
   same outcome. So the EA follows its rules exactly, but the M1 sweeps
   themselves differ between HistData and XM. The small M1 edge found on
   HistData (+0.06R over placebo) does not transfer.
3. **M15, M30 and H1 cannot be sized on a small account.** At gold above
   $4,000 their 2026 stops were mostly $22–210, with H1 reaching $645. The
   matched MT5 and simulated trades have the same stops to the cent, so
   this is the market, not a bug. Even at the 0.1-lot minimum one H1
   stop-out can lose $64.
4. **M5 was the best tier in MT5** (+0.29R over 168 trades), although the
   simulation's placebo said its sweep timing adds nothing over gold's
   trend.

**Defaults changed back:** M1 and M5 on, M15/M30/H1 off, guard off
(`InpMinLotRiskMult = 0`), every tier on its stop. That is the $220.79 run.
One 9-month window in a strong gold year is not evidence of an edge. The
next check is the same settings in MT5 over 2024 and 2025, with "every tick
based on real ticks".

**Status:** compiled clean in MetaEditor (0 errors, 0 warnings). Simulated
only. Next step: an MT5 real-tick backtest on XM's feed. At 1% risk a 38R
drawdown is about 32% of equity (compounded), so test at lower risk before
any live use.

## 72. PO3 levels and kihon suchi ported to TradingView

**File:** `experiments/po3-levels.pine`
**Source:** `experiments/po3-levels.mq5` v1.54 (§38, §52, §60, §61, §63)
**Magic number:** none — an indicator, it places no orders.

The chart tool of §38 re-cut as one Pine v6 indicator, so the levels, the
counts and the two liquidity tools can be looked at on TradingView as well as
in MT5. Everything the .mq5 draws is in the one script: the PO3 grid and its
labels, the kihon marks on the chart, the count ladder, the segment block, the
schedule timetable, the unraided liquidity, the unmitigated fair value gaps,
the candle countdown and the session clock.

The point of the port is that the numbers had to stay the same. The EAs in
this repo use the same level arithmetic and the same counting convention, so a
port that counted one bar differently would make the chart and the EAs
disagree about what "on a kihon number" means.

### Ported unchanged

- **The grid.** Every ticked power of three from 1 to 19683, a window of
  `eachSide` levels each side of price, and a level that lands on two grids is
  kept once, owned by the **highest** number. The 1 grid draws `eachSide * 3`
  levels each side because it subdivides the 3 grid, and it is skipped unless
  the chart is M1. The epsilon in the floor is kept: a price sitting exactly
  on 2952.45 with PO3 2187 divides to 134.99999999999997, and a bare floor
  would anchor the window one level low.
- **The labels** carry the owning PO3 number (not the price), start
  `labelShift` bars right of the developing candle, and only grids at or above
  `labelMinPO3` are labelled.
- **The kihon list** is 9, 17, 26, 33, 42, 51, 65, 76, 129, 172, 226, 257,
  with the first three as the simple numbers. The compound toggle removes
  entries four and up, so "past 257" becomes "past 26" when they are off.
- **The counting convention** is the .mq5's: inclusive at both ends, the
  candle at the anchor is candle 1, so 17 + 17 - 1 = 33 and the compound spans
  share a turning candle. The nearest-number rule, the strictly-above "next"
  rule and the "KS / KS ±n / n in m" tail states are the .mq5's.
- **The panels.** The count ladder keeps each block's own anchor — week in
  days/H4/H1, month in H4/H1/M30, day from H1 down to M5 plus the nested
  M1@N row that restarts at every kihon H1 candle. The segment block opens by
  itself while an H4 or H1 is standing on a kihon number and closes when that
  candle ends. The schedule panel keeps the 9–33 window, the "done / NOW /
  due" states, the `~` on projected times and the lime/orange colouring.
- **The liquidity tie rule**: strictly beyond the candles on the left, at
  least as far as those on the right, so the oldest of a run of equal highs
  is the swing; a later candle that only matches it has not raided it. The
  raid must trade beyond. A wick raid is read off the live candle; a close
  raid waits for the candle to close. The last raided high and low stay as a
  dashed line from the wick to the raid candle (solid at width 2 and up,
  where MT5 cannot draw a dash either).
- **The gaps.** Three-candle imbalances, four mitigation modes, the trigger
  being the far edge, the middle or the near edge, boxes from the middle
  candle to the right edge, and the close-beyond mode reading closed candles
  only while the wick modes include the live one.

### What Pine forced to change

1. **No buttons.** The three kihon blocks are switched by inputs. The segment
   block still opens by itself while an H4 / H1 kihon candle runs, which is
   the one automatic behaviour the .mq5 had.
2. **No timer.** Pine recomputes on a tick, so the countdown and the session
   clock freeze between ticks on a quiet market. The panel is rebuilt once a
   minute and on every new bar — M1 is the finest thing it counts, so nothing
   in it can change faster.
3. **No locked timeframe** for the liquidity and FVG scans. A newest-to-oldest
   walk over another timeframe's bars cannot be written inside
   `request.security`, and every substitute changes the tie rule. Both scans
   follow the chart timeframe, which is the .mq5's default.
4. **No z-order.** Lines and labels always sit above the candles, so "draw the
   grid behind them" has nothing to act on.
5. **No font or pixel control.** Label sizes are TradingView's five steps and
   the panels are pinned to one of the nine chart corners rather than to an
   X/Y. The panel text is monospaced, which is what makes its column padding
   line up.
6. **The session clock restarts** when the script is recompiled or its inputs
   change. The .mq5 parked the start in a terminal global so it survived a
   timeframe change; Pine has no such storage.
7. **The schedule panel reads a real IANA timezone** (default
   `Pacific/Port_Moresby`) instead of a fixed UTC offset, so it survives DST.
8. **The 500-object cap.** TradingView keeps the 500 most recent labels,
   lines and boxes, so "number every candle" plus all three panels plus the
   grids can clip the oldest drawings. `max_bars_back` is 2000 so a day of M1
   marks (1440 bars) survives.
9. **The label colour** is an "own colour" checkbox rather than a colour
   input whose "none" value means the same thing.
10. **Series state runs on every bar.** `ta.change()` and `ta.barssince()`
    carry state from bar to bar, so neither can sit inside an `if` branch or
    behind `barstate.islast` — the bars it skipped would leave the count
    reading from a stale run. The four calendar-change flags are therefore
    computed unconditionally at the top of the anchor helper, before the
    requested kind is chosen, and the chart's own count is taken once per bar
    at global scope for every anchor, the input only picking which result is
    drawn. This is also why the counts can be requested from other timeframes
    while the drawn one cannot: inside `request.security` the same helper is
    re-evaluated in that timeframe's context, which is exactly what a
    higher-timeframe count needs.
11. **`for 0 to size - 1` counts DOWN on an empty array.** Pine's `for`
    walks towards the end bound, so a zero-length block makes `size - 1` equal
    to -1 and the loop runs with index 0 anyway — a runtime "index out of
    bounds". Every column of the panel, and the merged level list behind it,
    therefore takes its array size into a local, tests it, and only then
    loops. This is the one difference a panel with a block switched off shows
    immediately: the schedule panel is off by default, so its column is
    empty, and an unguarded loop would fault on the last bar.

### Counts that are not bar counts

The MQL5 asks the terminal for the bars between two times on any timeframe.
Pine cannot; the panel therefore counts *elapsed periods* for the segment rows
(M15, M5, M1) and for the nested M1@ row. In a continuous session that is
exactly the number of finer candles that have opened; a broker's daily
maintenance break inside the candle makes the count read a few high. The
schedule panel is not affected — it reads real bar opens from a rolling record
of each timeframe's opens.

### Using it

Paste the file into the Pine Editor, save it, and add it to a chart. The
script requests 1M, 1W, 1D, 240, 60, 30, 15 and 5 minute data, so a chart with
only a few hundred bars shows "no data" in the panel rows until the history
arrives. Everything is under the indicator's Settings dialog, in the same
groups the .mq5 used.

**Status:** hand-reviewed against v1.54 line by line, then compiled and run
on TradingView (2026-10-24, clean compile, panels and marks drawing). Three
things the first runs caught, all fixed and documented above: a parameter named
`text` (a reserved namespace), `ta.*` state read behind conditionals (item 10),
and the empty-array `for 0 to size - 1` count-down in the panel columns
(item 11). The arithmetic and the counting rules are the ported parts; the
drawing conveniences are TradingView's.

## 73. Review fixes — every finding of the 2026-11-04 review behind a switch

**File:** `experimental-bottomup-stack-review-fixes-vps-ea.mq5`
**Magic number:** `20260893`
**Simulator:** `utilities/vps-sim/vpssim.py`, new flags (see below)

User request (2026-11-04): a full review of the live VPS EA for defects and
for changes that could make it more profitable, then this experimental copy
with a switch for each finding. A copy of `ichimoku-h4-m1-vps-ea.mq5` as of
`ce90786`. The live file was not touched. **With every switch off it runs the
live logic exactly.** The defaults turn the defect fixes on and leave the
strategy changes off.

| # | Input | Default | What it changes |
|---|---|---|---|
| 1 | `InpOnePosition` | **on** | A running tier blocks itself **and every smaller tier**. Live: the scan `continue`s past a running tier, so M30/M15 open on top of a running H1/H4. The header's "one position per symbol" was never enforced (flagged in §30 and §37, never decided). §69 found the 2026-06-30 loss of 34% came from H4, H1 and M30 shorts opening within three minutes. A bigger tier can still supersede a smaller one. |
| 2 | `InpSizeOnCloudDist` | off | Lots are sized on `max(ATR × InpRiskATRMult, distance from the entry side to the tier's cloud edge)`, capped at the disaster-stop distance. Live sizes on 2 × ATR, but the real exit is the cloud touch or the 8 × ATR stop. A trade far from its cloud is sized smaller. |
| 3 | `InpPeakSinceEntry` | **on** | The chandelier peak comes from M1 bars since entry. Live uses the high/low of the **forming tier bar**, which on H4 can include up to four hours of prices from before the entry. The trail starts tighter than designed, worst on a re-entry inside the same bar, which inherits the stopped trade's peak. The R4 restart rebuild also scanned the whole open bar; it now folds M1 bars from the entry minute. |
| 4 | `InpArmOnPeak` | **on** | The chandelier arms once the **peak** has reached the threshold. Live checks the bid once a minute, so a spike to +2 ATR that comes and goes inside the minute is recorded as the peak but never arms the M15/M30 spike lock. |
| 5 | `InpRealignAfterStop` | off | After a broker-side stop (BE, trail, disaster), that tier must first fall out of alignment in that direction before it can re-enter. Live re-enters on the next minute if the chain is still aligned, often near the top of the move it was just stopped out of. ExitLevel and supersede closes do not set it. |
| 6 | `InpExitMaxSpread` | 0 (off) | The kumo-touch exit waits while the spread is above this many points. A short exits on the ask, so a rollover spread spike can close it at the cloud with no real touch. The broker-side stops still run. |
| 8 | `InpDisasterBreachClose` | **on** | If no disaster SL could be attached and the price is already past where it would sit, the trade is closed at market. Live leaves it with no stop at all. |
| 9 | `InpSkipOnNoSizing` | **on** | Missing ATR or tick data skips that tier and the scan walks down. Live opens `InpFixedLots` (0.10). That is harmless on GOLDm#, where 0.10 is the minimum lot, but not on other symbols. |
| 10 | `InpMaxMinLotRiskPct` | 0 (off) | If the minimum lot would have to be rounded **up** past this % of equity, the tier is skipped and the scan walks down (the §30 honesty gate, without its veto bug). |
| 11 | `InpUseFillPrice` | **on** | BE and the trail measure from `trade.ResultPrice()`, the fill, not the requested price. |
| 12 | `InpDailyLossPct` | 0 (off) | No new entries for the rest of the server day once equity is this % below the day's start. The start equity lives in a terminal global variable (`ICHI_20260893_DAY_<day>`), so a restart keeps it. Exits and protection keep running. |
| 14 | `InpQuietRetries` | **on** | An exit that fails and retries sends one push notification, not one a minute. The journal still logs every attempt. |

Not switched:
- **#7.** Supersede closes a same-direction trade that is already protected. §55 showed keeping lower tiers alongside is worse.
- **#13.** Weekend and swap handling.
- **#15.** The live header's wording. This file's banner is correct, and the live header was left as it is.

The risk bands and the disaster stop are the live inputs. §66 and §69 cover them, and they can be changed in the properties.

The entry scan sizes inside tier selection now, so a tier that #9 or #10
refuses is skipped, not a veto on the symbol. With #9/#10 off, the sizing is
the same number live computes after the scan.

### Simulator flags

`vpssim.py` gained the switches that can be simulated on M1 bars:
- `--one-pos` (#1)
- `--cloud-size` (#2)
- `--peak-entry` (#3)
- `--arm-peak` (#4)
- `--realign` (#5)
- `--minlot-gate PCT` (#10)
- `--daily-loss PCT` (#12)
- `--fixes`, which turns on the EA's default-on set that the sim models: #1, #3 and #4

#6, #8, #9, #11 and #14 have no meaning with a constant spread and perfect
data, so they are not ported. With no flag the sim is unchanged.
This was checked on a synthetic series: the trade list and equity curve
matched the previous `vpssim.py` exactly at $100 and $10,000.
On the same series, `--one-pos` left zero overlapping positions (live: 325).
The sim also now labels a broker stop as "disaster stop" only when the stop
never moved. Before, a trail that armed before BE was mislabelled. Profit
figures are unchanged.

Suggested runs (HistData via `download.py` first):

```bash
python3 utilities/vps-sim/vpssim.py roll --start-eq 100                 # baseline
python3 utilities/vps-sim/vpssim.py roll --start-eq 100 --one-pos       # each fix alone ...
python3 utilities/vps-sim/vpssim.py roll --start-eq 100 --fixes         # the EA defaults
python3 utilities/vps-sim/vpssim.py roll --start-eq 100 --fixes --risk-scale 0.5 --disaster 2
```

### Status

**Not compiled and not backtested.** This session had no MetaEditor, and its
network could not reach HistData, so the copy was hand-checked only (the
braces, parentheses and brackets balance, and the `diff` against the live
file holds only the switches). Compile it in MetaEditor first. Then run the
simulator flags one at a time against the baseline, and in MT5 run each
default-on switch alone against the live build on GOLDm# real ticks for 2024,
2025 and 2026 (as in §50).

## 74. VPS revamp — audit, safety switches and a validated input set

**File:** `experimental-vps-revamp-ea.mq5`
**Magic number:** `20260894`
**Simulator:** `utilities/vps-sim/vpssim.py` (new switches) and `utilities/vps-sim/validate.py` (the validation below)
**Raw output:** `utilities/vps-sim/results/2026-11-10-revamp/`
**Hand-over:** `PROMOTION.md`

User request (2026-11-10): revamp the live VPS build for robustness and capital
safety, survival first. Audit it, build the revamp on the §73 fork with every
change behind a switch, validate without curve-fitting, and prepare a promotion
proposal. The live file `ichimoku-h4-m1-vps-ea.mq5` was not touched.

### Status

- **Not compiled in MetaEditor and not run in the MT5 tester.** This session
  had no MetaEditor.
- The file was parsed and type-checked with g++ against a stub of the MQL5
  API (`utilities/mq5-check/mq5check.py`). The live VPS file, the §73 fork
  and the revamp all pass. This catches typos, undeclared names, wrong
  argument counts and assignments to inputs. It is not a compile.
- Every figure below is a simulation on HistData XAUUSD M1 bars
  (2023-01-02 to 2026-11-06), constant $0.30 spread, no swaps, no slippage.
- The simulator still reproduces its MT5 calibration (§69): ruined
  2024-08-02; 2025 +$14,658 against MT5's +$14,646.

### Audit of the live build

Line numbers are those of `ichimoku-h4-m1-vps-ea.mq5` at `de8eff1`.
"Defect" means the code does not do what the header or its own comments say.
"Strategy" means a change that alters results and needs evidence.

| # | Finding | Class | Evidence | In the revamp |
|---|---|---|---|---|
| 1 | Tiers stack. The header (L74–78) says at most one position per symbol. The scan `continue`s past a running tier (L1230), so each following minute opens the next smaller tier. | Defect | 2,970 of 4,091 simulated entries opened under a running bigger tier. 2024-08-02: H4, H1, M30 and M15 longs opened at 17:04, 17:05, 17:06 and 17:07 and lost the account. | `InpOnePosition`, **on** |
| 2 | The risk % is measured against 2 × ATR (L807), but the exits are the cloud touch and the 8 × ATR stop. | Strategy (risk model) | Losing H4 trades cost a median 34% of equity and up to 63% against a nominal 20% (table below). | `InpSizeOnCloudDist` and `InpMaxOpenRiskPct`, off, **recommended** |
| 3 | The chandelier peak is the forming tier bar (L987–999), which holds prices from before the entry. The comment at L239 says "since entry". | Defect | Neutral in simulation. | `InpPeakSinceEntry`, **on** |
| 3b | The R4 restart rebuild (L421–424) asks for bars from the entry time on. By the documented `CopyRates` date-range rule that leaves out the bar the entry sits in, while the running EA counts that whole bar. The peak before and after a restart differ. | Defect | By reading; not run. §73 described this the other way round. | Fixed by #3: M1 bars from the entry minute |
| 4 | The trail arms on the bid at the minute, not on the peak. | Strategy (§73 had it as a defect, on) | Worse: ruin 12% → 34% on top of #1 from $100; no gain on the base. | `InpArmOnPeak`, **off, rejected** |
| 5 | A stopped tier re-enters on the next minute. | Strategy | Neutral in every test. | `InpRealignAfterStop`, off, rejected |
| 6 | A short exits on the ask, so a rollover spread spike can touch the cloud. | Strategy | Cannot be measured on a constant spread. A made-up spike of $1.50 around the daily break showed almost no benefit from the guard (`validate.py stress`). | `InpExitMaxSpread`, off |
| 7 | Supersede closes a trade that is already protected. | Strategy | §55: keeping the smaller tiers is worse. | Not switched |
| 8 | If the disaster stop cannot be attached and price is already past it, the trade is left with no stop (L1017–1032). | Defect | By reading. | `InpDisasterBreachClose`, **on** |
| 9 | Missing ATR or tick data opens `InpFixedLots` (L806–825). So does a risk % of 0 (L803), so a tier cannot be switched off by its risk input. | Defect | By reading. | `InpSkipOnNoSizing`, **on**; a tier with risk 0 is now skipped |
| 10 | Lots are rounded **up** to the minimum lot (L823). | Defect (risk above the stated %) | On a small account 0.1 lot at the H4 disaster stop is more than the account. One base run from $100 was ruined this way. | `InpMaxMinLotRiskPct` (off, neutral alone); the open-risk cap skips a tier whose minimum lot does not fit |
| 11 | Break-even and the trail measure from the requested price, not the fill (L899). | Defect | By reading. | `InpUseFillPrice`, **on** |
| 12 | No account-level loss limit. | Missing feature | — | Daily and weekly limits |
| 13 | Positions are held over the weekend behind only the 8 × ATR stop. | Strategy | Friday flat helped in both halves of the data at every hour tried. | `InpFriFlatHour`, off, **recommended** |
| 14 | A failing exit pushes a notification every minute (L1157; supersede L1262). | Defect | By reading. | `InpQuietRetries`, **on**, now covers supersede |
| 15 | The live header contradicts itself: "No entry stop loss" (L64) against R3; two "Magic" paragraphs; the M1-strict rule applies to no tier since M5 was dropped. | Documentation | — | Live header untouched; the revamp banner is accurate |
| 16 | **New.** A short with no stop can never get break-even or the trail: `slNew < slCur - point` (L1047, L1080) is false when `slCur` is 0. | Defect (latent) | By reading. Hidden while the disaster stop is on and attached. | `InpShortStopFix`, **on** |
| 17 | **New.** Supersede closes the smaller tier before the new order is known to work, and a failed close does not stop the new order (L1256–1277). This is review R1, declined on 2026-08-23. | Defect | By reading. | `InpSupersedeGuard`, **off** (AGENTS.md: not without being asked) |
| 18 | **New.** Crossing back under $7,000 doubles the risk % while the account is falling (L786–795). | Strategy | — | The drawdown risk cut |
| 19 | **New.** A tier can exit on a cloud touch and re-enter in the same minute. | Minor | 16 simulated trades of one bar or less, about −1% in total. | Not changed |
| 20 | **New.** The margin cap lifts to the minimum lot even when the budget is smaller (L845). The order is then refused each minute. | Minor (journal noise) | By reading. | Not changed |

Checked and found sound:
- **Restart and disconnect.** The stops are broker-side and survive. State is
  rebuilt from the positions each minute. The cloud-touch exit does not run
  while the VPS is offline, by design.
- **Rollover spread on entries.** `InpMaxSpreadPoints` already gates them
  (L763–767, L1226). A short's broker-side stop triggers on the ask; no EA
  setting can prevent that.

### The risk model, measured

Result per trade as % of equity at entry, tier-1 bands, 2023-04 to 2026-11, at
an equity where the minimum lot does not bind:

| Tier | Nominal | Live: median loss | Live: worst | Live: lost more than nominal | Recommended: median loss | Recommended: worst |
|---|---|---|---|---|---|---|
| M15 | 1% | −0.9% | −4.0% | 16% of trades | −0.3% | −3.2% |
| M30 | 5% | −5.9% | −20.0% | 16% | −2.3% | −8.0% |
| H1 | 10% | −14.0% | −40.0% | 11% | −4.6% | −10.6% |
| H4 | 20% | −34.2% | −62.6% | 11% | −6.1% | −15.7% |

- The cap on a single loss is 4 × the nominal % (8 ATR over 2 ATR): 80% on H4.
- With four tiers open together the nominal total is 36% and the cap 144%.
- Worst simulated day, live logic: −75% (2025-10-21). Recommended: −16%.
- The defect fixes alone do not fix this. With #1 and #3 on, an H4 loser still
  costs a median 30% and up to 70%.

### What the revamp is

A single `.mq5`, built on the §73 fork, in eleven sections: inputs, state,
utilities, signal, bias, sizing, account guards, orders, trade protection,
state sync, lifecycle.

- **All switches off = the live logic.** 18 functions are byte-identical to
  the live file, and the live input block is carried verbatim.
  `CheckAlign` and `DailyAlign` were two copies of one test and now share
  `AlignOn`. `OnTick` is split into `ProcessExits`, `SelectTier` and
  `ProcessEntry`.
- **Group A, defect fixes, on by default:** #1, #3, #8, #9, #11, #14, #16.
- **Group B, strategy switches, off:** #2, #4, #5, #6, #10, #17 and
  `InpRiskScale` (multiplies every band).
- **Group C, capital protection, off:**
  - `InpMaxOpenRiskPct`: lots are cut so the loss at every hard stop on the
    symbol, the new trade's 8 × ATR stop included, fits in this % of equity.
    A tier whose minimum lot does not fit is skipped and the scan walks down.
  - `InpDailyLossPct`, `InpWeeklyLossPct`: no new entries for the rest of the
    server day or week (Monday start). The start equity is kept in a terminal
    global variable, so a restart keeps it.
  - `InpDDRiskAtPct`, `InpDDRiskFactor`: risk is multiplied while equity is
    that far below its high-water mark (also a global variable;
    `InpDDResetHWM` resets it after a deposit or withdrawal).
  - `InpMaxConsecLosses`, `InpLossPauseHours`: a pause after a run of losing
    closes, rebuilt from the deal history after a restart.
  - `InpFriNoEntryHour`, `InpFriFlatHour`: the weekend guard.
  - `InpQuietFromHHMM`, `InpQuietToHHMM`: a no-entry window for the rollover.
- **Logging.** A blocked or skipped entry is written to the journal when its
  reason changes and at most once per tier bar. Only a loss limit or the
  loss-streak pause engaging sends a push, once.
- **VPS behaviour kept.** Closed M1 bars only, no `Alert()`, no new indicator
  handles. The guards read nothing while their switch is off.

One difference with every switch off: if sizing data is missing **and**
`InpFixedLots` is set to 0 or less, the live build sends a zero-lot order that
fails; the revamp skips the tier.

### Validation method

`validate.py` runs everything. No parameter was tuned on the year it is
reported for.

- **`matrix`**: the baseline, each switch alone, then the combined sets, for
  2023 (from 04-15), 2024, 2025, 2026 (to 11-06) and the whole span, from $100
  and from $10,000.
- **`roll`**: a new account every two weeks from 2023-04-15 to 2025-10-25,
  each run for 12 months: 67 accounts per plan. Single calendar years from
  $100 are decided by a handful of trades, so this is the test the
  conclusions rest on. The runs overlap and are not independent.
- **`onbase`**: at the live sizing one H4 trade can lose 80% of a small
  account, which drowns every smaller effect. So each safety switch was also
  added alone to a base of the fixes plus #2.
- **`walk`**: each tunable value chosen on one half of the data and reported
  on the other.
- **`montecarlo`**: 5,000 re-orderings of the per-trade returns, by single
  trades and by whole weeks (which keeps losses clustered).
- **No-flag check.** With no switch the new `vpssim.py` gives the same trade
  list and equity curve as the previous version on real data: every year and
  the whole span, from $100 and from $10,000.

### Results

**Per year, net $ / max drawdown / worst day** (PF and trade counts are in
`results/2026-11-10-revamp/matrix.md`):

| Run, from $100 | 2023 | 2024 | 2025 | 2026 | 2023–26 |
|---|---|---|---|---|---|
| baseline (live) | ruined | ruined | +14,658 / 96% / −48% | +355 / 97% / −53% | ruined |
| defect fixes (#1 #3) | −32 / 95% / −37% | ruined | +1,306 / 82% / −70% | +412 / 76% / −32% | ruined |
| recommended | −13 / 53% / −9% | −22 / 53% / −10% | +342 / 36% / −15% | +67 / 43% / −12% | +405 / 53% / −15% |
| recommended, bands × 0.5 | +2 / 37% / −7% | −16 / 36% / −10% | +236 / 20% / −9% | +99 / 41% / −12% | +383 / 37% / −10% |
| recommended without #1, bands × 0.5 | −14 / 67% / −10% | +33 / 39% / −11% | +695 / 29% / −14% | +243 / 43% / −10% | +1,429 / 67% / −14% |

| Run, from $10,000 | 2023 | 2024 | 2025 | 2026 | 2023–26 |
|---|---|---|---|---|---|
| baseline (live) | −9,755 / 100% / −71% | +5,198 / 81% / −33% | +20,922 / 43% / −13% | +11,705 / 38% / −11% | ruined |
| defect fixes (#1 #3) | +328 / 91% / −35% | +1,213 / 61% / −20% | +11,755 / 28% / −9% | +6,208 / 19% / −6% | +17,021 / 91% / −35% |
| recommended | −263 / 39% / −7% | −2,086 / 43% / −10% | +6,293 / 10% / −5% | +3,783 / 12% / −5% | +6,627 / 42% / −10% |
| recommended, bands × 0.5 | +318 / 22% / −4% | −351 / 25% / −5% | +4,142 / 6% / −5% | +3,144 / 6% / −3% | +4,768 / 25% / −5% |
| recommended without #1, bands × 0.5 | −1,272 / 33% / −5% | +4,144 / 19% / −7% | +6,265 / 9% / −3% | +3,640 / 11% / −3% | +7,295 / 33% / −8% |

**67 accounts, 12 months each:**

| Plan | Start | Ruined | Below start | Below half | End 10% / 50% / 90% | Median max DD | 90th pct max DD |
|---|---|---|---|---|---|---|---|
| baseline (live) | $100 | 60% | 61% | 61% | $0 / $0 / $20,747 | 100% | 100% |
| defect fixes (#1 #3) | $100 | 12% | 42% | 33% | $0 / $129 / $3,457 | 82% | 100% |
| base (fixes + #2) | $100 | 0% | 39% | 13% | $47 / $172 / $671 | 54% | 79% |
| recommended | $100 | 0% | 12% | 0% | $89 / $218 / $442 | 39% | 55% |
| **recommended, bands × 0.5** | $100 | **0%** | 12% | 0% | $98 / $156 / $340 | **28%** | **37%** |
| recommended without #1, bands × 0.5 | $100 | 0% | 3% | 0% | $131 / $296 / $791 | 37% | 41% |
| baseline (live) | $1,000 | 10% | 52% | 51% | $5 / $415 / $27,451 | 98% | 100% |
| recommended | $1,000 | 0% | 13% | 0% | $893 / $2,140 / $4,475 | 40% | 56% |
| **recommended, bands × 0.5** | $1,000 | **0%** | 16% | 0% | $886 / $1,543 / $2,941 | **28%** | **41%** |
| recommended without #1, bands × 0.5 | $1,000 | 0% | 4% | 0% | $1,149 / $2,666 / $7,681 | 37% | 46% |
| baseline (live) | $10,000 | 0% | 12% | 12% | $2,528 / $22,450 / $38,746 | 46% | 96% |
| recommended, bands × 0.5 | $10,000 | 0% | 4% | 0% | $10,275 / $13,301 / $14,156 | 13% | 25% |

**Each switch alone on the base** (rolling accounts, $100 / $1,000;
`results/2026-11-10-revamp/roll.md` has every row):

| Switch | Below start | Below half | Median max DD | Verdict |
|---|---|---|---|---|
| base (fixes + #2) | 39% / 39% | 13% / 12% | 54% / 55% | — |
| #4 arm on peak | 40% / 40% | 13% / 13% | 56% / 56% | Rejected: no gain, and worse without #2 |
| #5 re-align after stop | 40% / 40% | 13% / 13% | 54% / 55% | Rejected: no effect |
| #10 min-lot gate 5% | 37% / 39% | 12% / 12% | 54% / 55% | Off: no effect; the cap covers it |
| quiet window 23:30–01:30 | 43% / 43% | 30% / 28% | 57% / 56% | Rejected: worse |
| loss streak 3 or 4 → 24 h | 43% / 43% | 13% / 13% | 55–58% | Rejected: worse |
| Friday no entries 16:00 / 20:00 | 25–28% | 1–3% | 52% | Helps; Friday flat helps more |
| Friday flat 16:00 / 20:00 / 22:00 | 16–22% | 0% | 42–53% | **Kept**: every hour helps |
| max open risk 20 / 30 / 40% | 39–43% | 7–9% | 42–51% | **Kept** at 30: a risk dial |
| drawdown 15 / 25 / 35% → × 0.5 | 30–40% | 0–4% | 40–49% | **Kept** at 25: a risk dial |
| daily loss 5% | 31% / 31% | 6% / 4% | 53–54% | **Kept** at 5 |
| daily loss 10%, weekly loss 20% | 37–39% | 12–13% | 54–55% | No effect at these values |
| weekly loss 10% | 31% / 31% | 10% / 10% | 50–51% | **Kept** at 10 |

**Walk-forward** (on the base; score = the worse of end/start from $100 and
$1,000):

| Parameter | Tuned on | Best | In sample: off → best | Out of sample: off → best |
|---|---|---|---|---|
| Friday flat hour | 2023–24 | 16 | 0.32× → 0.64× | 10.99× → 13.29× |
| Friday flat hour | 2025–26 | 23 | 10.99× → 14.98× | 0.32× → 0.55× |
| daily loss % | 2023–24 | 5 | 0.32× → 0.42× | 10.99× → 14.07× |
| daily loss % | 2025–26 | 5 | 10.99× → 14.07× | 0.32× → 0.42× |
| weekly loss % | 2023–24 | 10 | 0.32× → 0.38× | 10.99× → 12.24× |
| weekly loss % | 2025–26 | 20 | 10.99× → 13.38× | 0.32× → 0.32× |
| max open risk % | 2023–24 | 15 | 0.32× → 0.38× | 10.99× → 3.67× |
| max open risk % | 2025–26 | 60 | 10.99× → 10.21× | 0.32× → 0.31× |
| drawdown cut at % | 2023–24 | 15 | 0.32× → 0.59× | 10.99× → 5.37× |
| drawdown cut at % | 2025–26 | 50 | 10.99× → 10.99× | 0.32× → 0.33× |

- Friday flat and the daily limit help on the half they were not chosen on.
- The open-risk cap and the drawdown cut do **not** have a best value. The
  losing half wants them tight and the winning half wants them loose. They are
  risk dials, not edge. Their values (30% and 25%) were set beforehand as
  middle values, not fitted, and the neighbours (20/40 and 15/35) give the
  same picture.

**Monte Carlo** (tier-1 bands, 5,000 orders each):

| Plan | Method | Median max DD | 95th pct | P(DD ≥ 50%) | P(DD ≥ 90%) |
|---|---|---|---|---|---|
| live | weekly blocks | 99% | 100% | 100% | 99% |
| live, bands × 0.5 | weekly blocks | 87% | 98% | 100% | 37% |
| defect fixes (#1 #3) | weekly blocks | 98% | 100% | 100% | 91% |
| recommended | trade shuffle / weekly blocks | 52% / 53% | 70% / 76% | 61% / 58% | 0% / 0% |
| **recommended, bands × 0.5** | trade shuffle / weekly blocks | 36% / 36% | 50% / 54% | 5% / 10% | 0% / 0% |
| recommended without #1, bands × 0.5 | trade shuffle / weekly blocks | 31% / 45% | 45% / 65% | 1% / 33% | 0% / 0% |

### Reading

- **The sizing ruined the accounts, not the entries.** One H4 loser costs a
  median third of the account, and four tiers open inside four minutes.
- **The defect fixes alone are not enough.** #1 cuts ruin from 60% to 12% of
  $100 starts, but 2024 from $100 is still ruined and the Monte Carlo
  drawdown is unchanged.
- **Sizing on the real exit removes ruin.** #2 with the open-risk cap brings
  the worst H4 loss from 63% to 16% of equity. No recommended run was ruined
  or ended below half its start, in any year or any of the 67 accounts.
- **No switch adds an edge.** 2023 and 2024 still lose with the recommended
  set at full bands (−13% and −22% from $100). §69 already found the entries
  had no edge in 2023. The revamp makes those years survivable, not
  profitable.
- **It costs upside.** The live build's best outcomes ($20k from $100) are
  gone. That is the trade the request asked for.
- **#1 is a real choice.** Stacked tiers earn more under the cap (median
  $296 against $156 from $100 at × 0.5), with deeper drawdowns (37% against
  28%) and more clustered losses (weekly-block P(DD ≥ 50%) 33% against 10%).
  The recommendation keeps #1 on: it is the documented design and the lower
  drawdown. The user decides at promotion.

### Recommended inputs

Group A as shipped (all on), plus:

| Input | Value |
|---|---|
| `InpSizeOnCloudDist` | `true` |
| `InpRiskScale` | `0.5` on a small live account (`1.0` keeps the live bands) |
| `InpMaxOpenRiskPct` | `30` |
| `InpDDRiskAtPct` / `InpDDRiskFactor` | `25` / `0.5` |
| `InpFriFlatHour` | `22` |
| `InpDailyLossPct` / `InpWeeklyLossPct` | `5` / `10` |

Everything else stays off.

### Not verified

- **MetaEditor compile and every MT5 tester run.** `PROMOTION.md` has the
  checklist.
- **Switches the simulator cannot see:** #6, #8, #9, #11, #14, #16, #17, the
  journal de-duplication, the push on a guard, the global-variable
  persistence and the deal-history loss streak. They were read, not run.
- **XM's own data.** One feed (HistData), a constant spread, no swaps, no
  slippage. Swaps would cost the multi-day H1/H4 trades.
- **Finding 3b** rests on the documented `CopyRates` behaviour.
- **2026 as a compounded account.** The simulator does not reproduce MT5's
  2026 figure at the live bands (§69), so the 2026 columns are the weakest.

## 75. HTF key-level TP — take profit on a higher timeframe's lines, then wait for a close beyond

**File:** `experimental-htf-keylevel-tp-vps-ea.mq5`
**Magic number:** `20260895`
**Simulator:** `utilities/vps-sim/vpssim.py` (new `kl`/`rev` switches) and `utilities/vps-sim/keylevel_study.py`
**Raw output:** `utilities/vps-sim/results/2026-11-27-keylevels/`

User request (2026-11-27), built on the live VPS EA only. A trend trade runs
toward a line of a higher timeframe — a tenkan, kijun, Span A or Span B of M30,
H1, H4, D1, W1 or MN1 — and should take profit there, since a retrace is
expected after the touch. Analyse it, and work out how re-entries should be
handled: after a breach and continuation, or by waiting for alignment again.
Added in the same request:
- If the touched level is both an H4 and a D1 line, wait at least for the next
  H4 bar before any new trade, even with M1, M5 and M15 aligned.
- Fade the alignment at the level: a buy signal there opens a sell, with TP at
  the tier's kijun.
- If several tiers fade together (M15, M30, H1), every reversal takes profit
  at the lowest tier's kijun.
- Reversal lots follow the same risk rule as the trend trade.
- A touch in the last 10 minutes of the line's own candle is held, and the
  trade closes at that candle's close.

The live file `ichimoku-h4-m1-vps-ea.mq5` was not touched.

### Status

- **Not compiled in MetaEditor and not run in the MT5 tester.** Parsed and
  type-checked with `utilities/mq5-check/mq5check.py` (the stub gained W1, MN1,
  `iBarShift`, `iClose`, `PeriodSeconds`, `StructToTime`, `POSITION_TP`,
  `POSITION_IDENTIFIER`, `HistorySelectByPosition` and the deal reason/price).
- Every figure below is a simulation on HistData XAUUSD M1 bid bars,
  2023-04-15 to 2026-11-13, constant $0.30 spread, no swaps, no slippage. The
  key lines are computed on a second file from 2015 (`download.py --from-year
  2015 --out XAUUSD-long`): the MN1 cloud needs 78 months of history.
- With every new switch off, `vpssim.py` gives the same trade list and equity
  curve as before (checked from $100 and $10,000 and on a §74 switch set). It
  still reproduces its MT5 calibration.

### What the EA does

All of it sits behind inputs; with `InpKLTP = false` and `InpRevEnabled = false`
the trading logic is the live build's.

1. **Key-level TP** (`InpKLTP`, on). A tier targets only the lines of TFs
   above its own, and by default only those of H4, D1, W1 and MN1
   (`InpKLMinTF = KLTF_H4`, user, after the first results): M15, M30 and H1
   target H4..MN1, and H4 targets D1, W1 and MN1. The
   target is the nearest line at least `InpKLFloorATR` (1.0) × ATR(tier)
   beyond the entry. It is sent as a broker TP and refreshed every closed M1
   bar. A line that moves onto the price closes the trade at market. Lines
   are read on each TF's last closed bar (shift 1), so they do not move
   inside a bar; the spans are the cloud drawn under that bar. The kumo-touch
   exit, break-even, the chandelier and the disaster stop are unchanged, and
   every stop modify now keeps the TP.
2. **Late-candle hold** (`InpKLLateMin`, 10). A touch inside the last 10
   minutes of the line's own candle does not take profit. The TP is removed
   and the trade is closed at market when that candle closes.
3. **H4+D1 hold** (`InpKLConfHold`, on, `InpKLConfTolATR` 0.25). This applies
   when a key-level exit has an H4 line and a D1, W1 or MN1 line within
   0.25 × ATR(H4) of the exit price. Every new trend entry, on every tier and
   in both directions, is then blocked until the next H4 bar opens.
4. **Re-entry lock** (`InpKLReentry`, default 2 = close beyond). After a
   key-level exit, no tier re-enters the same direction until a bar of the
   line's own TF (`InpKLBreachLevelTF`) closes beyond the line. The bar holding
   the exit must have closed. Mode 1 waits instead for the TP tier's chain to
   break and re-form; mode 3 takes whichever comes first.
   `InpKLLockAllTiers` (on) applies the lock to every tier.
5. **Reversal** (`InpRevEnabled`, **on** since the second revision below). A
   tier whose every entry gate passes, on a closed M1 bar whose range touched
   a line above the tier (first version: price within 0.25 × ATR(tier) of
   it), opens the opposite trade instead:
   - The stop is 1 × ATR(tier) beyond the line.
   - The lots are the trend trade's (`RiskLots`, the tier's % against
     2 × ATR).
   - Every smaller tier that signals in the same minute fades too, and no
     trend trade opens that minute.
   - All open reversals take profit at the kijun of the lowest tier with
     one open; that kijun reaching the price closes them.
   - Reversals carry their own comment (`Exp RevSell M15`), so the sync and
     the R2 unknown-position guard know them.
   - **First touch only** (`InpRevFirstTouch`, on). A touch is a closed M1
     bar whose range reaches the line (first revision: within 0.1 × ATR(H4)). It ends once price is
     0.5 × ATR(H4) away, and the next touch of that line is a second touch,
     which is disregarded. A line whose value moves 0.5 × ATR(H4) from its
     first-touch value counts as a new line. The count is kept in memory.

A key-level TP that the broker fills is read back from the deal history
(`DEAL_REASON_TP`), so the hold and the lock apply to it as well. **The hold and
the lock are kept in memory only: a restart clears them.**

### What price does after a touch

The 410 key-level TPs of the plain TP run, by the TF of the line touched. The
move is in ATR(tier) from the line; "run" is further in the trade's direction,
"retrace" is back against it (`events.md`):

| Line TF | Touches | Median run, 4 bars | Median retrace, 4 bars | Retrace > run | Median net after 16 bars | Line-TF bar closed beyond |
|---|---|---|---|---|---|---|
| M30 | 25 | 4.24 | −1.44 | 8% | +3.07 | 92% |
| H1 | 26 | 3.32 | −1.26 | 19% | +1.59 | 85% |
| H4 | 99 | 1.06 | 1.28 | 58% | −0.48 | 40% |
| D1 | 153 | 0.97 | 1.18 | 54% | +0.30 | 49% |
| W1 | 88 | 0.65 | 1.38 | 64% | −0.91 | 40% |
| MN1 | 19 | 1.48 | 0.97 | 47% | +0.63 | 32% |

- **M30 and H1 lines do not stop the move.** Price closed beyond them 85–92%
  of the time and kept going. Taking profit there gives the trend away.
- **H4, D1 and W1 lines do.** Retrace beat continuation 54–64% of the time,
  and after 16 tier bars the price was back behind an H4 or W1 line more
  often than not. These are the levels the idea is about.
- About half of all touches end with the line-TF bar closing beyond the line.
  So whether the level holds is decided at that close, which is what the
  re-entry lock waits for.

### Results

**Edge at a fixed 0.1 lot**, PF per oz (`edge.md` has every row and tier):

| Config | 2023 | 2024 | 2025 | 2026 | 2023–26 | $/oz | Trades |
|---|---|---|---|---|---|---|---|
| live | 0.95 | 1.05 | 1.41 | 1.35 | 1.28 | +6,917 | 5,701 |
| TP only, floor 1 ATR | 0.96 | 1.06 | 1.43 | 1.34 | 1.28 | +7,240 | 5,845 |
| TP only, D1+ lines | 0.96 | 1.06 | 1.43 | 1.39 | 1.30 | +7,625 | 5,788 |
| TP + late hold 10 min | 0.96 | 1.06 | 1.43 | 1.33 | 1.28 | +7,166 | 5,845 |
| TP + H4+D1 hold | 0.96 | 1.06 | 1.42 | 1.32 | 1.27 | +6,855 | 5,812 |
| TP + lock: realign | 0.97 | 1.09 | 1.40 | 1.38 | 1.30 | +7,578 | 5,791 |
| TP + lock: tier-TF close beyond | 0.95 | 1.10 | 1.40 | 1.40 | 1.31 | +7,228 | 5,432 |
| **TP + lock: line-TF close beyond** | 0.99 | 1.09 | 1.48 | 1.83 | **1.48** | +8,338 | 4,555 |
| TP + lock: line-TF close or realign | 0.97 | 1.09 | 1.40 | 1.38 | 1.30 | +7,573 | 5,790 |
| D1+ lines + line-TF lock | 0.97 | 1.14 | 1.67 | 1.95 | 1.56 | +8,757 | 4,395 |
| **EA default** (TP + late 10 + H4+D1 hold + line-TF lock) | 0.99 | 1.09 | 1.48 | 1.83 | 1.48 | +8,336 | 4,554 |
| reversal only (no TP) | 0.95 | 1.06 | 1.36 | 1.28 | 1.24 | +6,299 | 6,045 |
| EA default + reversal | 0.98 | 1.11 | 1.39 | 1.55 | 1.37 | +7,868 | 5,276 |

The reversal trades themselves, EA default + reversal: rM15 PF 0.89 (369
trades), rM30 0.77 (282), rH1 1.06 (82). Stop distance 2 ATR, an R:R ≥ 1 gate
and M15-only fades did not change the picture. With D1+ lines only, rH1 made
PF 1.42 on 84 trades, too few to trust.

**67 accounts, 12 months each, every two weeks** (`roll.md`):

| Config | Live bands $100: ruined / below start / median end | Live bands $1,000 | §74 recommended × 0.5, $100 | §74 recommended × 0.5, $1,000 |
|---|---|---|---|---|
| live | 59% / 60% / $0 | 10% / 51% / $469 | 0% / 12% / $176 | 0% / 16% / $1,719 |
| TP only | 59% / 59% / $0 | 13% / 51% / $466 | 0% / 13% / $193 | 0% / 16% / $1,770 |
| TP + lock: realign | 56% / 59% / $0 | 9% / 51% / $742 | 0% / 10% / $199 | 0% / 16% / $1,858 |
| **EA default** | **26%** / 53% / $84 | **1%** / 40% / $7,916 | 0% / **0%** / $202 | 0% / **0%** / $1,926 |
| EA default + reversal | 21% / 44% / $197 | 1% / 32% / $11,258 | 0% / 0% / $206 | 0% / 0% / $1,962 |
| D1+ lines + line-TF lock | 13% / 37% / $625 | 1% / 31% / $15,264 | 0% / 0% / $226 | 0% / 0% / $2,278 |

**Placebo** (`placebo.md`): every key line moved 1% away (about one to two
H4 ATRs), so the "levels" no longer mean anything:

| Config | Real lines | Lines × 1.01 | Lines × 0.99 |
|---|---|---|---|
| TP + line-TF lock: PF / $/oz | 1.48 / +8,338 | 1.36 / +6,050 | 1.42 / +6,924 |
| D1+ lines + line-TF lock | 1.56 / +8,757 | 1.42 / +6,844 | 1.47 / +8,136 |
| EA default | 1.48 / +8,336 | 1.38 / +6,263 | 1.41 / +6,822 |

### Reading

- **Taking profit at the line alone changes almost nothing.** PF 1.28 →
  1.28, ruin unchanged. Price either retraces from the line (H4/D1/W1) or
  runs through it (M30/H1). A trade that would have ridden through loses
  about what a retraced one saves.
- **The gain is in the re-entry rule.** Without a lock, the same tier
  re-opens the next minute at the line, which buys the touch. A lock that
  waits for **a close of the line's own TF beyond the line** lifts PF from
  1.28 to 1.48 in every year, cuts live-band ruin from $100 from 59% to 26%
  and from $1,000 from 10% to 1%, and removes every below-start account on
  the §74 base.
- **Waiting for alignment again is not enough.** The realign lock (1.30) and
  "close or realign" (1.30) release in minutes: the M1–M15 chain flickers.
  A close on the tier's TF (1.31) is also too quick. The close has to be on
  the line's own TF: an H4 close beyond an H4 kijun, a D1 close beyond a D1
  kijun.
- **The placebo shows that most of the gain is the waiting, not the line.**
  Lines moved 1% away still lift PF to 1.36–1.47. The real lines add about
  +0.06 to +0.12 PF and $1,400–2,300 per oz on top, in every comparison.
  Treat the lock as a pause-after-a-run rule that real levels make better, not
  as proof that these levels hold.
- **The H4+D1 hold and the late-candle hold are neutral.** The lock already
  blocks the trend direction, and the hold only adds a short block on the
  other side. Both are kept on because they were asked for and cost nothing.
- **The reversal does not work as a fade at these settings.** The M15 and
  M30 fades lose at a fixed lot, and the stop is hit about twice as often as
  the kijun TP. At the live bands it improved the rolling-account figures,
  but the fixed-lot edge says that is path luck, not edge. Off by default.
- **D1+ lines only is the strongest variant** (PF 1.56, live-band ruin 13%).
  It is a tuned choice, chosen after seeing the table. `InpKLMinTF = KLTF_D1`
  is the switch to try in the tester.

### Answers to the re-entry questions

- **After a key-level TP, when to re-enter the same way?** When a bar of the
  touched line's own TF closes beyond it. A tier-TF close, or the chain
  re-aligning, comes too early and gives back most of the gain.
- **On a breach with continuation, how to re-enter properly?** The release
  is that close beyond the line. The next aligned tier then enters through
  the normal gates, and its TP becomes the next line beyond. The breached line
  is now behind the price, so it is no longer a target. A buffer of
  0.25 × ATR on the close (`InpKLBreachBufATR`) did a little better (PF 1.53)
  but is a tuned value. It is left at 0.
- **Is it better to wait until alignment happens again?** Alignment alone is
  not a strong enough condition after a key-level touch (realign lock PF 1.30
  against 1.48). Alignment is still required for the re-entry; it is just not
  what releases the lock.

### Not verified

- **MetaEditor compile and every MT5 tester run.** The broker TP, the
  deal-history read of a TP fill, the late-candle hold and the reversal
  comments were read, not run.
- **Hold and lock across a restart.** They are not persisted.
- **XM's MN1/W1 history depth.** A line that cannot be computed is skipped.
- **The simulator's intrabar order.** When a stop and a TP sit inside one M1
  bar, the stop is taken first.
- **One feed, constant spread, no swaps.** As in §69 and §74.

### Revision: H4+ lines and first-touch reversals (same day)

After reading the results, the user asked for two changes. TPs now go only on
H4, D1, W1 and MN1 lines, since M30 and H1 lines do not stop the move. A
reversal now opens only on a line's first touch; a second touch is
disregarded. Both are now EA defaults (the reversal itself stays off). The
tables above keep the M30+ figures for comparison; the files in
`results/2026-11-27-keylevels/` are the re-run with these defaults.

| Config, fixed 0.1 lot | 2023 | 2024 | 2025 | 2026 | 2023–26 PF | $/oz | Trades |
|---|---|---|---|---|---|---|---|
| live | 0.95 | 1.05 | 1.41 | 1.35 | 1.28 | +6,917 | 5,701 |
| EA default, M30+ lines (first version) | 0.99 | 1.09 | 1.48 | 1.83 | 1.48 | +8,336 | 4,554 |
| **EA default, H4+ lines** | 0.99 | 1.09 | 1.49 | 1.81 | **1.45** | +7,673 | 4,531 |
| + reversal, any touch | 0.98 | 1.12 | 1.41 | 1.54 | 1.35 | +7,420 | 5,199 |
| + reversal, first touch only | 0.99 | 1.10 | 1.42 | 1.59 | 1.37 | +7,321 | 4,911 |
| + reversal, first touch, D1+ lines | 0.96 | 1.14 | 1.62 | 1.79 | 1.51 | +8,814 | 4,657 |

The first-touch reversal trades themselves: rM15 PF 0.83 (181 trades), rM30
0.88 (158) and rH1 0.89 (43). With D1+ lines: rM15 1.13 (117), rM30 1.03
(104) and rH1 0.89 (42).

| Rolling accounts | Live bands $100: ruined / below start | Live bands $1,000 | §74 × 0.5, $100 | §74 × 0.5, $1,000 |
|---|---|---|---|---|
| live | 59% / 60% | 10% / 51% | 0% / 12% | 0% / 16% |
| EA default, M30+ lines | 26% / 53% | 1% / 40% | 0% / 0% | 0% / 0% |
| **EA default, H4+ lines** | **24%** / 51% | **1%** / 40% | 0% / **0%** | 0% / **0%** |
| + reversal, first touch only | 24% / 49% | 1% / 35% | 0% / 0% | 0% / 0% |

Placebo for the new default (lines moved 1%): PF 1.42 against 1.45 for the
real lines.

- **H4+ lines cost almost nothing against M30+.** PF 1.45 against 1.48, and
  ruin from $100 is 24% against 26%. Taking profit at an M30 or H1 line gave
  up the M15 tier's continuation (M15 PF 1.29 → 1.24).
- **The re-entry lock still carries the result.** With H4+ lines, lines
  moved 1% away do almost as well as the real ones (1.42 against 1.45). The
  edge is the pause until a close confirms the breakout, not the exact line.
- **First touch is the right filter for a fade, but not enough.** It cut the
  reversal count by 44% and their total loss by about a third. They still lose
  on every tier. On D1+ lines the first-touch reversals are about break-even
  (rM15 1.13, rM30 1.03), too few trades to separate from luck. The
  reversal stays off.

### Second revision: the reversal on a real M1 touch (same day)

The user asked for the reversal to need a real touch. The last closed M1
bar's range must reach the H4, D1, W1 or MN1 tenkan, kijun, Span A or Span
B, instead of price coming within 0.25 × ATR(tier) of it. The first-touch
count uses the same bare range. `InpRevTolATR` is now 0 (it widens the range)
and the reversal is **on** by default.

| Config, fixed 0.1 lot | 2023 | 2024 | 2025 | 2026 | 2023–26 PF | $/oz | Trades |
|---|---|---|---|---|---|---|---|
| live | 0.95 | 1.05 | 1.41 | 1.35 | 1.28 | +6,917 | 5,701 |
| trend part only (H4+ lines, TP, holds, lock) | 0.99 | 1.09 | 1.49 | 1.81 | 1.45 | +7,673 | 4,531 |
| + reversal within 0.25 ATR, first touch (previous) | 0.99 | 1.10 | 1.42 | 1.59 | 1.37 | +7,321 | 4,911 |
| + reversal on a real touch, any touch | 1.03 | 1.10 | 1.41 | 1.61 | 1.38 | +7,801 | 5,134 |
| **+ reversal on a real touch, first touch (EA default)** | 1.02 | 1.10 | 1.44 | 1.67 | 1.41 | **+8,023** | 4,919 |
| same, D1+ lines | 0.99 | 1.14 | 1.63 | 1.82 | 1.53 | +9,112 | 4,664 |

| Reversal trades, EA default | rM15 | rM30 | rH1 |
|---|---|---|---|
| PF (trades) | 1.12 (184) | 1.13 (161) | 1.38 (40) |
| TP / kijun cross / stop | 58 / 10 / 116 | 56 / 11 / 94 | 18 / 3 / 19 |

All reversals together by year: 2023 PF 1.56 (62 trades), 2024 1.15 (105),
2025 0.96 (105), 2026 1.22 (113).

| Rolling accounts | Live bands $100: ruined / below start / median | Live bands $1,000 | §74 × 0.5, $1,000 |
|---|---|---|---|
| live | 59% / 60% / $0 | 10% / 51% / $469 | 0% / 16% / $1,719 |
| trend part only | 24% / 51% / $96 | 1% / 40% / $7,981 | 0% / 0% / $1,918 |
| **EA default (+ real-touch reversal)** | **18%** / 46% / $162 | 1% / 38% / $8,262 | 0% / 0% / $2,005 |
| EA default, D1+ lines | 16% / 38% / $386 | 1% / 29% / $14,646 | 0% / 0% / $2,285 |

- **The touch is what makes the fade work.** The same reversal, the same
  stop and the same kijun TP turn from losing (rM15 0.83, rM30 0.88) to
  winning (1.12, 1.13) when price must actually reach the line. The likely
  reason, not measured separately: within 0.25 ATR, many fades opened before
  the line had been tested, and price then ran on to the line and through
  the stop.
- **First touch still matters.** On a real touch, fading every touch gives
  rM15 1.01 and rM30 0.97; the first touch only gives 1.12 and 1.13.
- **The edge is thin.** PF 1.1–1.4 on 385 trades, with 2025 below 1. The
  stop is still hit about twice as often as the TP. The money comes from
  the TP being further away (the kijun) than the stop (1 ATR beyond the
  line). A 2 ATR stop was worse (rM15 0.88). An R:R ≥ 1 gate changed
  nothing, because nearly every fade already has it.
- **The account figures improve.** Ruin from $100 falls 24% → 18%, the
  median end rises, and $/oz rises. The account PF dips (1.45 → 1.41)
  because the reversals' edge is thinner than the trend trades'. Run it in
  the tester with the reversal on and off (`InpRevEnabled`) before trusting
  either.

### Third revision: whose price touches the line (same day)

The user clarified that the touch is the price of the line's own timeframe:
H4 price touching the H4 kijun, D1 price touching the D1 tenkan. That can
be read two ways, and both are in the EA (`InpRevTouchMode`):

1. **`REVT_PRICE` (default).** Price reaches the H4, D1, W1 or MN1 line now:
   the last closed M1 bar's range reaches it. That is the moment the H4
   candle touches the H4 line. This is the second revision above, unchanged.
   M1 Ichimoku lines are never used.
2. **`REVT_TF_BAR`.** The line's own candle has reached the line at any time
   since it opened: the H4 candle's range for an H4 line, the D1 candle's
   for a D1 line. A first touch is then the first candle of that TF to touch
   the line. It ends once a whole candle closes without touching, and a line
   that moves 0.5 × ATR(its TF) from its first-touch value is a new line.

| Config, fixed 0.1 lot | 2023 | 2024 | 2025 | 2026 | 2023–26 PF | $/oz | Trades |
|---|---|---|---|---|---|---|---|
| trend part only | 0.99 | 1.09 | 1.49 | 1.81 | 1.45 | +7,673 | 4,531 |
| + reversal, price touch (mode 1, default) | 1.02 | 1.10 | 1.44 | 1.67 | 1.41 | +8,023 | 4,919 |
| + reversal, own candle touch (mode 2) | 0.93 | 1.04 | 1.35 | 1.33 | 1.25 | +7,568 | 7,326 |
| + reversal, mode 2, any touch | 0.91 | 1.05 | 1.30 | 1.22 | 1.19 | +6,524 | 8,087 |
| + reversal, mode 2, D1+ lines | 0.92 | 1.04 | 1.56 | 1.42 | 1.32 | +8,773 | 6,796 |

| Reversal trades | rM15 | rM30 | rH1 | Ruined from $100 (live bands) |
|---|---|---|---|---|
| mode 1, price touch | 1.12 (184) | 1.13 (161) | 1.38 (40) | 18% |
| mode 2, own candle touch | 0.98 (1,460) | 0.90 (1,037) | 0.91 (361) | 37% |

By year, the mode 2 reversals scored 0.86, 0.95, 1.02 and 0.92. On the §74
base from $1,000, 26% of accounts ended below their start, against 0% in
mode 1.

- **Mode 2 fades breakouts.** Once the H4 candle has touched the H4 kijun,
  the line stays "touched" for the rest of those four hours. A buy signal
  later in that candle, with price already well past the line, still opens
  a sell. The reversal count rises from 385 to 2,858, and they lose on
  every tier.
- **Mode 1 is the touch that works**: the fade opens while price is at the
  line. It stays the default. Mode 2 is there to compare in the MT5 tester.

### Fourth revision: one reversal per line (same day)

The user's rule: deal only with the first touch. Once a line has been faded
(say the H4 kijun), it is never faded again, whether the next touch comes in
the same H4 candle, the next one or later. The next reversal has to come
from a different line on its own first touch (say the SSB), and then that
line is used up too.

What changed (`InpRevOncePerLine`, on):
- **Used up.** The first-touch rule alone still allowed several reversals
  during that first touch: a second tier a few minutes later, or a new
  reversal after the first one closed. Now a line that has been faded is
  never faded again. Every tier that fades in the same minute still opens,
  as in the multi-tier rule.
- **New line.** A line is new again only once its value has moved
  `InpRevNewLineATR` (1.0) × ATR(its own TF) from the faded value, as when
  the H4 kijun steps to a new level. The same distance resets the
  first-touch count of a line touched without a trade.
- **Saved across restarts.** The touch counts and the faded lines are kept
  in terminal global variables (`KL20260895_<symbol>_<TF>_<line>_N/V/U/UV`),
  so a restart does not forget them.

| Config, fixed 0.1 lot | 2023 | 2024 | 2025 | 2026 | 2023–26 PF | $/oz | Trades |
|---|---|---|---|---|---|---|---|
| trend part only | 0.99 | 1.09 | 1.49 | 1.81 | 1.45 | +7,673 | 4,531 |
| + reversal, first touch, repeats allowed (third revision) | 1.02 | 1.10 | 1.44 | 1.67 | 1.41 | +8,023 | 4,919 |
| **+ reversal, once per line (EA default)** | 1.01 | 1.10 | 1.44 | 1.73 | **1.43** | +7,986 | 4,784 |
| same, new line at 0.5 ATR | 1.04 | 1.10 | 1.43 | 1.72 | 1.43 | +8,065 | 4,837 |
| same, new line at 2.0 ATR | 1.02 | 1.09 | 1.46 | 1.71 | 1.43 | +7,906 | 4,720 |
| same, D1+ lines | 0.99 | 1.16 | 1.65 | 1.90 | 1.57 | +9,257 | 4,535 |

| Reversal trades | rM15 | rM30 | rH1 | All, by year |
|---|---|---|---|---|
| repeats allowed | 1.12 (184) | 1.13 (161) | 1.38 (40) | 1.56 / 1.15 / 0.96 / 1.22 |
| **once per line** | **1.20 (120)** | **1.15 (109)** | **1.54 (22)** | 1.45 / 1.20 / 0.86 / 1.41 |
| once per line, D1+ lines | 1.81 (59) | 1.52 (58) | 1.65 (23) | — |

Once per line, the 251 reversals came from 132 separate events. With
repeats allowed there were 385.

| Rolling accounts | Live bands $100: ruined / below start / median | Live bands $1,000 | §74 × 0.5, $1,000 |
|---|---|---|---|
| trend part only | 24% / 51% / $96 | 1% / 40% / $7,981 | 0% / 0% / $1,918 |
| repeats allowed | 18% / 46% / $162 | 1% / 38% / $8,262 | 0% / 0% / $2,005 |
| **once per line** | 21% / 49% / $124 | 1% / 37% / $11,269 | 0% / 1% / $2,104 |

- **Each fade is better, and there are a third fewer.** The repeat fades
  were the weaker ones: the profit factor of the reversals rose on every
  tier.
- **The new-line distance does not matter much.** Moving it from 0.5 to
  2.0 ATR changes the account PF by nothing (1.43 throughout). The rule
  is not tuned on it.
- **The account totals hardly move.** $/oz is about the same as with
  repeats allowed. Ruin from $100 is 21% against 18%, with three accounts
  in 68 deciding the difference. The case for the rule is the per-trade
  quality, not the total.
- **2025 is still the weak year** for the fades (PF 0.86).
- **D1+ lines are again the strongest**, with reversal PFs of 1.5–1.8, on
  under 60 trades per tier.

### Fifth revision: reversals at a quarter of the trend risk (same day)

User instruction: a reversal risks a quarter of what the trend trade on that
tier would. `InpRevLotMult` is now 0.25. The lot is the trend trade's
`RiskLots` × 0.25, floored to the lot step and lifted to the broker minimum.
The fixed-lot tables above do not change: every trade there is at 0.1 lot.

| Rolling accounts | Live bands $100: ruined / below start / median | Live bands $1,000 | Live bands $10,000: below start / median / median DD | §74 × 0.5, $100 | §74 × 0.5, $1,000 |
|---|---|---|---|---|---|
| trend part only | 24% / 51% / $96 | 1% / 40% / $7,981 | 6% / $23,845 / 41% | 0% / 0% / $191 | 0% / 0% / $1,918 |
| reversal at full trend lots | 21% / 49% / $124 | 1% / 37% / $11,269 | 4% / $24,129 / 41% | 0% / 1% / $210 | 0% / 1% / $2,104 |
| **reversal at 1/4 lots (EA default)** | 24% / 49% / $103 | 1% / 40% / $8,001 | 4% / $24,548 / 39% | 0% / 0% / $203 | 0% / 0% / $2,010 |

- **As expected, it sits between no reversal and full-size reversals.** It
  keeps a little of their gain, with a slightly lower drawdown. On the §74
  base, no account ends below its start.
- **On a small account the minimum lot overrides it.** 94% of the reversals
  from $100 and 65% from $1,000 are lifted to the 0.1-lot minimum, so there
  they are not a quarter of anything. From $10,000, 8% are lifted. The
  quarter is real only once the trend lots are well above 0.4 lot.

### Sixth revision: reversals at half the trend risk (same day)

After comparing sizes, the user chose half: `InpRevLotMult` is now 0.5.

| Rolling accounts | Live bands $100: ruined / below start / median | Live bands $10,000: median / median DD | §74 × 0.5, $100: below start / median | §74 × 0.5, $1,000: below start / median / median DD |
|---|---|---|---|---|
| trend part only | 24% / 51% / $96 | $23,845 / 41% | 0% / $191 | 0% / $1,918 / 23% |
| reversal at 1/4 lots | 24% / 49% / $103 | $24,548 / 39% | 0% / $203 | 0% / $2,010 / 23% |
| **reversal at 1/2 lots (EA default)** | 22% / 47% / $142 | $24,278 / 40% | 0% / $203 | 0% / $2,064 / 24% |
| reversal at full lots | 21% / 49% / $124 | $24,129 / 41% | 1% / $210 | 1% / $2,104 / 25% |

- **Half keeps more of the reversals' profit than a quarter**, for one point
  more median drawdown. On the §74 base, no account is ruined or ends below
  its start.
- **The gaps between 1/4, 1/2 and full are one or two accounts in 68.**
  That is within the noise; the size of a thin edge changes little.
- **The minimum lot still lifts most of them on a small account.** At half,
  75% of the reversals from $100 and 42% from $1,000 trade 0.1 lot.


## 76. §75 merged into the live VPS and desktop builds

**Files:** `ichimoku-h4-m1-vps-ea.mq5` (magic `20260858`), `ichimoku-h4-m1-mt5pc-ea.mq5` (magic `20260860`)
**Archived:** `archives/*-archived20261201.mq5`

User instruction (2026-12-01): merge the §75 experiment into the live VPS and
desktop EAs. The experiment was a copy of the VPS build plus additions, so the
VPS file is the experiment with the live magic restored; the desktop file is
the same diff patched onto the desktop build, with `Alert()` added on the new
key-level exits, reversal entries and failed reversal orders.

- All §75 defaults carry over: `InpKLTP` on, H4+ lines, reversal on at 0.5 lots.
  Switch both off for the previous logic.
- Only the intended differences remain between the two builds (magic, Alert
  calls, equity reminder).
- Both files pass `mq5check.py`; the desktop file's remaining errors are the
  stub's missing desktop-only APIs, as before. **Not compiled in MetaEditor,
  not run in the MT5 tester.** No new backtest was run: the 2026 re-test was
  blocked because the sandbox could not download HistData.

## 77. Telegram copy of every alert — VPS build only

**File:** `ichimoku-h4-m1-vps-ea.mq5` (magic `20260858`)
**Archived:** `archives/ichimoku-h4-m1-vps-ea-archived20261202.mq5`

User instruction (2026-12-02): send the alerts to a Telegram bot, on the VPS
build only (the desktop build keeps its `Alert()` popups and gets no
Telegram). Not an experiment — no trading logic changed.

- **What is sent:** every message the desktop build pops as an `Alert()`:
  trend and reversal entries, exits, supersede-closes, key-level TP closes,
  the late-candle and H4+D1 hold notices, reversal closes, failed entry and
  reversal orders, and the "exit signal but positions still open — will
  retry" warning (which the VPS build used to only log). The "level closed"
  confirmation stays push-only, as on the desktop. `OnInit()` also sends
  "EA started on <symbols>", so every attach or terminal restart shows up.
- **How:** `Telegram()` POSTs to the Bot API `sendMessage` with
  `WebRequest`, the text UTF-8 percent-encoded by `UrlEncode()`. Off when
  `InpTelegramToken` or `InpTelegramChatId` is empty, skipped in the tester
  and optimiser, 5 s timeout, a failure only logged (`Telegram send failed:
  HTTP …`), never retried. The terminal must list `https://api.telegram.org`
  under Tools → Options → Expert Advisors → Allow WebRequest.
- **Secrets:** the token lives only in the chart inputs on the VPS. The repo
  is public, so it is never put in a default value or a committed `.set`.
- **Checks:** passes `mq5check.py` (stub extended with the WebRequest and
  string-conversion APIs); compiled on the VPS with MetaEditor, 0 errors and
  0 warnings. Deployed 2026-12-02 (backups `*.bak-20261202-pretelegram`),
  re-attached by the user at 04:15 UTC with the inputs set, and the test
  and start-up messages arrived.
- **Downtime alerts** are separate: healthchecks.io (see the README's VPS
  health check) now notifies by email and by Telegram through its own
  @HealthchecksBot, because a dead VPS cannot send its own alert.

## 78. Flat-level continuation guard — a decisive H4 close before a continuation, then a tight stop

**File:** `experimental-flat-level-guard-vps-ea.mq5`
**Magic number:** `20260896`
**Parent:** `ichimoku-h4-m1-vps-ea.mq5` as of 2026-12-02 (§75 key-level TP and
the §77 Telegram copy included), copied whole. The live file was not touched.

User report (2026-12-07): the key-level TP sits on the flat lines as wanted,
but an H4 trade opened today with its TP on the D1 kijun above while the
price was at a flat H4 kijun, an old TP area. The trade reversed and ran far
the other way on the wide disaster stop (8 × ATR(H4)). The user asked for:

- no continuation trade at such a level unless there was a clear, decisive
  close beyond it, and preferably one more H4 bar to see how price reacts
  (a timed delay);
- a tight stop on a continuation that does open, at the M5 kijun or a set
  length.

### Why the live build let it through

- The H4 tier's key levels are D1, W1 and MN1 only (a tier never targets
  its own TF), so an H4 kijun at the entry is invisible to it.
- The §75 re-entry lock only exists after a key-level exit, lives in memory
  (a restart clears it) and is released by **one** line-TF close beyond the
  line by any margin (`InpKLBreachBufATR = 0`).
- Nothing else looks at where the entry sits against a level, and every
  entry gets the 8 × ATR disaster stop until break-even arms.

### What the EA does (`InpFLGuard`, on)

1. **Flat line.** A tenkan, kijun, Span A or Span B of H4, D1, W1 or MN1
   (from `InpKLMinTF` up, never below H4) whose values on its last
   `InpFLFlatBars` (9; first 5, see below) closed bars lie within `InpFLFlatTolATR` (0.05) ×
   ATR(its TF). Spans are read as the cloud under those bars, as in §75.
2. **At the level.** The entry price is within `InpFLZoneATR` (1.0) ×
   ATR(H4) of a flat line, on either side.
3. **Blocked** unless the last `InpFLConfirmBars` (2) closed H4 bars all
   closed beyond the line in the trade's direction, at least one of them by
   `InpFLBreakATR` (0.3) × ATR(H4). Two bars is the "decisive close, then one
   more H4 to see the reaction". H4 closes are used for D1, W1 and MN1 lines
   too. It applies to every tier and both directions; a line ahead of the
   entry (price still under the level) can never pass, since no H4 has
   closed beyond it. One log line per H4 bar and side
   (`… buy blocked at the flat H4 kijun …`), no alert.
4. **Tight stop on a continuation that passes** (`InpFLStopMode`):
   1 (default) the M5 kijun ± `InpFLStopBufPts` (20) points, used only if it
   is behind the price and closer than `InpFLStopMaxATR` (0.5) × ATR(H4);
   otherwise that cap. 2 = always the cap. 0 = the normal disaster stop. It
   replaces the disaster stop at the order, is pushed out to the broker's
   minimum distance if needed, and is never loosened: break-even and the
   chandelier only tighten, and the disaster self-heal only runs when no
   stop exists. Lots are unchanged (`RiskLots` still sizes on 2 × ATR(tier)).
   On the H4 tier a failed continuation then loses at most a quarter of the
   risk its lots are sized for; on M15–H1, 0.5 × ATR(H4) is roughly the sized
   risk, against 8 × ATR(tier) before.
5. The entry message names the line and the tight stop
   (`…, continuation past the flat H4 kijun 4210.50, tight SL 4198.20`).

Everything is read from the bars each minute, so a restart forgets
nothing. Reversals (§75) are not affected: they are tried before this gate.
`InpFLGuard = false` gives the parent's logic exactly.

### Status

- Passed `mq5check.py`. **Not compiled in MetaEditor, not run in the MT5
  tester.**
- Simulated with `vpssim.py` (new `fl*` switches, all off = unchanged) and
  `utilities/vps-sim/flatguard_study.py`, on HistData XAUUSD M1 bid bars
  2023-04-15 to 2026-11-13, constant $0.30 spread, no swaps or slippage.
  The baseline is the live VPS build (§75 defaults) and reproduces the §75
  fourth-revision figures exactly. Raw output:
  `utilities/vps-sim/results/2026-12-07-flatguard/`. The data ends on
  13 November, so the 7 December trade itself is not in it.

### Simulation (2026-12-07)

| Config, fixed 0.1 lot | 2023 | 2024 | 2025 | 2026 | 2023–26 PF | $/oz | Trades | Tight stops hit ($/oz) |
|---|---|---|---|---|---|---|---|---|
| live VPS (§75 defaults) | 1.01 | 1.10 | 1.44 | 1.73 | 1.43 | +7,986 | 4,784 | — |
| **guard + M5-kijun stop, cap 0.5 ATR(H4) (EA default)** | 0.97 | 1.24 | 1.40 | 1.76 | **1.46** | +7,876 | 4,386 | 79 (−338) |
| guard + fixed 0.5 ATR(H4) stop | 0.96 | 1.23 | 1.40 | 1.73 | 1.45 | +7,719 | 4,362 | 35 (−427) |
| guard, normal disaster stop | 0.98 | 1.24 | 1.40 | 1.74 | 1.45 | +7,810 | 4,351 | — |
| guard, one H4 close | 0.95 | 1.20 | 1.40 | 1.71 | 1.44 | +7,629 | 4,507 | 181 (−913) |
| guard, three H4 closes | 0.97 | 1.25 | 1.42 | 1.77 | 1.47 | +8,009 | 4,330 | 39 (−135) |
| guard, zone 0.5 ATR(H4) | 0.99 | 1.18 | 1.39 | 1.71 | 1.43 | +7,809 | 4,568 | 5 (−23) |
| guard, zone 2 ATR(H4) | 1.06 | 1.15 | 1.40 | 1.73 | 1.44 | +7,357 | 4,473 | 454 (−2,380) |
| guard, flat over 3 bars | 0.99 | 1.16 | 1.47 | 1.71 | 1.44 | +7,047 | 4,150 | 120 (−524) |
| guard, flat over 9 bars | 0.96 | 1.24 | 1.46 | 1.84 | 1.50 | +8,559 | 4,478 | 28 (−101) |

| Rolling accounts, live bands | $100: ruined / below start / median end | $1,000: ruined / below start / median end |
|---|---|---|
| live VPS | 22% / 47% / $142 | 1% / 38% / $7,917 |
| **guard + M5-kijun stop (EA default)** | 25% / 40% / $576 | 3% / 31% / $16,636 |
| guard + fixed 0.5 ATR(H4) stop | 26% / 41% / $476 | 3% / 31% / $16,159 |
| guard, normal disaster stop | 25% / 40% / $555 | 1% / 31% / $16,636 |

- **The guard is a small, mixed gain.** It removes about 400 of 4,784
  trades (8%). PF rises 1.43 → 1.46, but $/oz falls slightly (−1.4%).
  2024 improves a lot (1.10 → 1.24); 2023 and 2025 get slightly worse.
- **The tight stop barely matters.** Only 79 continuations in 3.5 years
  passed the guard and then hit the tight stop. With or without it the
  figures are almost the same, and the cap (0.25–1.0 ATR) changes nothing.
  It caps the loss of the case the user reported, which is rare.
- **Rolling accounts:** fewer accounts end below their start (47% → 40%
  from $100, 38% → 31% from $1,000) and the median end is higher, but
  ruin is two or three accounts in 68 worse. With the tight stop off, ruin
  from $1,000 stays at 1%.
- **The second H4 close is worth having.** With one close, 181
  continuations hit the tight stop (−913/oz) and PF is 1.44. With two it is
  79 (−338) and 1.46; three is a little better again (1.47).
- **Flat over 9 bars is the best row** (PF 1.50, +$8,559/oz, better than
  live in 2024–2026). That was picked after seeing the table, so treat it
  as the setting to try in the tester, not as proven.
- The worst trend trade (−$260/oz) is the same in every row: the guard
  does not catch it.

### Default changed to 9 flat bars (same day)

The tables above were run with the first default of 5 flat bars
(`edge.md` and `roll.md` in the results folder too). The user asked whether 9
is worth it; a sweep of `InpFLFlatBars` alone (`sweep.md`), fixed 0.1 lot:

| Flat bars | 2023 | 2024 | 2025 | 2026 | PF | $/oz | Trades | Tight stops hit |
|---|---|---|---|---|---|---|---|---|
| live VPS (no guard) | 1.01 | 1.10 | 1.44 | 1.73 | 1.43 | +7,985 | 4,784 | — |
| 3 | 0.99 | 1.16 | 1.47 | 1.71 | 1.44 | +7,046 | 4,150 | 120 |
| 5 | 0.97 | 1.24 | 1.40 | 1.76 | 1.46 | +7,876 | 4,386 | 79 |
| 7 | 0.96 | 1.26 | 1.44 | 1.80 | 1.49 | +8,337 | 4,452 | 35 |
| 8 | 0.96 | 1.26 | 1.46 | 1.84 | 1.50 | +8,599 | 4,459 | 29 |
| **9** | 0.96 | 1.24 | 1.46 | 1.84 | **1.50** | +8,558 | 4,478 | 28 |
| 10 | 0.97 | 1.20 | 1.45 | 1.77 | 1.47 | +8,324 | 4,590 | 23 |
| 11 | 0.97 | 1.22 | 1.46 | 1.78 | 1.48 | +8,443 | 4,606 | 23 |
| 13 | 0.97 | 1.21 | 1.43 | 1.75 | 1.46 | +8,258 | 4,694 | 13 |
| 15 | 1.00 | 1.21 | 1.43 | 1.74 | 1.46 | +8,316 | 4,714 | 3 |
| 20 | 1.01 | 1.17 | 1.43 | 1.73 | 1.44 | +8,189 | 4,747 | 1 |

At 9 bars: flatness tolerance 0.1 or 0.02 ATR, or three H4 closes, all give
PF 1.50; without the tight stop 1.49.

| Rolling accounts, live bands | $100: ruined / below start / median end | $1,000: ruined / below start / median end |
|---|---|---|
| live VPS | 22% / 47% / $142 | 1% / 38% / $7,917 |
| 5 bars | 25% / 40% / $576 | 3% / 31% / $16,636 |
| **9 bars (EA default)** | **22% / 34% / $733** | **1% / 26% / $15,900** |
| 9 bars, no tight stop | 21% / 34% / $669 | 1% / 25% / $14,666 |

- **A plateau, not a spike.** 7 to 11 bars all give PF 1.47–1.50. Shorter
  counts call brief pauses flat and block good trades; longer ones rarely
  fire and drift back to the live figures.
- **At 9 bars the ruin rate is the live build's again** (the 5-bar default
  was two or three accounts worse), with fewer accounts below their start.
- 2023 is still slightly below live (0.96 against 1.01).
- The user chose 9 (2026-12-07): `InpFLFlatBars = 9`, and `vpssim.py`'s
  `fl_bars` default follows it. Still simulated only.

## 79. Telegram settings file fallback — VPS build only

**File:** `ichimoku-h4-m1-vps-ea.mq5` (magic `20260858`)
**Archived:** `archives/ichimoku-h4-m1-vps-ea-archived20261208.mq5`

User instruction (2026-12-08), after the §77 messages had stopped for days.
The token and chat id had never been written to the `ichimoku-live` chart
profile (`chart01.chr`): MT5 saves chart inputs only on a clean exit or a
profile save, and the terminal had been restarted abruptly, including by
the updater-relaunch loop that `tools/mt5-run.sh` fixed the same day. With
the inputs empty, `Telegram()` returned silently, so nothing showed it was
off. Not an experiment: no trading logic changed.

- **Fallback:** `LoadTelegramConfig()`, called from `OnInit()`, takes each
  value from its input and, only when that is empty, from
  `MQL5/Files/telegram.txt` (ANSI text, `token=…` and `chat_id=…` lines,
  `chatid` also accepted, blank lines and `#` comments ignored, spaces
  trimmed). An input that is set wins. `Telegram()` now uses the resolved
  `tgToken` / `tgChat` globals.
- **Visibility:** `OnInit()` always logs `Telegram: ON (token from …, chat id
  from …)` or `Telegram: OFF - no token, no chat id. Set …`, never the values
  themselves. Successful sends are still not logged; failures are, as before.
- **Secrets:** the file lives only on the VPS, in the terminal's
  `MQL5/Files`. The repo is public, so it is never committed.
- **Checks:** passes `mq5check.py` (stub extended with the file-reading and
  string APIs it uses). Compiled on the VPS with MetaEditor 2026-12-08, 0
  errors and 0 warnings, and moved into place (backups
  `*.bak-20261208-pretgfile`), then, before any terminal restart, rolled
  back at the user's request ("leave this feature till later"): the VPS's
  `.mq5`/`.ex5` are the backups again, i.e. the build archived as
  `archives/ichimoku-h4-m1-vps-ea-archived20261208.mq5`. To deploy later:
  compile the repo file on the VPS, create `telegram.txt`, restart. The
  desktop build is unchanged, since Telegram is VPS-only (AGENTS.md
  difference 4).


## 80. Conservative H1 + H4-only fork with a 0.01-lot floor

**File:** `experiments/experimental-h1h4-conservative-vps-ea.mq5` (magic `20260897`)
**Parent:** `ichimoku-h4-m1-vps-ea.mq5` as of 2026-12-08 (§75 key-level TP,
robustness pack, Telegram with the §79 file fallback). The parent is unchanged.

User request (2026-12-08): a conservative variant that trades only the H1 and
H4 tiers, never sends less than 0.01 lot, and can run on the same account as
the live build. Every deviation is marked `CONSERVATIVE` in the source.

- **Entry tiers.** The entry scan runs from H4 down to `FIRST_ENTRY_TIER`
  (`#define`, = 3 = H1) and stops there, so M30, M15 and M5 are never
  evaluated for a trend entry or a §75 reversal. `TierMayOpen()` is checked
  again in `RiskLots()`, `TryReversal()` and `OpenLevel()`, the only two
  functions that send orders. `InpM5Tier` and the nine M5/M15/M30 risk-%
  inputs are removed, so no `.set` file can switch a lower tier back on;
  `InpRevMinTier` defaults to 3 and anything lower is ignored. State arrays,
  exits and protection still cover all five levels, so a lower-tier position
  under this magic (only possible if one is placed by hand) is managed to its
  exit and superseded by an H1/H4 entry as in the parent. The H1 stand-in
  bias keeps the parent's default (`InpH1BiasMaxTier` = M30), so it now
  applies to no tier unless set to H1: the H1 tier needs H4 as in the live
  build. The H4 tier keeps the D1 filter.
- **0.01 floor.** `RiskLots()` is the parent's sizing (three equity regimes,
  ATR × `InpRiskATRMult`, `InpFixedLots` fallback), then `ApplyMinLots()`:
  round down to the volume step, raise to `MinTradeLots()` = max(0.01, broker
  minimum) rounded **up** to the step, clip to the broker maximum. Volumes are
  normalised to the step's decimals. `RiskLots()` returns 0 (do not trade)
  only for a disabled tier, a broker maximum below the floor, or the optional
  `InpMinLotMaxRiskPct` guard (default 0 = off): when the floor was forced up
  from the risk size and 0.01 × the money per lot at the sizing distance is
  more than that % of equity. Reversals take half the trend lots, then the
  same floor.
- **Margin.** `CapLotsToMargin()` still scales down to `InpMarginUsePct` % of
  free margin, but when not even the floor fits it now returns false and the
  trade is skipped. The parent sent the broker minimum regardless and let the
  server reject it (and posted the failure to Telegram every minute). Chosen
  because an order the margin cap forbids would either fail or leave no
  margin against drawdown. Skips go to the journal only, at most once per
  15 minutes per symbol. The risk-guard check runs before the supersede
  closes, so a ruled-out H4 entry does not close a running H1; the margin
  check runs after them, as in the parent, so their margin is freed first.
- **Coexistence.** Magic `20260897`. The §75 first-touch globals are already
  keyed by magic (`KL<magic>_…`), and every message starts with `[H1H4]`
  (via `PCTime()`), so the two EAs can share an account and a Telegram chat.
  The position comments are the parent's (`Exp Buy H1`, …); only the magic
  tells the two apart in the terminal.
- **No M1 gate — optional, off by default.** First made the default, then
  switched off the same day on the user's instruction after the simulation
  below showed it worse; the default is the live M1-to-tier stack.
  `InpChainFromM5 = true` starts the alignment stack at M5, so an H1 entry needs M5, M15, M30
  and H1 aligned and an H4 entry M5 to H4 (plus the D1 filter); M1 is no
  longer read for alignment. `ChainAligned()` is the only place that changes,
  so the §75 realign release of the re-entry lock (`KLRE_REALIGN`, not the
  default) uses the same M5-based chain. No M1 cloud check is lost: the
  strict M1 cloud rule applied only to the M5 tier, which never trades here.
  The EA still runs once per closed M1 bar.
- **Checks:** passes `mq5check.py` (stub extended with `MathCeil`,
  `MathRound`, `MathPow`). Simulated (below); not compiled in MetaEditor, not
  run in the MT5 tester.

### Simulation: M1 gate vs chain from M5 (2026-12-08)

`utilities/vps-sim/conservative_study.py`, tables in
`utilities/vps-sim/results/2026-12-08-conservative/`. `vpssim.py` gained three
switches, all off = the live build (calibration output unchanged): `min_lv`
(lowest tier that may open, 3 = H1), `chain_base` (1 = chain from M5) and
`margin_skip` (skip when not even the minimum lot fits 80% of free margin).
All runs on the §75 defaults, 2023-04-15 .. 2026-11-13, 0.30 spread, no swaps
or slippage. Screening only.

| Fixed lot, PF per oz (trades) | 2023 | 2024 | 2025 | 2026 | 2023-26 | $/oz | $/oz per trade |
|---|---|---|---|---|---|---|---|
| live VPS (M15-H4, chain from M1) | 0.96 (863) | 1.10 (1358) | 1.44 (1602) | 1.73 (985) | 1.42 | +7,900 | +1.65 |
| conservative H1+H4, chain from M1 | 1.29 (206) | 1.37 (299) | 1.96 (322) | 2.04 (184) | **1.96** | +3,772 | +3.93 |
| conservative H1+H4, chain from M5 | 0.92 (254) | 1.42 (354) | 1.78 (366) | 1.91 (217) | 1.74 | +3,632 | +3.21 |

Per tier, chain from M1 → from M5: H1 PF 1.63 → 1.48 (749 → 906 trades,
$/oz +1,568 → +1,531), H4 PF 2.66 → 2.22 (187 → 199, +1,945 → +1,766).
Kumo-touch exits (the losing exit) 106 → 142, −$3,474 → −$4,268 per oz.

Rolling 12-month starts from $100 (135 starts, every 7 days): ruined 18% with
the M1 gate against 45% without; below $100 after a year 22% against 46%;
median end $369 against $180. The live build: 25% ruined, 48% below start.

- **Dropping the M1 gate is worse.** It adds about 18% more H1/H4 trades,
  but the extra trades lose: total $/oz falls slightly while PF falls from
  1.96 to 1.74, and both tiers get worse. Only 2024 is a little better (1.42
  against 1.37); 2023 turns from profit to loss (0.92 against 1.29).
- **The H1+H4-only cut itself looks good** at a fixed lot: PF 1.96 against
  the live 1.42, better every year, with a fifth of the trades. It compounds
  more slowly from $100.
- **The 0.01 floor never binds here:** at $100 the H1/H4 risk % already gives
  more than 0.1 lot (1 lot = 1 oz in the simulator), so the 0.1 and 0.01
  minimum-lot tables are identical for the conservative configs, and the
  margin skip never triggers at 1:1000 leverage. On XM's GOLDm# the broker
  minimum is 0.1, so the EA's effective floor there is 0.1, not 0.01.
- Compounded single-year results are strongly path-dependent (the simulator
  already misses MT5's 2026 compounded path, notes §69); the fixed-lot edge
  and the rolling ruin rate are the more reliable readings.
- **Leverage 1:500** (user, 2026-12-08; `conservative_study.py --leverage
  500`, tables in `results/2026-12-08-conservative-lev500/`): the fixed-lot
  edge is identical and every $100 yearly result is the same; the rolling
  runs barely move (live ruined 25% → 26%; conservative with the M1 gate 18%,
  10th-percentile end −$31 → $15 because a margin stop-out comes earlier). At
  1 lot = 1 oz a $100 account's positions use only a few dollars of margin
  even at 1:500, so the 80% margin cap and the margin skip still never bind.
  The EA has no leverage setting: `OrderCalcMargin()` uses the account's.
- **Fixed 0.01 lot on a standard account** (user, 2026-12-08;
  `utilities/vps-sim/standard_study.py`, tables in
  `results/2026-12-08-standard-001/`): 100 oz per lot, broker minimum 0.01,
  1:500. In the EA this is every `InpRiskPct*` at 0 and `InpFixedLots = 0.01`
  (reversals' half lot is raised back to the 0.01 floor). 0.01 lot = 1 oz, so
  the dollar results equal the $/oz column above: +$3,772 over 2023-04-15 ..
  2026-11-13 (+$133 / +$354 / +$1,381 / +$1,557 by year), PF 1.96, 960
  trades, 84% winners, worst trade −$260, worst month −$151, deepest
  closed-trade drawdown $513, 7 losses in a row at most. The live build at
  the same lot: +$7,900, PF 1.42, 4,789 trades, drawdown $679. Rolling
  12-month starts (135): from $100 16% ruined; from $250 1% ruined (median
  end $1,036, median max DD 42%); from $500 none ruined or below start
  (median end $1,297, worst max DD 73%); from $1,000 worst max DD 39%. So
  0.01 fixed needs roughly $500 or more on a standard account; at $100 one
  bad run of H4 losses can take the account. Screening only: no swaps
  (standard-account gold swaps on multi-day H4 holds are not modelled),
  commission or slippage; not run in the MT5 tester.
  At **1:1000** (`standard_study.py --leverage 1000`, tables in
  `results/2026-12-08-standard-001-lev1000/`) every fixed-lot result and
  every balance from $250 up is identical. From $100 the rolling ruin rate
  is 19% instead of 16%: with less margin per position the margin stop-out
  comes later, so a few runs that 1:500 stopped with about $1 left now go to
  zero. A 0.01 lot of gold needs only a few dollars of margin, so leverage is
  not what limits this setup; the balance is.

## 81. Forex majors — the live VPS EA on EURUSD, GBPUSD and USDCHF

**File:** `experiments/experimental-forex-majors-vps-ea.mq5` (magic `20260898`)
**Parent:** `ichimoku-h4-m1-vps-ea.mq5` as of 2026-12-08 (§75 key-level TP,
robustness pack, Telegram with the §79 file fallback). The parent is unchanged.

User request (2026-12-09): backtest the VPS EA on EURUSD, GBPUSD and USDCHF,
and make an experimental EA with the tweaks those pairs need instead of gold.

### What had to change

The EA's trading logic was already symbol-agnostic: lots come from
`SYMBOL_TRADE_TICK_VALUE` / `TICK_SIZE` (MT5 converts USDCHF's franc P/L
itself), every stop, trail and key-level distance is a multiple of ATR, and
`Symbols` takes a comma list. What was gold-specific:

- **`Symbols`** `GOLDm#` → `EURUSDm#,GBPUSDm#,USDCHFm#` (XM Ultra Low Micro
  names; edit to the broker's).
- **Point inputs.** A gold point is $0.01; a 5-digit forex point is 0.1 pip.
  `InpMaxSpreadPoints` 60 → **30** (3 pips, about 2–3× a normal spread, as
  $0.60 was on gold); `Slippage` 30 → **10** (1 pip). `InpBECoverPoints` stays
  15 (1.5 pips, still covers the spread).
- **`InpRiskSplitSymbols`** (new, default `true`): `LevelRiskPct()` divides
  every risk % by the number of symbols traded, so three pairs on one account
  carry the open risk one gold chart did (20% H4 risk on three pairs at once
  would be 60%). `false` = full risk per symbol, the parent.
- The Telegram start message says "Ichimoku forex EA (§81)". Nothing else
  differs from the parent (`diff` = these lines and the header box).

**Checks:** passes `mq5check.py`. Simulated (below). Not compiled in
MetaEditor, not run in the MT5 tester.

### Simulation (2026-12-09)

`utilities/vps-sim/forex_study.py`, tables in
`utilities/vps-sim/results/2026-12-09-forex/`. HistData M1 2023-04-15 ..
2026-11-13. `vpssim.py` gained `point` (BE cover and §78 buffer, gold 0.01)
and `usd_base` (USD is the base: P/L and the sizing distance converted from
the quote at the minute's open, margin = lots × contract / leverage), plus the
CLI options `--point`, `--usd-base` and `--max-spread`; their defaults are
gold, and `calibrate` gives the documented numbers unchanged. Sizing: 1 lot =
1,000 units, 0.1 lot minimum, 1:1000. **Assumed** constant spreads: EURUSD
1.0, GBPUSD 1.5, USDCHF 1.5 pips (not XM's history). No swaps — on forex
they matter more than on the sim's other gaps — slippage or varying spread.
Each pair on its own account; three pairs sharing one account's equity was
**not** simulated. Live §75 defaults (`keylevel_study.EA`), M5 tier off.
Screening only.

| Fixed min lot, PF (trades) | 2023 | 2024 | 2025 | 2026 | 2023-26 | pips | pips/trade |
|---|---|---|---|---|---|---|---|
| EURUSD | 0.85 (909) | 0.72 (1186) | 1.04 (1187) | 0.81 (1131) | **0.85** | −4,111 | −1.0 |
| GBPUSD | 0.70 (972) | 0.67 (1300) | 0.83 (1349) | 0.82 (937) | **0.76** | −8,904 | −2.0 |
| USDCHF | 0.72 (894) | 0.65 (1293) | 0.75 (1245) | 0.71 (1109) | **0.70** | −9,918 | −2.2 |
| *XAUUSD, §80 table* | 0.96 | 1.10 | 1.44 | 1.73 | *1.42* | | |

- **No edge before costs.** At zero spread the 2023–26 PF is EURUSD 1.00,
  GBPUSD 0.96, USDCHF 0.94; the H1+H4-only tiers of §80 (best on gold, 1.96)
  give 1.03 / 1.05 / 0.98 at zero spread and 0.90 / 0.87 / 0.75 with it.
  The spread turns a break-even into a loss; no point-input tweak fixes that.
- **Where it loses:** every trend tier is below PF 1 on every pair (M15
  0.65–0.79, M30 0.69–0.82, H1 0.68–0.95, H4 0.86–0.94). The kumo-touch exit
  costs 24,700–33,900 pips per pair against +14,800–16,900 from the BE/trail
  stops; on gold the trends run far enough past the cloud to pay for those
  exits, on these pairs they do not. Only the §75 reversals are near or above
  1 (rH1 1.40–1.76, few trades).
- **Doubling the spread:** PF 0.74 / 0.61 / 0.54.
- **From $100, live risk:** ruined in 11 of the 12 pair-years (EURUSD 2025
  ended at $4); rolling 12-month starts ruined 90–100%.
- **From $100, 1/3 risk (`InpRiskSplitSymbols` with three pairs):** every
  pair-year below $100 (EURUSD best: $87 in 2025); rolling starts end below
  $100 98–100% of the time, median $29 / $11 / $10, median max DD 79–94%.

**Verdict:** on this screening the VPS rules do not carry over to these three
pairs; the EA is not worth forward-testing on them as it stands. The
experimental file is there for an MT5 real-tick test to confirm or refute the
sim (an XM real-tick run is the reference, §69); a forex version would need a
different exit for the kumo touch, not different symbol settings.

## 82. Yen crosses — the live VPS EA on EURJPY and GBPJPY

**No new EA.** The §81 file `experiments/experimental-forex-majors-vps-ea.mq5`
(magic `20260898`) runs these pairs with `Symbols = EURJPYm#,GBPJPYm#`: its
point inputs mean the same in pips on a 3-digit yen pair (30 points = 3 pips,
slippage 1 pip, BE cover 1.5 pips) and its lot sizing uses the tick value, so
MT5 converts the yen P/L. With the default `InpRiskSplitSymbols` the two pairs
run at half the live risk each. Note that 3 pips is tight for GBPJPY, whose
spread often sits near 2–3 pips: the entry gate would block more often there.

User request (2026-12-09), after §81 and the question of why gold suits the
EA: backtest EURJPY and GBPJPY. **Simulated only** (`vpssim.py` screening);
not run in the MT5 tester.

### Why gold suits the EA (measured 2026-12-09, same data window)

| | Net move | Spread / mean M15 range | H4 efficiency (26) | H4 variance ratio (26) | H4 alignment: +2 ATR before −1 ATR |
|---|---|---|---|---|---|
| XAUUSD | +94% | **5.5%** | 0.20 | **1.01** | 37% |
| EURUSD | +1% | 16.3% | 0.19 | 0.92 | 34% |
| GBPUSD | +7% | 19.6% | 0.18 | 0.89 | 32% |
| USDCHF | −7% | 27.4% | 0.18 | 0.98 | 34% |
| EURJPY | +20% | 12.9% | 0.19 | 0.87 | 31% |
| GBPJPY | +27% | 17.1% | 0.18 | 0.91 | 31% |

Gold's fixed-lot edge is almost all **longs in its 2023–26 rally** (long PF
1.15 / 1.28 / 1.70 / 2.04 by year; shorts 0.81 / 0.68 / 0.84 / 1.36), on a
spread 3–5× cheaper relative to its range than any of the forex pairs. Its
trendiness without the drift is only slightly better (variance ratio 1.01 vs
0.87–0.98). So the EA rewards a sustained one-way trend plus a small
spread/range, and the live gold edge depends on that regime holding.

### Simulation (2026-12-09)

`utilities/vps-sim/forex_study.py --set jpy`, tables in
`utilities/vps-sim/results/2026-12-09-jpy/`. `vpssim.py`'s `usd_base` is now
one case of a per-minute conversion array `CONV` (USD per quote unit): 1 for a
USD quote, 1 / price for `usd_base`, and 1 / USDJPY for `conv_pair="USDJPY"`
(new switch and `--conv-pair`; USDJPY must be downloaded). The margin, sizing
distance and P/L all use it. The §81 tables reproduce exactly and `calibrate`
is unchanged. `forex_study.py` gained `--set majors|jpy`, and a stress run
whose spread is above the entry gate now runs with the gate off (the §81
stress was not affected). **Assumed** spreads: EURJPY 1.5 pips, GBPJPY 2.5
pips. Point 0.001, sizing and other caveats as §81. Pips here are true pips.

| Fixed min lot, PF (trades) | 2023 | 2024 | 2025 | 2026 | 2023-26 | pips | at zero spread |
|---|---|---|---|---|---|---|---|
| EURJPY | 0.82 (884) | 0.91 (1437) | 0.87 (1466) | 0.65 (1049) | **0.83** | −8,804 | 0.95 |
| GBPJPY | 0.99 (846) | 0.83 (1342) | 0.55 (1077) | 0.80 (1046) | **0.76** | −15,371 | 0.90 |

- **Below 1 even at zero spread**, which is worse than the majors (about 1.0
  there). H1+H4 only: 0.81 / 0.70 (0.86 / 0.76 at zero spread).
- **Both directions lose.** EURJPY longs 0.83 / 0.77 / 1.00 / 0.60 by year,
  shorts 0.80 / 1.25 / 0.64 / 0.73; GBPJPY longs 1.11 / 0.73 / 0.61 / 0.74,
  shorts 0.75 / 1.12 / 0.39 / 0.88. The yen crosses rose 20–27% over the
  window, but in sharp swings that mean-revert on H4 (variance ratio
  0.87 / 0.91), so the H4 bias keeps flipping into the wrong side.
- **Kumo-touch exits** cost 46,300 (EURJPY) and 58,600 (GBPJPY) pips against
  +26,600 / +30,900 from BE/trail stops. Every trend tier is below 1 (H4 0.93
  / 0.69), and unlike the majors the §75 reversals lose too (rH1 0.54 / 0.78).
- **From $100:** ruined in all 8 pair-years at live risk. At half risk (the
  two-pair split) every pair-year ends below $100 and GBPJPY is ruined in
  2024 and 2025; rolling 12-month starts are ruined 19% (EURJPY) and 74%
  (GBPJPY) of the time.

**Verdict:** no edge on EURJPY or GBPJPY on this screening, so not worth
forward-testing as the EA stands. Of the five forex pairs screened (§81, §82),
none matches gold.

## 83. New York time on alerts — VPS build only

**File:** `ichimoku-h4-m1-vps-ea.mq5` (magic `20260858`)
**Archived:** `archives/ichimoku-h4-m1-vps-ea-archived20261209.mq5`

User instruction (2026-12-09): the Telegram messages should show New York
time. The stamp at the start of each message ("3:54 AM | Buy GOLDm# M15 …")
came from `PCTime()`, which read `TimeLocal()` — the VPS machine's own
clock, not the MT5 server time. Not an experiment: no trading logic changed.

- **Change:** `PCTime()` now formats `NewYorkTime()`: `TimeGMT()` minus 5 h
  (EST), or minus 4 h (EDT) from 07:00 GMT on the second Sunday of March to
  06:00 GMT on the first Sunday of November (US rules since 2007), found by
  the new `NthSunday()`. Same `h:mm AM/PM` format, so every Telegram
  message, push notification and journal line built from it is in New York
  time.
- **Assumption:** `TimeGMT()` is right only if the VPS clock and its time
  zone (as Wine sees it) are right; check the first message after deploying
  against a New York clock.
- **Desktop build:** unchanged — its `PCTime()` still gives the PC's local
  time for its `Alert()` popups (AGENTS.md difference 5).
- **Checks:** passes `mq5check.py` (stub gained `TimeGMT` and `ZeroMemory`).
  The DST rule, ported line for line to Python, matches the
  `America/New_York` zone at every 15 minutes of 2020–2030. Not compiled in
  MetaEditor, not deployed to the VPS.

## 84. Paper runs R2 and R4 — S1 on the 2010–2023 gold holdout, and its ablations (simulated)

**Date:** 2026-12-09. **What:** the first execution runs of the research paper (`research-paper/PAPER-PLAN.md` §3.2). Four simulator switches were added to `utilities/vps-sim/vpssim.py`, all off by default: `td_top` (top-down: every tier needs M1..H4 aligned), `no_h1s` (no H1 stand-in), `no_d1` (no D1 filter on the H4 tier) and `cloud_mode` (cloud-twist gate off / tier TF only / current + future). There is also a new run script, `utilities/paper/runs.py`. No EA file changed.

**Verified:** with every switch off, the simulator gives the same 26,604 trades (2010–2026, fixed lot) as the frozen copy named in `research-paper/FREEZE.md`. **Simulated only** (HistData M1, constant spread, no swaps or slippage); nothing was compiled or run in MT5.

**Result** (fixed 0.1 lot, $0.30 spread, PF with weekly block-bootstrap 95% CI):

| | Holdout 2010 – 2023-03 | Development 2023-04 – 2026-11 |
|---|---|---|
| S1 (live logic of 2026-09-23) | 0.93 [0.87, 0.99], 20,845 trades | 1.28 [1.05, 1.57], 5,759 trades |
| S1, no spread | 1.10 [1.03, 1.18] | 1.35 [1.12, 1.65] |
| top-down | 0.99 [0.89, 1.09] | 1.35 [1.05, 1.68] |
| H1 stand-in off | 0.96 | 1.33 |
| M5-base chain (§54) | 0.91 | 1.23 |

The live logic's signal has a small gross edge on 13 years it was never tuned on. A $0.30 spread removes it: 9 of the 13 holdout years have a PF below 1, and the net edge appears only in 2025–26. Top-down alignment scores at least as well as bottom-up. In this system the two differ only on the M15 and M30 tiers, because for H1 and H4 the H4 bias already demands full M1→H4 agreement. Dropping the H1 stand-in raises PF in both periods. Full tables, every variant and the provenance are in `research-paper/RESULTS.md` and `research-paper/results/2026-12-09-r2r4*/`.

**Not done:** MT5 real-tick confirmation of a holdout year, a price-proportional spread model, swaps, baselines and the paired statistics (paper runs R3, R5, R6, R7).

**Addendum (2026-12-09), trend-only scope.** The author scoped the strategy to trending gold markets: not for higher-timeframe consolidation or price inside the cloud, with H4 as the minimum trend and the H1 stand-in kept. New simulator switch `d1_all` (off by default): every tier needs D1 aligned, not only the H4 tier. With it (fixed lot, $0.30): holdout PF 0.93 → 1.03 [0.91, 1.17], 20,845 → 8,061 trades; development 1.28 → 1.64 [1.17, 2.18]; gross holdout PF 1.20 [1.06, 1.36]. Every year from 2021 to 2026 is above 1. Chosen after seeing the holdout, so the clean test is the forward test. Simulated only; no EA changed. Detail in `research-paper/RESULTS.md`.

**Addendum 2 (2026-12-09), paper tests** (`utilities/paper/tests.py`; simulated only). Break-even constant spread on the 2010–23 holdout: S1 $0.17, T_d1trend $0.37. Swaps barely matter (about 0.2 nights per trade). Shifting the H4/D1 trend in time (placebo, 20 draws) drops the T_d1trend holdout PF from 1.03 to 0.74–0.85, so the higher-timeframe trend timing carries the edge. In 2023–26, T_d1trend's daily Sharpe is 1.90 against 0.65 for buy-and-hold and 0.55 for TSMOM 252d, with alpha t = 3.6 after both. Its holdout alpha is not significant. The edge is largest in low-volatility trends. Full table in `research-paper/RESULTS.md`.

## 85. Gold-trend system S1T — D1 trend for every tier (experiment EA for the research paper)

**Date:** 2026-12-10. **File:** `experiments/experimental-gold-trend-d1-all-tiers-vps-ea.mq5`, magic `20260899`. **Parent:** `archives/ichimoku-h4-m1-vps-ea-archived20261201.mq5` = frozen S1, the live VPS logic of 2026-09-23 (M5 tier off, robustness pack, no key-level TP, no Telegram). The live VPS build is not changed (author's instruction).

**Why:** the author scoped the strategy and the paper to trending gold markets: not for higher-timeframe consolidation or price inside the cloud, with H4 as the minimum trend and the H1 stand-in kept (2026-12-09). The simulator tested that scope as `d1_all` (§84 addenda): it lifted the 2010–23 holdout from PF 0.93 to 1.03 and the 2023–26 data from 1.28 to 1.64 (fixed lot, $0.30). Shifting the H4/D1 trend in time destroyed the edge (placebo p = 0.00). This EA is that rule in MQL5.

**The change:** a new input `InpD1TrendAllTiers` (default true). After the existing H4-tier D1 filter, the entry loop adds `if(InpD1TrendAllTiers && DailyAlign(s) != st) continue;`, so every tier needs `DailyAlign()` (D1 price and chikou clear of tenkan, kijun and cloud) in the trade's direction. `false` gives the parent's logic exactly. Nothing else changed apart from the header box and the magic.

**Status:** passes `mq5check.py`. Simulated only, through the simulator switch, not this file. Not compiled in MetaEditor, not run in MT5. Frozen for the paper (`research-paper/FREEZE.md` §7). It is the primary arm F1T of the draft forward-test protocol.

## 86. Where the big M15–H4 losses sit on the higher timeframes — an HTF filter study (simulated)

**Date:** 2026-12-10. **What:** a study; the experiment EA followed the same day (end of section). The user asked to inspect the HTF structure around the
large M15–H4 losses, and to look for patterns that could become HTF filters. New script
`utilities/vps-sim/htf_loss_study.py` (with `htf_filters.py`). New simulator switch `gate` in
`vpssim.py` (default off: with it off, `calibrate` and the §78 baseline reproduce exactly). `gate` is a
per-tier, per-direction entry mask built in Python. A blocked tier is skipped and a smaller tier may
still open, as with the §78 guard. Reversals are not gated. Output:
`utilities/vps-sim/results/2026-12-10-htf-losses/` (`autopsy.md`, `filters.md`, `holdout.md`,
`big_losers.csv` with every feature of the 456 big losers).

**Verified:** simulated only (HistData XAUUSD M1, $0.30 constant spread, no swaps or slippage, fixed
0.1 lot unless stated). Baseline = the live VPS build (§75 defaults). Nothing compiled, nothing run in
MT5, no `.mq5` file changed.

### Method

Each M15–H4 trend trade from 2023-04-15 to 2026-11-13 (4,539 trades, PF 1.44) was tagged at its entry
minute with the last closed H1, H4, D1 and W1 bars, as the EA could read them live. Tags: distance
beyond the cloud, from the kijun and from the tenkan; tenkan − kijun; kijun slope; future-cloud twist;
alignment and how long it has held; place in the 52-bar range; ATR regime; last bar's body; and the
room to the nearest H4–MN1 key line ahead. All are in ATR(TF), signed so that + means in the trade's
favour. **Big losers** = the worst 10% of each tier by $/oz: 456 trades, **77% of all gross loss**,
almost all closed by the kumo-touch exit at about −1.5 to −1.7 × the sized 2 ATR risk.

### What the losers have in common

- **M15/M30 (358 of the 456): entries against a stalled or opposing H4/D1.** Big losers are entered
  close to the H4 cloud: 723 of the 845 trades within 1 ATR(H4) of it are H1 stand-in trades taken on
  a flat H4. They are also entered with price hugging the D1 tenkan, or with D1 not aligned. Two
  contexts lose in every year 2023, 2024, 2025 and 2026:
  - price ≤ 1 ATR(H4) beyond the H4 cloud: blocked trades' PF 0.72 / 0.88 / 0.91 / 0.84;
  - price < 0.7 ATR(D1) beyond the D1 tenkan: PF 0.63 / 0.82 / 0.98 / 0.89.

  Both thresholds sit on plateaus (H4 cloud 0.5–1.5 ATR, D1 tenkan 0.5–0.7 ATR). Neither pattern
  appears on the H1 and H4 tiers.
- **H1/H4 (98): over-stretched entries.** Their worst losses come more than 4.5 ATR(H4) beyond the
  H4 kijun, often with no key line left ahead (all-time highs). An example is the −260 $/oz H4 long
  of 2025-10-17 at the gold top. Trades above that stretch: 87, PF 0.39, worse in three of four years.
  Stretch on D1 is *not* bad: a large D1 extension is strong trend and wins.
- "D1/W1 not aligned" separates strongly overall, but much of it is shorts in the 2023–25 gold bull.
  It turns positive in 2026.

### Filters re-simulated through the gate (thresholds read on 2023–26)

| Config | 2023 | 2024 | 2025 | 2026 | PF | $/oz | Trades | $100: ruined / below / median | $1,000: ruined / below / median |
|---|---|---|---|---|---|---|---|---|---|
| live VPS (§75 defaults) | 1.01 | 1.10 | 1.44 | 1.71 | 1.42 | +7,927 | 4,790 | 22% / 47% / $142 | 1% / 38% / $7,917 |
| A M15/M30: ≤ 1 ATR(H4) beyond H4 cloud | 1.00 | 1.23 | 1.64 | 1.67 | 1.51 | +7,620 | 4,107 | 22% / 32% / $1,059 | 1% / 26% / $18,064 |
| B M15/M30: < 0.7 ATR(D1) beyond D1 tenkan | 1.03 | 1.21 | 1.69 | 1.81 | 1.58 | +8,409 | 4,039 | 21% / 35% / $696 | 1% / 25% / $16,442 |
| C M15/M30: > 1 ATR(D1) wrong side of D1 cloud | 1.06 | 1.09 | 1.65 | 1.82 | 1.54 | +7,966 | 4,029 | 24% / 43% / $495 | 1% / 28% / $14,790 |
| D H1/H4: > 4.5 ATR(H4) beyond H4 kijun | 0.99 | 1.10 | 1.45 | 1.74 | 1.44 | +8,026 | 4,712 | 21% / 41% / $268 | 0% / 38% / $10,652 |
| E no H1 stand-in (as a gate) | 1.02 | 1.14 | 1.66 | 1.73 | 1.52 | +6,722 | 3,590 | 24% / 43% / $150 | 1% / 31% / $14,796 |
| A + B + D | 1.02 | 1.24 | 1.71 | 1.81 | 1.59 | +7,982 | 3,846 | 13% / 25% / $1,084 | 0% / 25% / $16,400 |
| A + B + C + D | 1.03 | 1.25 | 1.77 | 2.06 | 1.70 | +8,657 | 3,515 | 12% / 22% / $1,380 | 0% / 22% / $16,730 |
| §85 `d1_all` (D1 aligned, every tier) | 1.09 | 1.32 | 1.88 | 2.73 | 1.92 | +7,675 | 2,511 | 19% / 25% / $498 | 1% / 18% / $17,514 |
| §85 `d1_all` + A + D | 1.07 | 1.35 | 1.91 | 2.89 | 1.98 | +7,704 | 2,383 | **9% / 19% / $1,051** | **0% / 15% / $18,662** |

Rolling accounts: 68 starts every 14 days, 12 months each, at the live risk bands.

### Holdout 2017–2022, rules frozen (`data/XAUUSD-long.pkl`)

| Config | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | PF | $/oz | Trades |
|---|---|---|---|---|---|---|---|---|---|
| live VPS | 0.91 | 0.93 | 0.87 | 0.81 | 0.91 | 0.96 | 0.88 | −1,582 | 7,078 |
| A + B + C + D | 1.03 | 0.93 | 1.02 | 0.82 | 1.08 | 0.97 | 0.94 | −584 | 4,671 |
| §85 `d1_all` | 1.06 | 1.22 | 1.03 | 0.87 | 1.44 | 1.08 | **1.04** | +233 | 2,635 |
| §85 `d1_all` + A + D | 1.03 | 1.18 | 1.01 | 0.88 | 1.39 | 1.08 | 1.04 | +199 | 2,557 |

MN1 key lines exist only from 2021 in this file, so before then the baseline is not exactly the live
EA. Compare the rows with each other, not with §84.

### Reading

- **The losses are an HTF-trend problem.** Most of the money is lost by M15/M30 trades taken while
  H4 and D1 are flat or against the trade, and by H1/H4 trades taken after a long H4 run.
- **Every rule cuts the holdout loss, and none adds a new edge there.** A–D are each better than live
  on 2017–22. Their combination still loses (PF 0.94).
- **D1 alignment on every tier (§85 `d1_all`, already an experiment EA) is the strongest single HTF
  filter.** It is the only one above PF 1 on the holdout. B and C are partial versions of it and add
  nothing once it is on.
- **A (H4-cloud proximity) and D (H4 stretch cap) on top of `d1_all`:** on 2023–26 they halve the
  $100 ruin rate (19% → 9%) and lift PF 1.92 → 1.98. On the holdout they change nothing (1.04 →
  1.04). They are risk trims, not proven edge.
- Every threshold was read on 2023–26. The holdout is the only clean check, and a forward or MT5
  real-tick test is still needed.

### Experiment EA (same day, user instruction)

**File:** `experimental-htf-loss-filters-vps-ea.mq5`, **magic `20260900`**. **Parent:**
`ichimoku-h4-m1-vps-ea.mq5` as of 2026-12-10 (§75 key-level TP, Telegram, New York time), copied
whole. The live file was not touched: apart from the header box, the new inputs, the two functions and
the two hooks, the only line that differs is the magic number.

Inputs (`input group "HTF loss filters (notes §86)"`). Every filter off = the parent's logic exactly.

| Input | Default | What it does |
|---|---|---|
| `InpHTFD1AllTiers` | true | every tier needs `DailyAlign()` with the trade (§85's rule, vps-sim `d1_all`). Placed right after the H4-tier D1 filter, so it gates reversals too, as simulated |
| `InpHTFH4CloudGap`, `…ATR`, `…MaxTier` | true, 1.0, 2 | rule A: tiers up to M30 blocked unless the bid is more than 1 × ATR(H4) beyond the H4 cloud's far edge in the trade's direction (inside the cloud or on the wrong side blocks too) |
| `InpHTFStretchCap`, `…ATR`, `…MinTier` | true, 4.5, 3 | rule D: H1 and H4 blocked when the bid is more than 4.5 × ATR(H4) beyond the H4 kijun |
| `InpHTFD1Tenkan`, `…ATR` | false, 0.7 | rule B, for tiers up to `InpHTFD1MaxTier` (2) |
| `InpHTFD1Cloud`, `…ATR` | false, 1.0 | rule C, same tiers |

Rules A to D are read on the last closed H4 or D1 bar (cloud under the bar, kijun, tenkan; ATR(14) from
the §75 key-level handles) and the bid, as in the simulation. A value that cannot be read never blocks.
They sit after the §75 reversal and re-entry-lock checks: a blocked tier is skipped and a smaller tier
may still open, as in vps-sim's `gate`. A block prints one journal line per tier, side and H4 bar
(`GOLDm# M15 buy blocked (§86): H4 cloud gap 0.42 ATR(H4) <= 1.00`); no Telegram, no notification.

Defaults = the "§85 `d1_all` + A + D" row above. B and C are off because they added nothing once D1
alignment is on.

**Status:** passes `mq5check.py`. Simulated only, through the simulator switches (`d1_all`, `gate`), not
this file. Not compiled in MetaEditor, not run in the MT5 tester.


## 87. Hardened VPS build — 2026-12-10 engineering, execution, §75, capital-safety and §86 HTF-filter fork

**Date:** 2026-12-10. **File:** `experiments/experimental-hardened-vps-ea.mq5`, magic `20260901`. **Parent:** `ichimoku-h4-m1-vps-ea.mq5` as of 2026-12-10 (§75 key-level TP, §77/§79 Telegram + file fallback, §83 New York time, R2–R6 robustness pack). The live VPS and desktop builds are untouched.

**Why:** A full code and VPS-reliability review of the live VPS EA (2026-12-10) identified unpromoted capital-safety defects from §74, newly introduced live bugs in the §75 key-level/reversal merge, and execution/plumbing defects not previously flagged (`SetTypeFillingBySymbol` missing on closes, blocking `Telegram()` HTTP calls before broker closes/opens, missing `EMPTY_VALUE` guards on Ichimoku buffers, `lastMinuteKey` rollover skip race, silent R2 unknown-position halts, cold-start R4 peak rebuild failure, handle duplication, and per-minute buffer churn). Following the merge of §86 (`experimental-htf-loss-filters-vps-ea.mq5`, magic `20260900`), this fork carries magic `20260901` and also integrates the §86 HTF loss filters (Rules A, D, plus optional B/C) hardened with `ValidPx()` guards. Review recommendation R1 (supersede-invariant abort on failed close) remains **omitted** per `AGENTS.md`.

### Changes implemented

- **Execution & order plumbing:**
  - **Filling mode on closes (C3):** `trade.SetTypeFillingBySymbol(sym)` is called in `CloseLevelPositions()`, `ManageReversals()`, and `CloseAllReversals()` before every `PositionClose`, preventing `10030 INVALID_FILL` after a VPS restart on IOC/Return brokers.
  - **Order-first notifications & Telegram resilience (C4, M7):** `ExitLevel()`, supersede closes, and `ManageReversals()` execute broker close/open orders *before* calling `SendNotification()` / `Telegram()`. `InpQuietRetries` (default `true`) sends failed-exit/supersede alerts once per trade instead of every minute; `InpTelegramTimeoutMs = 2000`; `InpTelegramBackoffMin = 5` pauses Telegram HTTP calls after 3 consecutive failures while keeping journal prints; `LoadTelegramConfig()` strips a leading UTF-8 BOM and logs `GetLastError()` on open failure.
  - **Invalid-price / `EMPTY_VALUE` guards (H1):** `ValidPx()` (`v > 0 && v != EMPTY_VALUE && MathIsValidNumber(v)`) guards every Ichimoku, ATR, HTF-filter, and quote read, preventing `DBL_MAX` phantom long exits, false bearish signals, and false §86 filter blocks on unwarmed bars.
  - **Per-symbol M1 bar gate (H4):** Replaces the global `lastMinuteKey` shortcut with O(1) `iTime(syms[s], PERIOD_M1, 1) != lastM1bar[s]`.
  - **Fill price, retcode verification, same-bar re-entry block & trade environment check (M4):** `InpUseFillPrice = true`, `OrderFilledOK()` (`TRADE_RETCODE_DONE` / `DONE_PARTIAL`), `InpNoSameBarReentry = true`, and `TradeEnvironmentOK()` (connectivity, AutoTrading, full trading mode) with deduplicated logging.
  - **R2 alert & R4 cold-start peak fix (H5):** `LogUnknownOnce()` notifies via `Print`, `SendNotification`, and `Telegram` and prunes closed tickets. `InpPeakSinceEntry = true` folds M1 bars from the entry minute with a retryable `peakRebuilt` flag.
  - **Short missing-SL & breached disaster stop (H3):** `InpShortStopFix = true` and `InpDisasterBreachClose = true`.
  - **Unified SL+TP modification & handle/cache efficiency (M1, M2, M5):** All indicator handles pre-initialized to `INVALID_HANDLE`; duplicate M15–D1 KL handles eliminated (26 → 12–17 handles/symbol); per-bar alignment & KL caching; incremental forming-candle range in `REVT_TF_BAR`; shared `AlignOn()`; single unified `PositionModify` per matching ticket per minute.
  - **VPS liveness heartbeat (H6):** `InpHeartbeatMin = 5` writes `MQL5/Files/heartbeat_20260901.txt` for external health checks.
- **§75 Key-Level TP & Reversal hardening (C1, H2, M3):**
  - `KLBarEnd()` / `KLBarOpen()` zero-time guards + bounds checks; `InpPersistKLState = true` persists `posId`, `klFloor`, `tpLine`/`tpLi`, `pend*`, `holdUntil`, `lock*`, and `tchIn` in Terminal GVs; `KLUpdateTouches()` starts at `InpKLMinTF`.
  - `InpRevEnabled = true` with `InpRevNoConflict = true` isolates reversals from open trend trades and opposing reversals; `ManageReversals()` computes kijun TP per direction and logs failures; `klHold` uses `continue`; lower-TF exits cannot overwrite active higher-TF locks.
- **Session trade guard (XM live fix):**
  - `InpSessionTradeGuard = true` checks `SymbolInfoSessionTrade()` so XM Monday `01:00–01:01` quote-only open minutes are skipped instead of throwing `retcode 10018 [Market closed]` (verified **0** `10018/10030/10019` errors across all of 2026).
- **§85 trend scope, §86 HTF loss filters & aggressive `$100` multi-account defaults (C1, C2, C5):**
  - §85 `InpD1TrendAllTiers = true` + §86 `InpHTFH4CloudGap = true` (1.0 ATR(H4), up to M30), `InpHTFStretchCap = true` (4.5 ATR(H4), H1/H4), and optional off-by-default `InpHTFD1Tenkan` / `InpHTFD1Cloud`, all guarded with `ValidPx()`.
  - **Hard-coded defaults = aggressive `$100` multi-account `turbo-pyr` profile + strong withdrawal alerts:** `InpOnePosition = false` (pyramids M15–H4 into aligned D1 trends), `InpSizeOnCloudDist = false`, full live risk bands (`InpRiskScale = 1.0`), `InpSkipOnNoSizing = true`, `InpMarginSkip = true`, `FloorToStep()`, pre-supersede sizing check, and netting-account startup warning. Optional §74 capital brakes (`InpMaxOpenRiskPct`, `InpDailyLossPct`, `InpWeeklyLossPct`, `InpDDRiskAtPct`, `InpFriFlatHour`) and optional equity protection (`InpTierRatchetHWM`, `InpProfitFloorEnabled`, `InpFloorAtTier2 = 5500`, `InpFloorTrailTier2Pct = 0.0`, `InpFloorAtTier3 = 11000`, `InpFloorTrailPct = 15.0`) are all built in behind inputs and default to **off** so the bot never stalls or auto-pauses during aggressive `$100` scaling.
  - **Withdrawal milestone alerts (default ON, never pauses trading):** `InpWithdrawMilestones = "1000,3000,5000,7000,9000,13000,15000"` and `InpWithdrawSuggestPct = 30.0` fire a high-urgency Telegram + Push + Journal alert (`STRONG RECOMMENDATION — WITHDRAW NOW`) at each milestone (persisted in GV `MSTONE`, resettable via `InpResetProfitLock`, with `SyncWithdrawalsToHWM()` detecting `DEAL_TYPE_BALANCE < 0` withdrawals if ratchet/floor are turned on).
  - Credential-free presets saved at `experiments/presets/hardened-turbo-pyr.set` (matches defaults) and `experiments/presets/hardened-conservative.set` (15–19% DD survival profile for `$1,000+` accounts).

### Status & MT5 Verification (2026-12-10, local Wine MT5 on XMGlobal-MT5 5)

- **Passes `mq5check.py`** (0 errors, 0 warnings) and **compiled clean in MetaEditor64** (`0 errors, 0 warnings`, 3,688 ms on the final hardcoded defaults; `experimental-htf-loss-filters-vps-ea.mq5` and `ichimoku-h4-m1-vps-ea.mq5` also compiled with `0 errors, 0 warnings`).
- **Backtested in MT5 Strategy Tester** on XM `GOLDm#`, M1, **1-minute OHLC (`Model=1`, 100% history quality, real XM M1 bars, bar spreads and swaps)**, 1:1000 leverage. Full-year real-tick (`Model=4`) testing was paused because XM tick downloads took ~7–10 min/month and the local disk had only 3.6 GB free (99% full); real-tick confirmation on `Model=4` and 2024/pre-2023 ranging years are still needed.

| Run (`GOLDm#`, M1-OHLC, 1:1000) | Year | Deposit | Net $ | PF | Max Eq DD | Trades | Win % | Sharpe |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Live VPS (`20260858`) | 2026 | $100 | +14,948.92 | 1.59 | 27.47% | 1,142 | 72.94% | 4.39 |
| Live VPS (`20260858`) | 2026 | $1,000 | +18,512.08 | 2.13 | 40.84% | 1,142 | 72.94% | 3.13 |
| §86 HTF Filters (`20260900`) | 2026 | $100 | +16,336.40 | 2.17 | 31.67% | 544 | 76.84% | 6.10 |
| §86 HTF Filters (`20260900`) | 2026 | $1,000 | +22,324.54 | 4.39 | 35.09% | 544 | 76.84% | 5.42 |
| **§87 default `turbo-pyr` (`20260901`)** | 2026 | $100 | **+16,215.04** | 2.17 | 31.67% | 543 | 76.61% | **6.09** |
| **§87 default `turbo-pyr` (`20260901`)** | 2026 | $1,000 | **+22,295.16** | **4.39** | 35.09% | 543 | 76.61% | 5.42 |
| §87 `turbo-pyr` + ratchet & fixed $5.5k/15% T3 floor | 2026 | $100 | +13,105.75 | 1.98 | 34.13% | 541 | 76.34% | 5.23 |
| §87 `turbo-pyr` + ratchet & fixed $5.5k/15% T3 floor | 2026 | $1,000 | +18,304.06 | 3.41 | **26.02%** | 541 | 76.34% | 5.43 |
| §87 `turbo-pyr-str1` (`StretchMinTier=1`) | 2026 | $100 | +14,535.68 | 2.22 | 34.13% | 523 | 77.63% | 6.26 |
| §87 `fast-1pos` (full bands, 1 pos) | 2026 | $100 | +1,579.08 | 4.03 | 41.78% | 106 | 79.25% | 5.76 |
| §87 `conservative` preset (`20260901`) | 2026 | $100 | +97.37 | 2.16 | **18.58%** | 111 | 75.68% | 5.06 |
| §87 `conservative` preset (`20260901`) | 2026 | $1,000 | +440.78 | 2.03 | **17.37%** | 101 | 76.24% | 4.08 |
| §87 `conservative` + `InpRiskScale=1.0` | 2026 | $100 | +144.15 | 2.57 | 22.69% | 108 | 77.78% | 5.68 |
| §87 `conservative` + `InpRevEnabled=true` | 2026 | $100 | +130.48 | 2.65 | 18.73% | 119 | 77.31% | 6.44 |
| §87 `conservative` + `InpHTFStretchMinTier=1` | 2026 | $100 | +115.84 | 2.70 | 18.59% | 108 | 78.70% | 6.39 |
| §87 `conservative` (no §86 A+D) | 2026 | $100 | +83.99 | 1.90 | 25.73% | 103 | 76.70% | 4.31 |
| Live VPS (`20260858`) | 2025 | $100 | +19,384.73 | 1.66 | **89.72%** | 1,567 | 74.47% | 2.83 |
| Live VPS (`20260858`) | 2025 | $1,000 | +22,512.57 | 1.75 | 39.08% | 1,567 | 74.47% | 2.64 |
| §86 HTF Filters (`20260900`) | 2025 | $100 | +13,495.18 | 2.61 | 27.01% | 912 | 78.40% | 3.28 |
| §86 HTF Filters (`20260900`) | 2025 | $1,000 | +19,524.61 | 1.66 | **69.46%** | 912 | 78.40% | 2.63 |
| **§87 default `turbo-pyr` (`20260901`)** | 2025 | $100 | **+13,540.48** | **2.61** | **27.01%** | 912 | 78.40% | 3.28 |
| **§87 default `turbo-pyr` (`20260901`)** | 2025 | $1,000 | **+19,533.97** | 1.66 | 69.46% | 912 | 78.40% | 2.63 |
| §87 `turbo-pyr` + ratchet & fixed $5.5k/15% T3 floor | 2025 | $100 | +13,257.25 | 2.57 | 27.01% | 910 | 78.35% | 3.25 |
| §87 `turbo-pyr` + ratchet & fixed $5.5k/15% T3 floor | 2025 | $1,000 | +4,480.00* | — | — | — | — | — |
| §87 `turbo-pyr-str1` (`StretchMinTier=1`) | 2025 | $100 | +14,796.89 | **2.99** | 45.65% | 868 | 78.46% | 3.34 |
| §87 `fast-1pos` (full bands, 1 pos) | 2025 | $100 | +756.58 | 1.24 | 63.79% | 157 | 73.89% | 2.74 |
| §87 `conservative` preset (`20260901`) | 2025 | $100 | +141.21 | 2.06 | **18.45%** | 170 | 71.18% | 5.50 |
| §87 `conservative` preset (`20260901`) | 2025 | $1,000 | +1,316.64 | 2.09 | **16.27%** | 170 | 71.18% | 5.16 |
| §87 `conservative` + `InpRiskScale=1.0` | 2025 | $100 | +293.44 | 2.20 | 21.90% | 161 | 71.43% | 5.70 |
| §87 `conservative` + `InpRevEnabled=true` | 2025 | $100 | +153.66 | 2.26 | **15.34%** | 165 | 70.91% | 5.95 |

*\*2025 `$1,000` with optional profit floor enabled locked `$5,480` on 2025-08-11 (avoiding the −69.5% summer crash; adding a 25% Tier-2 trail locked `$9,459` on 2025-06-16, but also tripped mid-year on normal `$100` 30–34% pullbacks, which is why the aggressive default leaves `InpProfitFloorEnabled = false` and relies on milestone withdrawal alerts instead).*

- **Reading:** Default `turbo-pyr` matches §86's 136×–163× `$100` scaling (`+$13,540` in 2025 at 27.0% DD vs Live's 89.7% DD; `+$16,215` in 2026 vs Live's `+$14,949`) while fixing every execution/plumbing/§75 bug found in the 2026-12-10 audit and adding New York-timestamped `$1k–$15k` withdrawal milestone alerts.
- **Not yet verified:** full-year `Model=4` real-tick runs, 2024/pre-2023 ranging years on XM data, and a brief demo restart drill (`telegram.txt` load + GV recovery).

## 88. Promotion of §87 hardened build into the main VPS and desktop builds (2026-12-10)

**Date:** 2026-12-10. **Files:** `ichimoku-h4-m1-vps-ea.mq5` (magic `20260858`) and `ichimoku-h4-m1-mt5pc-ea.mq5` (magic `20260860`). **Archived:** `archives/ichimoku-h4-m1-vps-ea-archived20261210.mq5` and `archives/ichimoku-h4-m1-mt5pc-ea-archived20261210.mq5`.

**What:** User instruction ("go ahead and promote") to promote `experiments/experimental-hardened-vps-ea.mq5` (§87) into both main builds while keeping the live magic numbers (`20260858` VPS / `20260860` desktop) so open live positions are not orphaned and existing `KL20260858_*` / `KL20260860_*` GVs remain backward-compatible.

- **Exact parity check (`diff`):** Confirmed only the five `AGENTS.md` intended differences exist between the VPS build and its desktop twin:
  1. Magic number (`20260858` VPS / `20260860` desktop) and header boxes.
  2. Desktop `Alert()` popups in `NotifyAll()`, failed-exit/supersede retries, and failed trend/reversal entries.
  3. Desktop weekly equity reminder (`InpMinProfitTrigger`…`InpSendPush`, `GV_BASE_EQUITY`/`GV_LAST_ALERT_DAY`, `InitEquityAlert()`, `CheckEquityAlert()` gated once per H4 bar in `OnTick()`).
  4. VPS-only Telegram stack (`InpTelegramToken`, `InpTelegramChatId`, `InpTelegramTimeoutMs`, `InpTelegramBackoffMin`, `TG_FILE`, `UrlEncode()`, `StripLeadingBOM()`, `LoadTelegramConfig()`, `Telegram()`, startup message in `OnInit()`).
  5. Timestamps: VPS `PCTime()` uses `NewYorkTime()` / `NthSunday()` (US Eastern EST/EDT from `TimeGMT()`); desktop `PCTime()` uses `TimeLocal()`.
- **Verification:**
  - `mq5check.py`: `ichimoku-h4-m1-vps-ea.mq5` passes **OK**; `ichimoku-h4-m1-mt5pc-ea.mq5` reports only the expected desktop-only stub errors (`ACCOUNT_LOGIN`, `TimeCurrent(dt)`).
  - **MetaEditor64 (local Wine MT5):** both `ichimoku-h4-m1-vps-ea.mq5` (3,765 ms) and `ichimoku-h4-m1-mt5pc-ea.mq5` (3,642 ms) compiled with **0 errors, 0 warnings**.
  - **Deployed to the VPS 2026-12-10 (user instruction):** compiled on the VPS with 0 errors, 0 warnings; terminal restarted with no open positions; EA loaded 06:23 UTC, `Telegram: ON`, startup heartbeat written. Previous files kept on the VPS as `*.bak-20261210-pre-s87`. This replaced the `-archived20261208` build, so §79 and §83 went live with it. `MQL5/Files/telegram.txt` now exists there as the fallback.
  - **Not yet done:** full-year `Model=4` real-tick confirmation, and 2024/pre-2023 XM MT5 runs.

## 89. Key-level stall: one pass of the live EA took 12 minutes (2026-12-11)

**File:** `experiments/experimental-keylevel-stall-fix-vps-ea.mq5` (magic `20260902`), a fork of the §88 VPS build. **Main builds not changed.**

**Why there was no trade on 2026-12-10/11:** the §85 D1 rule and the §86 H4-cloud-gap rule blocked every signal (`investigations/2026-12-11-vps-selloff-no-fire.md`). The VPS journal confirms the §86 part: M15 and M30 sells blocked at gaps of -1.46 to -0.91 ATR(H4), where more than +1.00 is needed. The stall below did not cause the missing trades, but it makes every action late.

**The stall.** XM serves 36 monthly bars of `GOLDm#`; the MN1 Ichimoku needs 52, so it never calculates. In a live EA each `CopyBuffer()` on it blocks for 46.5 s and then fails (error 4806), while `BarsCalculated()` returns -1 at once. Everything in `OnTick()` waits: entries, exits, break-even and trail.

| Build | Evidence | One pass |
|---|---|---|
| §75 build (VPS, 2026-12-02 to 12-10) | deals on exact multiples of 186 s | at least 4 reads = 186 s |
| §88 build (VPS) | heartbeat stuck from 02:41:53 to 02:54:17 UTC; M30 and M15 log lines of one pass 186 s apart | 744 s |
| §88 logic, orders stubbed, local MT5, live feed | timed | **744.084 s** = 16 reads |
| §89, orders stubbed, local MT5, live feed | timed, 6 passes | 103 ms first, then under 1 ms |

- **§75 introduced it; §88 made it worse.** §88's `ResetBarCache()` reads the four MN1 lines again at the start of every pass, and its cache does not remember a failed read, so each later use blocks again.
- **Backtests do not show it:** the Strategy Tester does not wait, so tester results assume an EA that acts every minute.
- **The fix:** `ReadyHandle()` skips a W1/MN1 handle while `BarsCalculated()` is 0 or less (`InpSkipUnreadyKL`, `false` = as §88), and `OnTick()` logs a pass slower than `InpSlowPassWarnSec` (10 s), at most hourly. Those lines never had a value, so the trading rules are the same.
- **The desktop build has the same code** and needs the same fix.

**Rollback (user instruction):** the VPS was returned to `archives/ichimoku-h4-m1-vps-ea-archived20261208.mq5` (the build live until 2026-12-10; restored from `*.bak-20261210-pre-s87`, §88 kept as `*.bak-20261211-s88-revert`). Account flat; EA down 03:33:54 to 03:43:54 UTC. That build has no §85/§86 filters and still stalls about 3 minutes per pass: its first trade (M30 sell, 03:50:10) got its take-profit 187 s after entry.

**Verified:** passes `mq5check.py`; compiled in local MetaEditor (0 errors, 0 warnings); timed as above. **Not done:** strategy-tester run, VPS run.

## 90. Key-level stall fix for the pre-§88 live build (2026-12-11)

**File:** `experiments/experimental-pre88-stall-fix-vps-ea.mq5`, a fork of `archives/ichimoku-h4-m1-vps-ea-archived20261208.mq5` (the build back on the VPS since the §89 rollback). **It keeps the live magic `20260858` on purpose:** it replaces the VPS EA and must manage its positions. Never run it beside another `20260858` EA. Root builds and the archive are not changed.

- **Change:** the §89 fix in this build's `KLLine()`: W1/MN1 lines are skipped while `BarsCalculated()` is 0 or less (`InpSkipUnreadyKL`, `false` = previous behaviour). A pass slower than `InpSlowPassWarnSec` (10 s) is logged. Trading rules unchanged; no §79, §83 or §85–§87.
- **Effect:** the EA decides every minute, not every 3 minutes or more, so live entries, exits and trailing can differ from what this build did before, and come closer to the tester's.
- **Verified:** passes `mq5check.py`; compiled in local MetaEditor and on the VPS (0 errors, 0 warnings); order-stubbed run on the live feed: 6 passes of 0–1 ms, one every minute. Not run in the strategy tester.
- **Deployment (user instruction, 2026-12-11):** swapped in when the account was flat; terminal stopped 04:34:06, EA loaded 04:37:15 UTC, 0 positions. Previous files kept as `*.bak-20261211-pre-s90`.

## 91. Backtests of the stall-fixed builds, H4-cloud filter on and off (2026-12-11)

**What:** MT5 Strategy Tester, XM `GOLDm#`, M1, **1-minute OHLC**, 1:1000, 2025 full year and 2026 to 12-10. §89 with `InpHTFH4CloudGap` true / false, and the pre-§88 build (§90). §89 with the filter on gives the same 2026 $100 result as §87 (+16,215.04, 543 trades), so the stall fix does not change tester results. Real ticks (`Model=4`, 99% quality), filter on, 2026, $100: +15,841, 66.0% worst fall, 540 trades, close to the 1-minute result. The other real-tick runs were cancelled when the user narrowed the work to the volatile period (§92).

| Build | Year | Deposit | Net $ | PF | Worst % fall | % at largest $ fall | Trades |
|---|---|---:|---:|---:|---:|---:|---:|
| Pre-§88 (§90) | 2025 | $100 | +19,385 | 1.66 | 89.72% | 89.72% | 1567 |
| §89, H4-cloud filter on | 2025 | $100 | +13,540 | 2.61 | 92.57% | 27.01% | 912 |
| §89, filter off | 2025 | $100 | +13,556 | 2.55 | 94.31% | 27.02% | 933 |
| Pre-§88 (§90) | 2025 | $219 | +20,986 | 1.56 | 74.44% | 74.44% | 1567 |
| §89, H4-cloud filter on | 2025 | $219 | +16,503 | 2.15 | 92.59% | 92.59% | 912 |
| §89, filter off | 2025 | $219 | +16,036 | 2.07 | 94.32% | 94.32% | 933 |
| Pre-§88 (§90) | 2026 | $100 | +14,949 | 1.59 | 70.93% | 27.47% | 1142 |
| §89, H4-cloud filter on | 2026 | $100 | +16,215 | 2.17 | 66.56% | 31.67% | 543 |
| §89, filter off | 2026 | $100 | +14,497 | 2.19 | 66.76% | 34.13% | 546 |
| Pre-§88 (§90) | 2026 | $219 | +14,739 | 1.95 | 71.07% | 41.54% | 1142 |
| §89, H4-cloud filter on | 2026 | $219 | +16,595 | 2.95 | 66.36% | 32.53% | 543 |
| §89, filter off | 2026 | $219 | +17,299 | 2.95 | 66.29% | 32.54% | 546 |

**Correction to §87–88:** their "Max Eq DD" column is the percentage at the largest *dollar* fall, not the worst percentage fall. The hardened build did **not** cut the 2025 drawdown from 89.7% to 27.0%: its worst fall was 92.6% (closed balance $1,446 on 2025-06-05 to $155 on 2025-08-26).

**$100 started in each month, 2025-01 to 2026-09, run to 2026-12-10** (21 overlapping, not independent, runs):

| | Pre-§88 | §89 filter on | §89 filter off |
|---|---:|---:|---:|
| Lost 80% or more by the end | 6 | 0 | 1 |
| Ended below the deposit | 7 | 1 | 2 |
| Fell 90% or more at some point | 13 | 7 | 7 |
| Median worst % fall | 94.9% | 77.4% | 77.2% |
| Median net | +10,936 | +16,158 | +14,497 |

- **The H4-cloud filter hardly matters** once D1 alignment is required for every tier (3 to 21 trades a year). Kept on.
- **The start date decides the result:** from January 2026 every version made over $14,000; from February to September 2026 §89 with the filter on ended between -$19 and +$816.
- **Deployed (user instruction):** §89 with the filter on and the live magic `20260858`, account flat, terminal stopped 04:45:47, EA loaded 04:48:56 UTC. Compiled on the VPS with 0 errors, 0 warnings. Previous files kept as `*.bak-20261211-pre-s89`.

## 92. Trend-only trading with capped risk, for 1-3 month runs (2026-12-11)

**File:** `experiments/experimental-volatile-gold-vps-ea.mq5` (magic `20260903`), parent §89. Not deployed.

**User's goal:** large gold moves both ways are expected. Trade only while a trend is on and stay out otherwise; runs of 1 to 3 months with withdrawals in between; high profit without huge losses. The quiet years are left out.

**Changes**

| Input | §89 | §92 | Effect |
|---|---:|---:|---|
| `InpTrendADXMin` (new) | - | 25 | D1 ADX(14) of the last closed bar must be at least this, with its DI on the trade's side. Placed after the D1 Ichimoku gate, so it gates reversals too. 0 = off |
| `InpMaxOpenRiskPct` | 0 | 30 | All open trades together risk at most 30% of equity at their broker stops |
| `InpDisasterATRMult` | 8 | 4 | Broker stop twice as near |

The heartbeat file gets a `trend=` line, and a signal blocked by the daily trend is logged once a day.

**This replaces the first §92 version** (commit of the same day: `InpRiskScale` 0.75, 4 ATR stop, no cap). Its check windows had **no July 2026 start**, so "no start fell 60% or more" was wrong: from 1 July, $200 went to $76 (70% fall). Cause: on 17 and 29 July the H4, H1, M30 and M15 tiers all sold within minutes, four trades on one move, and each group lost about 40% of the account. That is why the total is now capped.

**Volatility:** average daily range of XM `GOLDm#` about 1.5% in January to September 2025 (April and May 2.6% and 2.4%), about 2.7% in 2026.

**Method:** MT5 optimizer, 1-minute OHLC, $200, fresh EA state per run, starts every half month from 2025-10-01, lengths 1, 2 and 3 months. At each new month, once flat, everything above the starting balance is withdrawn (`TesterWithdrawal`). Result = withdrawn + left, as a multiple of the start. About 14,000 passes in all.

| Starts Oct 2025 to Nov 2026 | §89 (live) | 0.75 risk | 30% cap | **30% cap + ADX 25 (§92)** |
|---|---:|---:|---:|---:|
| 1 month (28): median | 1.10x | 1.12x | 1.11x | 1.10x |
| 1 month: worst | 0.22x | 0.38x | 0.64x | **0.75x** |
| 1 month: fell 50% or more | 16 | 8 | 1 | **0** |
| 3 months (24): median | 2.31x | 2.00x | 1.67x | 1.97x |
| 3 months: geometric mean | 2.63x | 2.51x | 2.35x | 2.40x |
| 3 months: worst | 0.18x | 0.33x | 0.50x | **0.59x** |
| 3 months: fell 60% or more | 13 | 7 | 0 | **0** |
| One run Oct 2025 to 9 Dec 2026: total / worst fall | 21.7x / 78% | - | 13.1x / 54% | 12.9x / 54% |

Choppy months, 1-month runs: June 2025 0.36x (§89) against no trades (§92); August 2025 0.36x against no trades; July 2026 0.23x against 0.85x.

**Findings**

- **ADX is a plateau, not one lucky value:** 24 to 35 give nearly the same results. 18 and below do nothing.
- **It joins trends late.** On months not used for tuning (February, March, September 2025) it did worse than the cap alone: geometric mean 1.63x against 2.00x, worst 0.56x against 0.83x. March 2025: 1.11x against 1.70x.
- **The cap is a dial:** 25 / 30 / 35 / 40 / 50% move growth and falls up together. From 35% some 3-month runs fall 60%+ again.
- **Also tested as "is the trend on" checks:** rising ADX, 2 to 5 aligned days, D1 tenkan against kijun, D1 kijun slope, D1 future cloud, efficiency ratio, W1 side, no H1 bias. A D1 kijun slope over 10 days was the best of these in the volatile months but did nothing for the 2025 chop. Left out to avoid fitting.
- **Banking:** on §89, withdrawing to the starting balance each month kept the median (2.31x against 2.41x over 3 months) and cut the mean (5.69x against 7.46x), since fewer gains compound. Banking at 1.5x raised the poorer quarter of 3-month runs from 1.29x to 1.58x.
- **Daily equity cut-offs, weekly loss limits and drawdown risk cuts** mostly lowered results. **D1 rule off** lost money in August to December 2026. **Stops of 3.5 ATR or tighter** did worse there too.
- **Re-entry lock kept.** It can last for months (buys blocked from 24 August 2026 until a W1 close above 4680.74 in a full-year test), but removing it or letting it expire within 30 days lowered results.

**Checked:** `mq5check.py` OK; compiled locally, 0 errors, 0 warnings; MT5 tester runs equal the tuning harness to the cent; real ticks below. Not run live. **Limits:** overlapping windows, about a year of one instrument, gains concentrated in October 2025 and January, June and November 2026; gaps can pass a stop.

**Real ticks** (`Model=4`, $217 at the start of each period, no withdrawals; 1-minute OHLC result in brackets):

| Period (2026) | §89: net | §89: worst fall | §92: net | §92: worst fall |
|---|---:|---:|---:|---:|
| May to July | +310.67 (+315.92) | 55.8% | +206.83 (+210.11) | 34.9% |
| July to September | -177.39 (-176.37) | 88.8% | -29.36 (-30.52) | 33.3% |
| October to 9 December | +223.08 (+270.95) | 69.2% | +225.51 (+221.93) | 42.0% |

The pass mark for July to September, set before the run: a loss of about $30, a worst fall under 50% and far better than §89. It passed.

**Review points on §88-89 checked the same day (Neon), none implemented:** reading key lines before the cache reset in `DetectBrokerTP()`, the late-candle lock date and the unneeded ATR read in `KLReleaseLock()` are real but changed no trade in 2025 or 2026. A stored profit-floor lock is restored even with the floor switched off. Reversals before the D1 gate did better in 10 of 21 start months; D1 off in 7 of 21.

## 93. Do PO3 levels turn gold? A test against shifted grids (2026-12-11)

**Question (user):** price tends to trade to the larger PO3 levels and reverse, as in the sell-off of 10-11 December to 3645 (5 x 729).

**Method:** XM `GOLDm#` M5 bars, 2023-01-03 to 2026-12-10. Levels as in `po3-levels.mq5`: multiples of 27, 81, 243 and 729 whole dollars. A touch counts when price comes from at least the target distance away; it is a reversal if price then moves the target distance back before the same distance through. The comparison is every other grid of the same spacing, shifted (26, 80, 242 and 242 shifts). Script: `utilities/po3-test/po3_levels_test.c`.

| Grid | Target 1 x daily range, 2023 on: PO3 | Other grids | Others as good or better | Since Oct 2025: PO3 | Other grids | Others as good or better |
|---|---:|---:|---:|---:|---:|---:|
| 27 | 44.5% of 966 | 44.7% | 58% | 44.0% of 582 | 44.5% | 96% |
| 81 | 45.5% of 332 | 44.6% | 35% | 45.7% of 199 | 44.4% | 14% |
| 243 | 50.4% of 125 | 44.5% | 5% | 48.6% of 70 | 44.3% | 20% |
| 729 | 45.9% of 37 | 44.0% | 39% | 48.1% of 27 | 43.7% | 28% |

- **No reliable edge.** Price reversed at PO3 levels about as often as at shifted grids, also at 0.25 and 0.5 of the daily range. The 243 grid is the only hint; with about 40 comparisons, one or two this good are expected by chance.
- **729 has too few touches to judge** (four or five levels in the price range).
- Swing highs and lows were not clearly closer to PO3 levels either (the best case again 243: 3% of shifted grids as close in 435 swings since 2023, but 24% since October 2025).
- The 11 December reaction at 3645 is not in the data. Nothing was added to any EA.

## 94. PO3 levels as take-profit targets on the §92 build (2026-12-11)

**Question (user):** use PO3 levels as TP levels. Tested in the §92 tuning harness (1-minute OHLC, $200, monthly banking, the §92 windows). The target is the next multiple of the grid at least 1 x ATR(tier) beyond entry, used instead of the §75 key lines ("only") or together with them, whichever is nearer ("+ current"). The re-entry lock releases on a D1 close beyond the level. Control: the same grid shifted by 1/9 to 8/9 of its spacing.

| Target | 1 month: geo mean / worst | 3 months: geo mean / median / worst | One run Oct 2025 to 9 Dec 2026: total / worst fall |
|---|---:|---:|---:|
| **Current §75 key lines** | **1.37x / 0.75x** | **2.40x / 1.97x / 0.59x** | **12.9x / 54%** |
| No target | 1.30x / 0.66x | 1.94x / 1.55x / 0.52x | 11.5x / 62% |
| PO3 27 only | 1.16x / 0.75x | 1.44x / 1.18x / 0.67x | 3.9x / 51% |
| PO3 81 only | 1.15x / 0.65x | 1.40x / 1.41x / 0.52x | 4.1x / 54% |
| PO3 243 only | 1.26x / 0.65x | 1.75x / 1.46x / 0.52x | 9.0x / 62% |
| PO3 729 only | 1.29x / 0.65x | 1.83x / 1.55x / 0.52x | 11.0x / 62% |
| PO3 243 + current | 1.33x / 0.65x | 2.13x / 1.78x / 0.59x | 10.0x / 54% |
| PO3 729 + current | 1.35x / 0.65x | 2.21x / 1.97x / 0.59x | 12.1x / 54% |
| Shifted 243 grids only (range of 8) | 1.17-1.29x | 1.52-1.92x | 5.8-9.5x |
| Shifted 729 grids only (range of 8) | 1.22-1.31x | 1.61-2.05x | 7.1-11.4x |

- **No PO3 target beat the current key lines**, with or without the lock, with an H4 release, or with a $5 buffer in front of the level. Small grids are much worse: they cut the long runs that make the profit.
- **PO3 is inside the range of the shifted grids** (243 near the top of it), so there is little sign that the PO3 number itself matters.
- Not added to any EA.

## 95. PO3 discount, equilibrium and premium: tested on 16 years of gold (2026-12-11)

**Question (user):** Hopiplaka's dealing-range theory. Between two 729 levels, two 81 levels mark the equilibrium: discount below, premium above. Price in one zone goes to equilibrium, may retest the zone it came from, then crosses to the other side or turns back.

**Reading used:** the two 81 multiples around the midpoint, 4 x 81 = 324 and 5 x 81 = 405, so discount 0-324, equilibrium 324-405, premium 405-729. The same split (middle ninth) is applied to the 27, 81 and 243 ranges. The 1/3 line is tested as well, for the reading in thirds.

**Method:** HistData XAUUSD M1, 2010-01-03 to 2026-11-13 (5.9 million bars). Each claim is a race between two prices the same distance away, so no effect gives 50% (66.7% for the retest). Control: the same grid shifted by 4/81 to 77/81 of its spacing, which keeps gold's trend in the comparison. A random-walk series gave the expected values. Script: `utilities/po3-test/po3_zones_test.c`.

PO3 result / shifted grids, 2010-2026 (events at PO3 in the header):

| Claim | 27 (7,000-15,000) | 81 (840-1,760) | 243 (110-210) |
|---|---:|---:|---:|
| In discount or premium (a quarter in, coming from the midpoint): back to the midpoint before the boundary | 48.2 / 47.7% | 46.7 / 48.5% | 41.5 / 47.5% |
| Same, only with the D1 trend (close against its 50-day average) | 48.8 / 48.2% | 47.6 / 49.7% | 50.6 / 50.7% |
| From the boundary, a quarter in: on to the midpoint first | 52.1 / 52.3% | 51.9 / 51.7% | 54.2 / 52.8% |
| At the midpoint: crosses to the far boundary first | 52.2 / 51.6% | 53.8 / 52.0% | 56.0 / 52.1% |
| At the midpoint: retests the zone it came from first (no effect = 66.7%) | 64.3 / 64.4% | 63.5 / 64.5% | 59.5 / 63.9% |
| Equilibrium edge turns price | 47.2 / 47.4% | 48.0 / 48.3% | 46.5 / 46.6% |
| Leaving equilibrium on the far side, price runs on | 53.0 / 52.8% | 49.0 / 52.1% | 56.0 / 54.1% |
| 1/3 line turns price | 47.0 / 47.5% | 48.1 / 48.6% | 48.3 / 47.2% |
| Boundary turns price back to the midpoint | 48.7 / 48.3% | 48.1 / 47.8% | 53.4 / 47.3% |

- **The zones describe the path but do not predict it.** Price does go to equilibrium, retest and then choose a side, as the theory says, but as often on grids placed anywhere else, and close to the rate of a random walk.
- **Buying discount and selling premium has no edge**, with or without the D1 trend: under 50% on 27 and 81 before spread, about 50% with the trend on 243. Against the trend on 243 since 2023 it won 26.7% of 75 (shifted 43.6%).
- **The retest is real but ordinary:** about 64% of the time price returns to the zone it came from before reaching the far boundary, slightly less than a random walk.
- **The 243 boundary is the only hint, again (§93):** since 2023, 53.9% of 89 against 45.2%. It failed in 2010-22 (51.9% of 27 against 54.2%), and with over 100 comparisons a few this good are expected by chance.
- **729 cannot be judged:** 13 to 27 events in 16 years.
- Limits: HistData spot bid, not the XM feed; a few dollars of difference matters on the 27 grid. One reading of the theory; time-of-day, sweep and Ichimoku confirmation were not tested. Not run in MT5. Nothing was added to any EA.

## 96. Do gold consolidations last a kihon suchi number of bars? (2026-12-22)

**Verdict: no kihon pattern found on any timeframe.** H1, M30, M15, M5 and M1: no pattern. D1 and H4: can't tell, because they hold too few consolidations to rule out a lift of 1.25. Ranges with a kihon length did not break out further either.

**Question (user):** when gold consolidates, from the Chikou closing inside or past price until the next proper breakout, does the number of bars land near a kihon number more often than chance, on D1 down to M1?

**Definitions and method** (fixed before any gold result, `investigations/consolidation-kihon/SPECS.md`): the count starts at the first close where the Chikou no longer clears the candle 26 bars back. It ends at the first bar where the EA's alignment holds on that timeframe and the close is outside the whole range. "Near" is within 1 bar. The kihon contrast compares lengths near a number with lengths 2-5 bars away, and **lift** is gold's contrast against 1,000 mirrored gold series (500 on M1) put through the same count: each bar is flipped or not at random, which keeps bar sizes, busy hours and drift. 1.00 = chance. Script: `utilities/kihon-consolidation/study.py`.

**Why not shifted number sets, as in §67:** the Chikou and the cloud look back 26 bars, so breakouts bunch near bar 26 on pure noise. On a random walk of 8 million bars the kihon numbers beat 1,000 of 1,000 shifted sets (42.7% of lengths against 26.8%). Shifted sets are biased in favour of kihon for this kind of count. Against mirrored series, 5.2% of 400 random series gave a false alarm at p < 0.05, as they should.

HistData XAUUSD M1, 2009-03-16 to 2026-11-13:

| TF | Consolidations | Lift | p | Holm p | Lift before / from 2018 | Smallest lift the test could find | Verdict |
|---|---:|---:|---:|---:|---:|---:|---|
| D1 | 97 | 1.232 | 0.082 | 0.492 | 1.079 / 1.394 | 1.61 | Can't tell |
| H4 | 690 | 0.950 | 0.746 | 1.000 | 1.022 / 0.875 | 1.26 | Can't tell |
| H1 | 2,360 | 0.989 | 0.624 | 1.000 | 0.980 / 0.998 | 1.12 | No pattern |
| M30 | 4,944 | 0.963 | 0.923 | 1.000 | 0.965 / 0.961 | 1.08 | No pattern |
| M15 | 9,978 | 0.976 | 0.905 | 1.000 | 0.966 / 0.987 | 1.06 | No pattern |
| M5 | 31,214 | 1.002 | 0.406 | 1.000 | 1.016 / 0.989 | 1.03 | No pattern |
| M1 | 164,082 | 1.009 | 0.038 | 0.265 | 1.017 / 1.001 | 1.02 | No pattern |

- **D1 leans the kihon way but proves nothing:** 30 lengths near a number against 63 beside one. The lean shrinks to 1.10 (p 0.256) with settings 10/30/60 and is gone, 0.94, with 7/22/44.
- **H4 is a near miss on the rule, not a hint of a pattern.** Its lift is under 1. "Could find" is judged at the strictest corrected level (1.26, limit 1.25); at plain p < 0.05 it is 1.19 and H4 would read "no pattern".
- **Single numbers:** of 74 tests, one passed the correction within its timeframe: 65 on H4 (10 lengths near it, 4 beside it, p 0.005, q 0.03). Over all 74 tests it does not hold (q 0.37), and it fades with the other settings (p 0.33 and 0.16). No other timeframe shows it.
- **Non-kihon numbers:** in the scan of lengths 2 to 110 only M1 passed the limit: length 6 is 5% more common than expected and length 2 is 3% less common. Real perhaps, but too small to use.
- **What does differ from chance is smooth:** gold's ranges last longer than the mirrored ones (M1 median 11 bars against 9; H1 16 against 13), with no bumps at kihon numbers. The peak at 26 is there on M1 and M5, and about as high in the mirrored series.
- **Sensitivity:** ending on alignment alone, counting the breakout bar, or counting from the trend's high or low changes no verdict. The largest readings are M5 1.021 (p 0.016, alignment alone) and M1 1.014 (p 0.004, breakout bar counted), far below the 1.10 that would matter.

**Follow-through:** breakouts after kihon-length ranges against those after lengths 2-5 bars away.

| TF | n kihon / near | Move after 26 bars, difference in ATR | p | +1 ATR before -1 ATR, kihon / near |
|---|---:|---:|---:|---:|
| D1 | 30 / 48 | -0.100 | 0.925 | 53.3 / 50.0% |
| H4 | 164 / 372 | -0.176 | 0.666 | 49.1 / 54.9% |
| H1 | 606 / 1,299 | -0.011 | 0.964 | 53.3 / 54.1% |
| M30 | 1,199 / 2,684 | +0.038 | 0.830 | 50.1 / 48.9% |
| M15 | 2,349 / 5,253 | +0.009 | 0.943 | 48.0 / 49.0% |
| M5 | 7,450 / 16,064 | -0.077 | 0.292 | 48.3 / 48.3% |
| M1 | 39,935 / 85,191 | +0.042 | 0.189 | 47.8 / 47.9% |

- **No difference in the move or in the 1 ATR race.** On M1 the trend after a kihon length lasts 0.32 bars longer (p 0.002), but the mirrored series give 0.31: it comes from the look-back, not from gold.

**Limits:** HistData spot bid, not the XM feed; fewer M1 bars a day in February-July 2023. The timeframes share one price history, so their agreement is not independent proof. One definition of a consolidation and one market; taito suchi, spreads and trading rules were not tested. This does not retest §67, which counts closes in the cloud across nine markets, but its placebo method deserves a check with mirrored series. Not run in MT5. Nothing was added to any EA. All tables and charts: `utilities/kihon-consolidation/results/2026-12-22/`.

## 97. Gold consolidations and trends against kihon suchi, with confirmed breakouts (2026-12-22)

**Verdict: neither phase lasts a kihon number of bars more often than chance, on any timeframe.** Consolidation: no pattern on H1, M30, M15, M5 and M1; can't tell on D1 and H4 (too few). Trend: no pattern on H4, H1, M30, M15 and M5; can't tell on D1; on M1 a significant but useless 1% that comes from the indicator's own look-back. Breakouts at kihon counts were not confirmed more often and did not run further.

**Question (user):** when gold consolidates, from the Chikou closing back into price until price and Chikou break out of the kumo and the other lines and keep going, is the number of bars near a kihon number more often than chance, D1 down to M1? And does the trend that follows, until the Chikou is back in price, last a kihon number too?

**What changed from §96:** a breakout is now EA alignment confirmed by the 9th candle (Chikou still clear, candle 9 closed further than candle 1). It no longer has to close outside the range, and trend length is tested as well. §96 stands as the answer for its own rule. Because the same gold data had been studied there, this run is not a fully blind test, although its rules were fixed and its checks committed before its first gold result (`investigations/consolidation-kihon/SPECS.md`).

**Method:** as in §96. "Near" is within 1 bar. The contrast compares lengths near a number with lengths 2-5 bars away. **Lift** is gold's contrast against 1,000 mirrored gold series (500 on M1) put through the same count: 1.00 = chance. Trend lengths cover every breakout attempt, failed ones too, because a confirmed trend is at least 9 bars by definition. Script: `utilities/kihon-consolidation/study.py`.

**Checks before gold:** a random walk of 8 million bars gave the figures in the spec: trends end on bar 26 twice as often as on bar 25 (8.5% against 4.4%) with no pattern in the data. The kihon numbers "beat" 995 of 1,000 shifted number sets for consolidations and all 1,000 for trends on that noise, so shifted sets, the control used in §67, are biased in favour of kihon for this kind of count. Against mirrored series, false alarms were 3.8% and 4.2% of 400 random series at p < 0.05.

HistData XAUUSD M1, 2009-03-16 to 2026-11-13. "Smallest lift" is what the test finds 80% of the time at the strictest corrected level.

**Consolidation length**

| TF | Lengths | Near / beside a number | Lift | p | Holm p | Lift before / from 2018 | Lift 10/30/60 | Lift 7/22/44 | Smallest lift the test could find | Verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| D1 | 61 | 20 / 39 | 1.223 | 0.131 | 0.916 | 1.307 / 1.105 | 1.123 | 1.046 | 1.74 | Can't tell |
| H4 | 408 | 116 / 315 | 0.966 | 0.654 | 1.000 | 0.944 / 0.987 | 1.010 | 0.904 | 1.28 | Can't tell |
| H1 | 1,557 | 475 / 1,167 | 1.038 | 0.184 | 1.000 | 1.043 / 1.034 | 1.034 | 0.887 | 1.14 | No pattern |
| M30 | 3,040 | 843 / 2,344 | 0.950 | 0.950 | 1.000 | 0.969 / 0.930 | 1.018 | 1.013 | 1.10 | No pattern |
| M15 | 6,077 | 1,701 / 4,637 | 0.966 | 0.952 | 1.000 | 0.953 / 0.979 | 1.007 | 0.997 | 1.07 | No pattern |
| M5 | 18,425 | 5,325 / 13,803 | 1.002 | 0.435 | 1.000 | 0.996 / 1.009 | 0.987 | 1.017 | 1.04 | No pattern |
| M1 | 92,091 | 27,036 / 69,911 | 1.005 | 0.204 | 1.000 | 1.009 / 1.001 | 0.999 | 1.007 | 1.02 | No pattern |

**Trend length (every attempt)**

| TF | Lengths | Near / beside a number | Lift | p | Holm p | Lift before / from 2018 | Lift 10/30/60 | Lift 7/22/44 | Smallest lift the test could find | Verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| D1 | 162 | 35 / 116 | 0.834 | 0.886 | 0.886 | 1.067 / 0.584 | 1.059 | 0.804 | 1.53 | Can't tell |
| H4 | 1,109 | 295 / 673 | 1.061 | 0.136 | 0.408 | 1.041 / 1.080 | 1.053 | 1.069 | 1.19 | No pattern |
| H1 | 4,303 | 1,140 / 2,590 | 1.037 | 0.094 | 0.376 | 1.002 / 1.075 | 0.977 | 0.948 | 1.09 | No pattern |
| M30 | 9,045 | 2,264 / 5,430 | 1.005 | 0.414 | 0.827 | 0.994 / 1.016 | 0.980 | 0.964 | 1.07 | No pattern |
| M15 | 18,303 | 4,532 / 10,822 | 1.030 | 0.021 | 0.126 | 1.023 / 1.037 | 0.994 | 1.003 | 1.05 | No pattern |
| M5 | 56,838 | 13,723 / 34,048 | 1.016 | 0.027 | 0.135 | 1.030 / 1.001 | 0.986 | 0.983 | 1.03 | No pattern |
| M1 | 277,662 | 68,259 / 169,937 | 1.010 | 0.002 | 0.014 | 1.015 / 1.005 | 0.989 | 0.991 | 1.01 | No practical pattern |

- **D1 consolidations lean the kihon way again (1.22) and again prove nothing:** 20 lengths near a number, 39 beside one, p 0.131. D1 trends lean the other way (0.83).
- **H4 consolidation is a near miss on the rule, not a hint:** its lift is under 1. It could detect 1.28 at the strictest corrected level (limit 1.25) and 1.21 at plain p < 0.05, where it would read "no pattern".
- **The M1 trend result is the look-back, not kihon.** With the Kijun at 30 or 22 the lift falls to 0.989 and 0.991 (M5, not significant after correction, does the same: 0.986 and 0.983; M15, mostly the number 17, falls to 0.994 and 1.003). The excess sits at 26 with 9/26/52, at 30 with 10/30/60 and at 22 with 7/22/44: gold's own bump at the Kijun setting is slightly higher than the mirrored one. Neither 22 nor 30 is a kihon number, and 26 loses its excess once the setting moves. (Looked at after the results: `after-the-run-check.md`.)
- **One variant looked better and fails the same way:** if the breakout must also close outside the range, trend lifts are 1.05 to 1.09 from H1 down (M5 1.077, p 0.001). That is still under 1.10, and with the other settings it drops to 0.92-0.96 on M30 to M1 because that bump moves too.
- **Single numbers:** no number passed for consolidations. For trends 17 (M15, M1), 26 (M5, M1), 76 (M5) and 83 (M1) passed within their timeframe, with lifts of 1.02 to 1.19. None is significant with either of the other settings.
- **Non-kihon lengths:** the scan of 2 to 110 flagged a consolidation length of 44 on M5 (227, 27% more than expected) and a trend length of 95 on M5 (11 cases). A trend length of 87 on M1 was rarer than expected. All three are isolated on one timeframe, so nothing to use.
- **What does differ from chance is smooth:** on every judged timeframe gold's consolidations last a little longer than the mirrored ones (M1 median 31 bars against 27), and from M15 down long trends are rarer.
- **The other variants** (confirmation at candle 17 or 26 or none, breakout bar counted, count from the trend's extreme) reached at most 1.16, on D1 with p 0.284. None changes the picture.

**Do breakouts at kihon times work better?** Counted in bars since the consolidation started, against attempts 2-5 bars away. The move is from candle 9 over the next 26 bars.

| TF | Attempts, kihon / near | Confirmed, kihon / near | Difference | p | Breakouts, kihon / near | Move after candle 9, difference in ATR | p |
|---|---:|---:|---:|---:|---:|---:|---:|
| D1 | 58 / 83 | 34.5 / 36.1% | -2.4 pts | 0.859 | 20 / 30 | +1.951 | 0.195 |
| H4 | 334 / 618 | 34.7 / 38.3% | -3.8 pts | 0.258 | 116 / 237 | -0.604 | 0.235 |
| H1 | 1,267 / 2,407 | 37.5 / 36.1% | +0.9 pts | 0.589 | 475 / 869 | -0.115 | 0.628 |
| M30 | 2,581 / 5,101 | 32.7 / 34.3% | -1.9 pts | 0.110 | 843 / 1,751 | -0.098 | 0.596 |
| M15 | 5,143 / 10,209 | 33.1 / 34.3% | -1.4 pts | 0.081 | 1,701 / 3,497 | -0.132 | 0.307 |
| M5 | 16,246 / 31,818 | 32.8 / 32.8% | -0.3 pts | 0.465 | 5,325 / 10,424 | +0.021 | 0.769 |
| M1 | 80,363 / 156,395 | 33.6 / 33.5% | -0.2 pts | 0.373 | 27,036 / 52,377 | -0.026 | 0.473 |

- **No.** From D1 to M1 no difference is significant, and the confirmation rate at kihon counts is lower on six of the seven timeframes.

**Limits:** HistData spot bid, not the XM feed; fewer M1 bars in 2023. The timeframes share one price history, so their agreement is not independent proof. On M5 and M1 a lift of about 1.01 can also come from ordinary momentum between bars. One market and one definition; taito suchi, spreads and trading rules were not tested. This does not retest §67. Not run in MT5. Nothing was added to any EA. All tables and charts: `utilities/kihon-consolidation/results/2026-12-22-confirmed/`.

## 98. Close alerts: stop losses reported, dollar result on every close (2026-12-23)

**File:** `experiments/experimental-keylevel-stall-fix-vps-ea.mq5` (§89, the source of the build live on the VPS). **Not on the VPS yet. Main builds and §92 not changed.** They have the same gap.

**Problem (user):** no Telegram message when a stop loss is hit.

**Cause:** the broker closes a trade at its stop loss, so the EA only finds out afterwards. The one function that looked for such closes, `DetectBrokerTP()`, returned without a message unless the reason was a take profit. Stop losses (break-even and trailed stops too), margin stop-outs, closes by hand and every reversal closed by the broker were never sent. Telegram itself was not at fault, and the push notification was missing as well.

**Change**

- The EA keeps a list of its open positions. At the end of each once-a-minute pass, a position that has gone without an alert is looked up in the history and reported with the reason and price: `Close GOLDm# Long M15 (stop loss hit @ 4280.10) | P/L -$12.49`.
- **Every close alert now ends with the dollar result:** kumo touch, rejection, key level, superseded, Friday flat, profit floor and reversals as well. It is the net of profit, swap, commission and fees over the whole trade.
- After its own close the EA waits up to 0.5 s for the deal to reach the history. If it is later than that, the alert says `P/L to follow` and a second one brings the amount.
- Trading rules unchanged: the key-level hold and re-entry lock after a take profit work as before. The start message now names §98, so it shows which build is running.

**Limits:** the alert comes at the next M1 bar, up to about a minute after the stop is hit. A trade that closes while the EA is not running is not reported.

**Verified:** passes `mq5check.py` (the stub gained the deal fields used here); the EA's own functions were run in a C++ harness with a mocked account: stop loss, take profit, stop-out, by hand, partial close, late or missing deal, two stops in one pass, no doubles. **Not done:** MetaEditor compile, strategy tester, VPS run.
