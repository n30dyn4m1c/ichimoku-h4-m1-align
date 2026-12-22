# TODO: Consolidation and trend length against kihon suchi

_Claude Code keeps this file updated. Read it first in every session. Lives in `investigations/consolidation-kihon/`; the root `TODO.md` is a different list._

## Status
**Current milestone:** done, waiting for review of the pull request
**Last updated:** 2026-12-22
**Blockers / questions for the user:** nothing blocked. Two questions:
1. H4 consolidation could detect a lift of 1.28 at p < 0.05/7 and 1.21 at plain p < 0.05; the limit is 1.25. The strict reading was fixed before the gold run, so it stays "Can't tell". With the plain reading it would be "No pattern". Which did you mean?
2. §67's kihon result rests on shifted number sets, which favour kihon in this kind of count. Should §67 be re-tested with mirrored series? (Out of scope here.)

## Milestones
### M1: Data and counting
- [x] Read `AGENTS.md`, `ICHIMOKU-THEORIES.md` §2 and §7, notes §67, §68, §93, §95, and `load()`, `ichi()`, `build()` in `utilities/vps-sim/vpssim.py`
- [x] Install requirements and download XAUUSD from 2009. Log the date range, bar count and any missing chunks
- [x] Resample to M5, M15, M30, H1, H4, D1, W1, MN; drop the unfinished last bar. Log bars per timeframe
- [x] Write the phase counter (numba): consolidations, attempts, confirmed breakouts, trends in `utilities/kihon-consolidation/study.py`
- [x] Verify: `selftest` passes on the hand-made series and shows no look-ahead; 10 real consolidations and their trends re-counted by separate code

### M2: Prove the test works, before any gold result
- [x] Mirrored-series generator; check that every bar stays valid (high >= open, close, low) and bar sizes are kept
- [x] Kihon contrast, lift and p-value
- [x] Random-walk check against the table in SPECS.md
- [x] False-alarm check and planted-pattern check; log the smallest detectable lift per timeframe
- [x] Verify: `selftest` covers all three. Commit before running gold, so the method is on record first

### M3: Gold results
- [x] Main run for consolidation length and trend length, D1 to M1, plus W1 and MN for interest
- [x] Per-number table and the scan of lengths 2 to 110
- [x] Two halves (split 2018-01-01), and settings 10/30/60 and 7/22/44
- [x] The four sensitivity variants
- [x] Descriptive table: lengths (median, 75th, 90th percentile), started inside or past, bull run or selloff, continuation or reversal
- [x] Attempts and confirmation rate; confirmation rate and follow-through at kihon against nearby counts
- [x] Verify: totals agree between tables; a second run with the same seed gives the same numbers

### M4: Write-up
- [x] Charts, one per judged timeframe; open each PNG and check it
- [x] `utilities/kihon-consolidation/results/<date>/README.md`
- [x] Notes §96, starting with the plain verdict. Mention that shifted number sets are biased for this kind of count, without editing §67
- [x] One bullet in `ICHIMOKU-THEORIES.md` §7, and the new folder added to the `utilities/` line in `README.md`
- [x] Verify: every number in §96 matches the results files; each verdict follows the SPECS.md table
- [x] Verify: every "Definition of done" box ticked, then open the pull request

