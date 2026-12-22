# SPECS: Do Gold consolidations last a kihon suchi number of bars?

Location in the repo: `investigations/consolidation-kihon/SPECS.md`. It does not replace the root `TODO.md` or anything in `research-paper/`.

## Goal
Gold (XAUUSD) alternates between consolidation and trend. Measure how many bars each phase lasts, on D1 down to M1, and say whether those lengths gather near kihon suchi numbers more than they would by chance. Consolidation is the main question. Trend length is the second, because a breakout is expected to run for a kihon number of candles too.

## Why
Neo has studied kihon suchi for breakouts and trend length. This turns the same time theory on the non-trend, using one clock for both phases. He wants an honest answer, and "it is random" is as useful as "there is a pattern". What matters most, in order: a correct count, a fair comparison with chance, a plain verdict. This is research only and changes no EA.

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

| Random data, no pattern in it | Consolidation | Trend |
|---|---|---|
| Median / 90th percentile length | 27 / 69 bars | 9 / 40 bars |
| Chance of ending on bar 17 / 25 / 26 | 2.2% / 3.6% / 4.1% | 4.1% / 4.2% / **8.5%** |
| Same with settings 10/30/60, bar 26 / 29 / 30 | 2.7% / 3.5% / 3.9% | 3.1% / 3.9% / **7.7%** |
| Lengths within ±1 of a kihon number, against §67-style shifted number sets | 35% against 27%; beats 99.7% of 1,000 sets | 40% against 26%; beats all 1,000 |

Trend here counts every breakout attempt. About 36% of attempts were confirmed.

Chikou and the cloud look back 26 bars, so on pure noise a trend is twice as likely to end on bar 26 as on bar 25, and the jump follows the Kijun setting. A peak at 26 is therefore not evidence, and shifted number sets are not a valid control for this count. The control has to be random price data put through the same pipeline.

## Definitions (fixed before looking at gold results)
All on closed bars, settings 9/26/52, each timeframe on its own bars.

- **Consolidation starts** at the first close in a trend where the Chikou is back in price: no longer clear of the candle 26 bars back. In an uptrend that is `close[t] <= high[t-26]`; in a downtrend `close[t] >= low[t-26]`. This same bar ends the trend. Record whether it closed *inside* that candle or *past* it.
- **Breakout attempt:** the first bar in a consolidation where `align` is +1 (bull run) or -1 (selloff): price and Chikou both clear of Tenkan, Kijun, kumo and candle. There is no range condition.
- **Confirmed breakout:** counting the breakout bar as candle 1, the Chikou stays clear on that side through candle 9, and candle 9 closes further in the breakout direction than candle 1 did. The Chikou is the close, so this covers both price and Chikou moving. The consolidation then ends at candle 1, not candle 9.
- **Failed attempt:** if that doesn't happen, the same consolidation carries on from its original start. Look for the next attempt from the bar where this one failed.
- **Consolidation length:** bars from its start bar up to, not including, candle 1 of the confirmed breakout.
- **Trend length:** bars from candle 1 up to, not including, the bar where the Chikou is back in price. Measure it for *every* attempt, failed ones included, because confirmed ones are at least 9 by definition and would hide what happens at 9.
- **First trend:** the first confirmed breakout in the data starts it; ignore everything earlier.
- **Edge cases:** if the start bar is itself a confirmed breakout the other way, it is a direct reversal of length 0; count these separately. Drop a phase still open at the end of the data.
- **Kihon numbers:** 9, 17, 26, 33, 42, 51, 65, 76, 83, 97, 101, 129, 172, 200, 226, 257, 676. "Close to" means ±1 bar. Also report ±0 and ±2.
- **Timeframes judged:** D1, H4, H1, M30, M15, M5, M1. W1 and MN are shown for interest only, because they hold too few consolidations.

## Test method
**1. The comparison with chance (main control).** Build mirrored gold series for each timeframe:
- Write each bar's open, high, low and close as log distances from the previous close.
- With probability 1/2, mirror the bar around the average log return per bar (high and low swap). Then chain the bars back together.
- This keeps gold's bar sizes, busy hours, volatility clusters and average drift, and removes any directional pattern.
- Run the same pipeline, for both consolidation and trend lengths, on 1,000 mirrored series per timeframe (at least 500 on M1). Fix the random seed.

