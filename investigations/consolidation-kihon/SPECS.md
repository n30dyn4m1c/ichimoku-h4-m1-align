# SPECS: Do Gold consolidations last a kihon suchi number of bars?

Location in the repo: `investigations/consolidation-kihon/SPECS.md`. It does not replace the root `TODO.md` or anything in `research-paper/`.

## Goal
Measure how many bars Gold (XAUUSD) spends in consolidation, from the Chikou Span losing its clearance to the next proper breakout, on D1 down to M1. Then say whether those lengths gather near kihon suchi numbers more than they would by chance.

## Why
Neo has studied kihon suchi for breakouts and trend length. This turns the same time theory on the non-trend. He wants an honest answer, and "it is random" is as useful as "there is a pattern". What matters most, in order: a correct count, a fair comparison with chance, a plain verdict. This is research only and changes no EA.

## Current state
- Existing repo: MQL5 EAs plus Python research tools. `AGENTS.md` holds the house rules.
- **Reuse, don't rewrite:**
  - `utilities/vps-sim/download.py`: HistData M1 downloader. `--from-year 2009 --out XAUUSD-long` gives the long file. On 2026-12-23, 2009 (from 15 March), 2010, 2025 and November 2026 (to the 13th) all downloaded from a cloud sandbox.
  - `utilities/vps-sim/vpssim.py`: `load("XAUUSD-long")` converts New York time to broker server time. `ichi(df)` returns `align` (+1 / -1 / 0), the family's `CheckAlign`: price and Chikou both clear of Tenkan, Kijun, cloud and candle. `build()` shows the resampling to copy (`origin="start_day"`).
- **Read first:**
  - `ICHIMOKU-THEORIES.md` §2 and §7: the canonical number list and the evidence so far.
  - `experiments/EXPERIMENTAL-NOTES.md` §67 and §68: the closest earlier work. It counted closes in or behind the *cloud*, and tested trade results. D1 looked good, H4 and H1 did not. Here the clock is the *Chikou*, and the lengths themselves are tested.
  - §93 and §95: the reporting style to match.

### Known trap: Ichimoku makes its own peaks
Checked on a simulated random walk of 8 million bars before this spec was written, with the definitions below:

| Random data, no pattern in it | Result |
|---|---|
| Median / 90th percentile length | 9 / 33 bars |
| Chance of a breakout on bar 17 / bar 26 | 5.4% / 7.4% |
| Same with settings 10/30/60, bar 26 / bar 30 | 5.3% / 6.5% (the rise moves to 30) |
| Lengths within ±1 of a kihon number, against §67-style shifted number sets | 40% against 26%; kihon "beats" all 1,000 sets |

Chikou and the cloud look back 26 bars, so breakouts rise at about bar 26 on pure noise. A peak at 26 is therefore not evidence, and shifted number sets are not a valid control for this count. The control has to be random price data put through the same pipeline.

## Definitions (fixed before looking at gold results)
All on closed bars, settings 9/26/52, each timeframe on its own bars.

- **Trend:** the direction of the last proper breakout. The first `align` bar in the data starts the first trend.
- **Consolidation starts** at the first close in a trend where the Chikou is no longer clear of the price candle 26 bars back. In an uptrend that is `close[t] <= high[t-26]`; in a downtrend `close[t] >= low[t-26]`. Record whether it closed *inside* that candle or *past* it.
- **Range:** the highest high and lowest low from the start bar to the bar before the one being checked.
- **Proper breakout (the end):** the first bar where `align` is +1 and the close is above the range high (bull run), or `align` is -1 and the close is below the range low (selloff). If Chikou clears for a while without this, the same consolidation continues.
- **Length:** the number of bars from the start bar up to, not including, the breakout bar.
- **Edge cases:** if the start bar is itself aligned the other way, it is a direct reversal of length 0; count these separately. Drop a consolidation still open at the end of the data.
- **Kihon numbers:** 9, 17, 26, 33, 42, 51, 65, 76, 83, 97, 101, 129, 172, 200, 226, 257, 676. "Close to" means ±1 bar. Also report ±0 and ±2.
- **Timeframes judged:** D1, H4, H1, M30, M15, M5, M1. W1 and MN are shown for interest only, because they hold too few consolidations.

## Test method
**1. The comparison with chance (main control).** Build mirrored gold series for each timeframe:
- Write each bar's open, high, low and close as log distances from the previous close.
- With probability 1/2, mirror the bar around the average log return per bar (high and low swap). Then chain the bars back together.
- This keeps gold's bar sizes, busy hours, volatility clusters and average drift, and removes any directional pattern.
- Run the same pipeline on 1,000 mirrored series per timeframe (at least 500 on M1). Fix the random seed.

**2. Main statistic: kihon contrast.** For kihon numbers up to 257, W is the count of lengths within ±1. B is the count of lengths 2 to 5 bars either side, leaving out any bar inside another number's ±1 window. Contrast = sum of W / (sum of W + sum of B). **Lift** = gold's contrast / the mean contrast of the mirrored series. The p-value is gold's rank among the mirrored series. Because it compares neighbours, it isn't fooled when gold's ranges are simply longer or shorter overall.