## Progress log
<!-- One short entry per work block: what was done, what was verified, what's next. Newest at the bottom. -->
- 2026-12-22, start: an earlier version of this study was already merged (notes §96, `SPECS-v1.md`, `TODO-v1.md`, `results/2026-12-22/`). It used another breakout rule (close outside the range, no confirmation) and did not test trend length. This run follows the new SPECS.md and goes into notes §97; nothing of §96 is changed.
- 2026-12-22, M1 data: HistData XAUUSD 2009-03-15 17:00 to 2026-11-13 16:58 New York time, 6,189,770 M1 bars. Only 2026-12 missing (not published yet); 2023 has fewer bars (308,812).
- 2026-12-22, M1 bars after dropping the last: MN 212, W1 921, D1 4,567, H4 27,334, H1 105,062, M30 208,936, M15 416,796, M5 1,247,170, M1 6,188,030.
- 2026-12-22, M1 counter: hand-made series pass both ways up, no look-ahead past candle 9 at 40 cuts, `align` equals `vpssim.ichi()`, plain-Python recount agrees on 600 of 600 random consolidations and trends and on 10 of 10 gold ones (2 each on D1, H4, H1). One M1 series with every variant takes 0.32 s on 4 threads.
- 2026-12-22, M2: full `selftest` passes in 54 s. Random walk matches the SPECS.md table (consolidation 27 / 68 bars, trend 9 / 40, trend ends on bar 26 with 8.5%, 36.2% of attempts confirmed). False alarms at p <= 0.05: 3.8% consolidation, 4.2% trend (400 series).
- 2026-12-22, M2 smallest detectable lift, p < 0.05 / p < 0.05/7 (200 series). Consolidation: D1 1.58/2.05, H4 1.23/1.25, H1 1.11/1.14, M30 1.08/1.10, M15 1.06/1.08, M5 1.03/1.05, M1 1.01/1.02. Trend: D1 1.37/1.52, H4 1.15/1.22, H1 1.07/1.09, M30 1.05/1.07, M15 1.04/1.06, M5 1.02/1.03, M1 1.01/1.01. H4 consolidation is right on the 1.25 limit; the full run's 1,000 series decide.
- 2026-12-22, M2 extra probe (not in the script): random bars with bar-to-bar momentum or bounce of up to 0.1, against their own mirrored copies, 6 million bars each. Consolidation lift 0.993 to 1.003, trend lift 0.996 at -0.1 up to 1.011 at +0.1 (noise about 0.004). So ordinary serial correlation can move the trend lift by about 1% with no kihon pattern: a significant p on M5 or M1 with a lift near 1.01 is not evidence. No rule changed; the 1.10 limit already covers it.
- 2026-12-22, M3 code: full run written and dry-run (`run --dry`: a mirrored series poses as gold). Committed before the first gold run.
- 2026-12-22, M3: first gold run. All statistics finished, then the D1 chart crashed on an empty ratio panel; fixed in the chart only. Two further full runs with the same seed gave a byte-identical `results.json`. Consolidation lift / p: D1 1.223/0.131, H4 0.966/0.654, H1 1.038/0.184, M30 0.950/0.950, M15 0.966/0.952, M5 1.002/0.435, M1 1.005/0.204. Trend: D1 0.834/0.886, H4 1.061/0.136, H1 1.037/0.094, M30 1.005/0.414, M15 1.030/0.021, M5 1.016/0.027, M1 1.010/0.002 (Holm 0.014, no practical pattern).
- 2026-12-22, after the results: the trend excess follows the Kijun setting (22, 26 or 30), not the kihon numbers. Script and output in `results/2026-12-22-confirmed/after-the-run-check.md`; no verdict uses it.
- 2026-12-22, M4: seven charts opened and checked; §97, the theory bullet and the README line written. A separate script matched the §97 tables with `results.json`, checked totals between tables and applied the verdict rule again: 0 mismatches. Final `selftest`: 54 checks pass, 62 s; final `run`: exit 0, 357 s.

## Decisions
<!-- Non-obvious choices made during the run, each with a one-line reason. -->
All of these were made before any gold result of this version was seen.
- Carried over from `TODO-v1.md` unchanged: dropping the last bar of every timeframe, the Chikou and cloud shift equal to the Kijun setting, one-sided p-values, B summed per number, halves by start bar, the 10-lengths minimum for per-number tests, Benjamini-Hochberg within a timeframe, the scan's z-score and limit, 1,000 mirrored series (500 on M1), and "could detect 1.25" judged at p < 0.05/7 (the plain p < 0.05 figure is shown beside it).
- Branch: `claude/quirky-pasteur-enrf0h`, the one this session was given.
- `study.py` is extended in place (SPECS.md asks for one script); the §96 version is that file at commit c924bdb. Results go to `results/<date>-confirmed/` so they can't overwrite §96's.
- An attempt fails at the bar where the Chikou is back in price, or at candle 9 if the Chikou is still clear there but candle 9 closed no further. In the second case the search starts again on candle 9 itself, which can be the next candle 1, as the spec's "from the bar where this one failed" says.
- Such an attempt's trend length still runs to the bar where the Chikou is back, so two attempts can share one end. The mirrored series do the same.
- An attempt on the start bar itself is allowed (that is how a direct reversal of length 0 arises); if it fails the consolidation carries on.
- "No confirmation" ends a consolidation at the first alignment. "Outside the range" uses the high and low from the start bar to the bar before the breakout, failed attempts included.
- "Breakout bar counted" and "from the trend's extreme" only change consolidation lengths; trend length already counts candle 1.
- A significant p with a lift under 1.10 reads "No practical pattern" whatever the sample size, as the sentence under the verdict table says.
- Section 7 measures also get a mirrored difference beside the shuffle the spec asks for (200 series, 100 on M1), because the look-back can tie outcome to timing on pure noise.
- Attempts on the first trend have no consolidation start, so they are in the trend lengths but not in the confirmation rate by count.
- Timeframes run one after another with every core on one timeframe's mirrored series, instead of several timeframes at once: same use of the machine, less memory.
