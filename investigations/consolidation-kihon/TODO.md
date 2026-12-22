# TODO: Consolidation length and kihon suchi

_Claude Code keeps this file updated. Read it first in every session. Lives in `investigations/consolidation-kihon/`; the root `TODO.md` is a different list._

## Status
**Current milestone:** done, waiting for review of the pull request
**Last updated:** 2026-12-22 (all milestones done)
**Blockers / questions for the user:** nothing blocked. Two questions:
1. H4 sits on the edge of the verdict rule. The smallest lift it could detect is 1.26 at p < 0.05/7 (limit 1.25; 1.23 in the selftest's 200 series) and 1.19 at p < 0.05. The strict reading was fixed before the gold run, so H4 stays "Can't tell". Is that the reading you meant?
2. §67's kihon result rests on shifted number sets, which favour kihon in this study's count. Should §67 be re-tested with mirrored series? (Out of scope here.)

## Milestones
### M1: Data and counting
- [x] Read `AGENTS.md`, `ICHIMOKU-THEORIES.md` §2 and §7, notes §67, §68, §93, §95, and `load()`, `ichi()`, `build()` in `utilities/vps-sim/vpssim.py`
- [x] Install requirements and download XAUUSD from 2009. Log the date range, bar count and any missing chunks
- [x] Resample to M5, M15, M30, H1, H4, D1, W1, MN; drop the unfinished last bar. Log bars per timeframe
- [x] Write the consolidation counter (numba) in `utilities/kihon-consolidation/study.py`
- [x] Verify: `selftest` passes on the hand-made series and shows no look-ahead; 10 real consolidations re-counted by separate code

### M2: Prove the test works, before any gold result
- [x] Mirrored-series generator; check that every bar stays valid (high >= open, close, low) and bar sizes are kept
- [x] Kihon contrast, lift and p-value
- [x] Random-walk check against the table in SPECS.md
- [x] False-alarm check and planted-pattern check; log the smallest detectable lift per timeframe
- [x] Verify: `selftest` covers all three. Commit before running gold, so the method is on record first

### M3: Gold results
- [x] Main run, D1 to M1, plus W1 and MN for interest
- [x] Per-number table and the scan of lengths 2 to 110
- [x] Two halves (split 2018-01-01), and settings 10/30/60 and 7/22/44
- [x] The three sensitivity variants
- [x] Descriptive table: lengths (median, 75th, 90th percentile), started inside or past, bull run or selloff, continuation or reversal
- [x] Breakout follow-through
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
- 2026-12-22, M1 data: HistData XAUUSD 2009-03-15 17:00 to 2026-11-13 16:58 New York time, 6,189,770 M1 bars (6,188,031 after `load()`), no invalid bars, no gap longer than a weekend. Only 2026-12 missing (not published yet). Fewer M1 bars a day in Feb-Jul 2023.
- 2026-12-22, M1 bars: MN 212, W1 921, D1 4,567, H4 27,334, H1 105,062, M1 6,188,030 (last bar dropped; M30, M15 and M5 are in the results tables).
- 2026-12-22, M1 counter: hand-made series pass, no look-ahead at 40 cuts, `align` equals `vpssim.ichi()` on every bar of MN, W1, D1, H4, H1 and M1. `recount`: 10 of 10 gold consolidations agree (2 each on D1, H4, H1).
- 2026-12-22, M2: `selftest` passes in 74 s. Random walk: median 9, 90th percentile 34, breakout chance 5.3% on bar 17 and 7.1% on bar 26, kihon beats 1,000 of 1,000 shifted sets on noise. False alarms 5.2% of 400.
- 2026-12-22, M2 smallest detectable lift (80% power, p < 0.05 / p < 0.05/7, 200 series): D1 1.47/1.57, H4 1.18/1.23, H1 1.09/1.12, M30 1.07/1.08, M15 1.05/1.08, M5 1.03/1.04, M1 1.01/1.02.
- 2026-12-22, M2 extra probe (not in the script): random series with bar-to-bar momentum or bounce of up to 0.1 give lifts of 0.997 to 1.002, so ordinary serial correlation does not fake a kihon contrast.
- 2026-12-22, M3 code: full run written and dry-run on a mirrored series posing as gold (lifts 0.92 to 1.06, nothing found). Committed before the first gold run.
- 2026-12-22, M3: first gold run, 569 s. Lift / p: D1 1.232/0.082, H4 0.950/0.746, H1 0.989/0.624, M30 0.963/0.923, M15 0.976/0.905, M5 1.002/0.406, M1 1.009/0.038 (Holm 0.265). D1 and H4 can't tell, the rest no pattern. A second run with the same seed gave byte-identical files.
- 2026-12-22, M4: seven charts opened and checked; §96, the theory bullet and the README line written; a script matched both §96 tables with `results.json`, checked that totals agree between tables and applied the verdict rule again (0 mismatches). Final `selftest`: 35 checks pass, 71 s.

## Decisions
<!-- Non-obvious choices made during the run, each with a one-line reason. -->
All made before any gold result was seen.
- Branch: `claude/festive-pascal-3zc4tb`, the one this session was given.
- The last bar of every timeframe is dropped, finished or not: one rule, costs one bar.
- Before 104 bars exist the missing lines are ignored in `align`, because `vpssim.ichi()` does that and the spec says to reuse it.
- For settings 10/30/60 and 7/22/44 the Chikou and cloud shift is the Kijun period (30, 22), as in the spec's own table.
- p-values are one-sided (kihon more often than chance), (1 + mirrored series at least as high) / (1 + series).
- "Could have detected a lift of 1.25" is judged at p < 0.05/7, the hardest Holm step, because a Pattern verdict may have to pass it. The p < 0.05 figure is shown beside it.
- B is summed per number as the spec writes it, so a length lying near two numbers (12 to 14, 21, 22, 28 to 31, 37 to 40, 46, 47, 99 ...) counts for both. Gold and mirrored series are treated the same.
- For ±0 and ±2 the neighbours are the lengths from just outside the window to 5 bars away.
- Halves are assigned by the start bar; both halves come from the same full-length series, so they add up to the total.
- Per-number tests need 10 or more expected lengths in window plus neighbours; Benjamini-Hochberg runs within each timeframe.
- The scan compares each length with those up to 5 bars away and uses the 95% limit of the largest |z| in a whole mirrored scan, because 1,000 ranks can't pass a correction for 109 lengths. Lengths expected fewer than twice are not scanned.
- "Previous trend's extreme" runs from the breakout bar to the start bar inclusive, first occurrence, since the start bar itself can make the high.
- Follow-through: each length belongs to its nearest kihon number (the lower on a tie). A bar that touches both +1 and -1 ATR is left out and counted. p-values two-sided.
- 1,000 mirrored series per timeframe, 500 on M1 (the spec's minimum; about 4 minutes).
- Follow-through also shows the same differences in mirrored series, beside the shuffle the spec asks for. A dry run on one mirrored series (no gold result seen) gave trend length p 0.001 on M1, so the shuffle alone is fooled by the Chikou's look-back.

After the gold run: only two empty-group medians on MN were changed (they printed a warning), no number moved.