**2. Main statistic: kihon contrast**, for consolidation lengths and again for trend lengths. For kihon numbers up to 257, W is the count of lengths within ±1. B is the count of lengths 2 to 5 bars either side, leaving out any bar inside another number's ±1 window. Contrast = sum of W / (sum of W + sum of B). **Lift** = gold's contrast / the mean contrast of the mirrored series. The p-value is gold's rank among the mirrored series. Because it compares neighbours, it isn't fooled when gold's ranges are simply longer or shorter overall.

**3. Also report:**
- Raw share within ±1 (lengths of 8 or more), gold against mirrored.
- Each number on its own: lift and p-value, corrected for the number of tests (Benjamini-Hochberg, 10%).
- A scan of every length from 2 to 110: where does gold stand out from the mirrored series, and are those places kihon numbers? This is how a non-kihon pattern would show up.

**4. Checks on the test itself, before running gold:**
- *Random walk:* the pipeline reproduces the table above, approximately.
- *False alarms:* on 200 or more mirrored or random series treated as if they were gold, about 5% come out at p < 0.05.
- *Planted pattern:* move a share of nearby lengths onto kihon numbers and find the smallest lift detected 80% of the time, per timeframe. A quick trial suggested, for both phases, about 1.5 on D1, 1.2 on H4, and about 1.1 from H1 down. Expect roughly 70 consolidations on D1, 425 on H4 and 1,600 on H1, with nearly three times as many attempts.

**5. Stability:** split at 2018-01-01 and repeat in both halves. Repeat the full period with settings 10/30/60 and 7/22/44, keeping the kihon list the same.

**6. Sensitivity, only these four:** confirmation at candle 17, at 26, and with no confirmation; breakout must also close outside the consolidation's high/low; length including the breakout bar; length counted from the previous trend's extreme (its highest high or lowest low), as Hosoda counts from pivots.

**7. Do breakouts at kihon times work better?**
- *Confirmation rate:* for every attempt, take the bars since the consolidation started. Are attempts within ±1 of a kihon number confirmed more often than attempts 2 to 5 bars away? This is the version a trader could use, since the count is known at the time.
- *Follow-through:* for confirmed breakouts, the move from candle 9 over the next 26 bars, in ATR(14) at candle 9. Starting at candle 9 avoids counting the move that confirmed it.
- Judge both by shuffling the kihon label within each number's neighbourhood. No spread or trading rules.

## Verdict rules (fixed now, so results can't move them)
Per timeframe, separately for consolidation and trend, using Holm correction across the seven timeframes within each:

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
**Out:** a new EA or EA filter, Pine or MT5 visuals, other markets, trading profitability, taito suchi, definitions beyond those listed, tuning the definitions after seeing gold, and edits to §67.

## Definition of done
- [ ] `utilities/kihon-consolidation/study.py` runs start to finish from the documented commands
- [ ] `python3 utilities/kihon-consolidation/study.py selftest` passes: hand-made series with known lengths (bull run, selloff, failed attempt, direct reversal, still open at the end), no look-ahead beyond the 9-candle confirmation, and the three checks in Test method 4
- [ ] 10 gold consolidations and the trends after them (at least 2 on H4 and 2 on D1) printed with start, end, length and direction, and re-counted from the raw bars by separate code
- [ ] `utilities/kihon-consolidation/results/<date>/README.md` has every table asked for above, with event counts beside every percentage
- [ ] One chart per judged timeframe, with a panel each for consolidation and trend: gold's lengths against the mirrored average and 95% band, with kihon numbers marked. Each PNG opened and checked by eye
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
- A breakout is EA alignment on that same timeframe, then price and Chikou moving on for a number of candles (chosen by Neo). Higher timeframes are not checked.
- The number of candles is 9, the smallest kihon number. Neo gave no figure; 17, 26 and none are run as sensitivity checks.
- "Chikou trades back into price" is judged on the close, because the Chikou is the close.
- Bars are counted as they appear on the chart; weekends and daily breaks don't add bars.