**3. Also report:**
- Raw share within ±1 (lengths of 8 or more), gold against mirrored.
- Each number on its own: lift and p-value, corrected for the number of tests (Benjamini-Hochberg, 10%).
- A scan of every length from 2 to 110: where does gold stand out from the mirrored series, and are those places kihon numbers? This is how a non-kihon pattern would show up.

**4. Checks on the test itself, before running gold:**
- *Random walk:* the pipeline reproduces the table above, approximately.
- *False alarms:* on 200 or more mirrored or random series treated as if they were gold, about 5% come out at p < 0.05.
- *Planted pattern:* move a share of nearby lengths onto kihon numbers and find the smallest lift detected 80% of the time, per timeframe. A quick trial suggested about 1.5 on D1, 1.2 to 1.25 on H4, and under 1.12 from H1 down.

**5. Stability:** split at 2018-01-01 and repeat in both halves. Repeat the full period with settings 10/30/60 and 7/22/44, keeping the kihon list the same.

**6. Sensitivity, only these three:** breakout by `align` alone; length including the breakout bar; length counted from the previous trend's extreme (its highest high or lowest low), as Hosoda counts from pivots.

**7. Breakout follow-through.** Do kihon-length ranges break out further? Compare breakouts after kihon lengths with those after lengths 2 to 5 bars away:
- Main measure: move in the breakout direction after 26 bars, in ATR(14) at the breakout.
- Also: how often price gains 1 ATR before losing 1 ATR, and how many bars pass until the Chikou next loses clearance (trend length).
- Judge the difference by shuffling the kihon label within each number's neighbourhood. No spread or trading rules.

## Verdict rules (fixed now, so results can't move them)
Per timeframe, using Holm correction across the seven:

| Verdict | Needs |
|---|---|
| **Pattern** | corrected p < 0.05, lift of 1.10 or more, and lift above 1 in both halves |
| **No pattern** | not "Pattern", and the test could have detected a lift of 1.25 |
| **Can't tell** | not "Pattern", and the sample was too small to detect 1.25 (likely on D1) |

A significant p-value with a lift under 1.10 is "no practical pattern"; M1 has enough data to make trivial differences significant. If a "Pattern" disappears with the other settings, say so beside the verdict. Timeframes share the same price history, so agreement between them is not independent proof.

## Constraints
- No `.mq5` file changes, and nothing in `archives/`. `master` deploys to a VPS trading real money.
- Never commit market data. `utilities/vps-sim/data/` is already ignored by git.
- Python with numpy, pandas, numba and requests, already in use. matplotlib is allowed for charts. Compile the event loop with numba, because M1 is about 6 million bars times 500 or more series.
- Results describe HistData spot bid prices, not the XM feed. Say so.

## Scope
**In:** one study script, results tables, charts, notes §96, and one short bullet in `ICHIMOKU-THEORIES.md` §7.
**Out:** a new EA or EA filter, Pine or MT5 visuals, other markets, trading profitability, taito suchi, other consolidation definitions, tuning the definitions after seeing gold, and edits to §67.

## Definition of done
- [ ] `utilities/kihon-consolidation/study.py` runs start to finish from the documented commands
- [ ] `python3 utilities/kihon-consolidation/study.py selftest` passes: hand-made series with known lengths (long, short, direct reversal, false Chikou clearance, still open at the end), no look-ahead, and the three checks in Test method 4
- [ ] 10 gold consolidations (at least 2 on H4 and 2 on D1) printed with start, end, length and direction, and re-counted from the raw bars by separate code
- [ ] `utilities/kihon-consolidation/results/<date>/README.md` has every table asked for above, with event counts beside every percentage
- [ ] One chart per judged timeframe: gold's lengths against the mirrored average and 95% band, with kihon numbers marked. Each PNG opened and checked by eye
- [ ] Notes §96 (or the next free number) appended in the house style: question, method, table, plain verdict, limits
- [ ] The verdict for each timeframe follows the table above
- [ ] Pull request open, not merged; `git diff --name-only origin/master...HEAD` shows no `.mq5` file and no market data

## How to verify
- Setup: `pip install -r utilities/vps-sim/requirements.txt matplotlib`
- Data: `python3 utilities/vps-sim/download.py --from-year 2009 --out XAUUSD-long`
- Tests: `python3 utilities/kihon-consolidation/study.py selftest`
- Full run: `python3 utilities/kihon-consolidation/study.py run`

## Assumptions
- "Chikou inside or past price" means against the candle 26 bars back, not the lines or cloud there (chosen by Neo).
- A proper breakout needs EA alignment on that same timeframe and a close outside the range (chosen by Neo). Higher timeframes are not checked.
- Bars are counted as they appear on the chart; weekends and daily breaks don't add bars.
