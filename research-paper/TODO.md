# TODO.md — Ichimoku Paper & Submission

Work through these in order. Mark complete and add new items as you learn more from the repo.
The plan these tasks produce is `PAPER-PLAN.md`; run IDs (R1, E7, Q1 …) refer to its sections 3 and 6.

## High priority
- [x] Deeply review the full repository (README, `ichimoku-h4-m1-vps-ea.mq5`, ICHIMOKU-THEORIES.md, experiments/EXPERIMENTAL-NOTES.md, utilities/ simulators, archives of key versions, AGENTS.md). Extract methodology, evolution, design decisions, reported metrics, and limitations. (2026-12-08, repo at `609d37a`)
- [x] Draft the recommended paper outline with section-by-section guidance and precise key claims (traceable to repo). (PAPER-PLAN §2, Appendix A)
- [x] Specify evidence & data requirements: what to extract or re-run (backtests, profit factors, trade counts, equity curves, out-of-sample, cost/slippage sensitivity, robustness checks). (PAPER-PLAN §3)
- [x] Produce prioritized list of future experiments and explorations (from experiments/, theories doc, notes, and high-value new ideas). (PAPER-PLAN §4)

## Medium priority
- [x] Research and rank suitable journals (or alternative venues) with rationale, formatting requirements, and expected reviewer concerns for a trading-systems paper with open code. (PAPER-PLAN §5.1–5.2; venue pages checked 2026-12-08)
- [x] Create the concrete submission plan: checklist, required additional analysis, timeline, and risk mitigations. (PAPER-PLAN §5.3–5.5)
- [x] Write the full structured plan (executive summary through self-check) as the primary deliverable. (PAPER-PLAN.md v1.0)

## Verification & maintenance
- [x] Self-check the complete plan against every success criterion in SPECS.md. (PAPER-PLAN §6.4)
- [x] Explicitly list remaining assumptions, open questions, and data gaps. (PAPER-PLAN §6.1–6.3)
- [x] Update SPECS.md and this TODO.md with any refinements discovered during analysis.
- [x] Confirm the plan is self-contained for reuse across sessions.

## Scope
- [x] Narrow the first paper to one concept, the bottom-up alignment (author's decision, 2026-12-08). Out-of-scope ideas moved to `FUTURE-PAPERS.md`; PAPER-PLAN v1.2, SPECS, the forward-test draft and FREEZE updated to match.

## Next: decisions needed from the author
- [x] Q1 Track chosen 2026-12-08: Journal of Technical Analysis (CMT Association). Academic journals are fallbacks.
- [ ] Q2 Share the live MT5 account history export and the list of deploy dates. (Now for future paper C, not the first paper; export it soon.)
- [ ] Q3 Locate the MT5 tester reports behind notes §47, §48, §50, §54.
- [ ] Q4–Q7 Broker naming, co-author, swap/commission rates, demo account for the forward test.

## Next: JTA-specific
- [ ] Ask the JTA editor: meaning of "test data must end no later than one year before the deadline"; whether an SSRN preprint counts as prior publication; the next issue's closing date.
- [ ] Map the paper's methods to CMT Body of Knowledge topics for the introduction.
- [ ] Prepare an anonymized version (no names, repo links, broker account details) and an anonymized code mirror for reviewers.
- [ ] Check whether a 2027 Charles H. Dow Award round is open.

## Next: execution (P0 blocks submission; target submit about 2027-03-16)
- [x] R1 Freeze S1 and S2; record file hashes. (`FREEZE.md`, 2026-12-08, at `eb68f53`)
- [ ] R1b Create the `paper-freeze-2026-12-08` tag on the merge commit once `FREEZE.md` is on `master` (FREEZE.md §4; author or a session asked to).
- [x] Draft the pre-registered forward-test protocol (`FORWARD-TEST-PROTOCOL.md`, 2026-12-08).
- [ ] Author approves the protocol (or edits §3/§7 now), merges it: the merge date is the registration date. Decide on an OSF copy.
- [ ] Set up demo accounts D1 (S1, this paper) and D2 (S2, future paper B) per protocol §3 (needs Q7); fill in protocol §9; start t0. Start D2 with D1 even though S2 is out of scope: its forward data can't be collected later.
- [ ] Weekly: export each arm's history, commit SHA-256 lines to `forward-test/LOG.md`.
- [x] R2 Run S1 on gold 2010–2022 at a fixed lot (2026-12-09, `RESULTS.md`): holdout PF 0.93 [0.87, 0.99] at $0.30, 1.10 gross. **No net edge outside 2025–26.**
- [x] R4 top-down vs bottom-up head-to-head (2026-12-09, `RESULTS.md`): top-down ≥ bottom-up in both periods, CIs overlap; the two differ only on M15/M30.
- [x] **Author decision (2026-12-09):** the strategy is scoped to trending gold markets: not for HTF consolidation or price inside the cloud, with H4 as the minimum trend and the H1 stand-in kept. Tested as `T_d1trend` (D1 aligned for every tier): holdout PF 0.93 → 1.03, development 1.28 → 1.64 (RESULTS.md).
- [x] Paper reports S1 and the gold-trend system S1T (= `T_d1trend`); S1T frozen as `experiments/experimental-gold-trend-d1-all-tiers-vps-ea.mq5`, magic 20260899 (FREEZE.md §7, notes §85, 2026-12-10). Live VPS EA unchanged (author: do not change it).
- [x] Forward-test protocol draft updated (2026-12-10): arm F1T (S1T), primary hypothesis H1T; S1's H1 and the paired H5 secondary.
- [ ] Author approves the updated protocol; set up F1T beside F1 on D1 (different magics) or on D3.
- [ ] Try other objective definitions of "HTF consolidating" (e.g. D1 inside its cloud, H4 kumo dwell, flat D1 kijun) only as pre-declared sensitivity checks, not as a search.
- [x] Paired weekly test of top-down vs S1 (holdout +$3.41/week, p < 0.001; development n.s.).
- [x] R3 baselines (2026-12-09, RESULTS.md): buy-and-hold, TSMOM 63/252, MA 50/200, alpha regression, matched top-down (R4). Still to do: single-TF Ichimoku, random entry with the same exits (needs an entry-loop switch), archived top-down build with its own exits.
- [x] R4 Other ablations: H1 stand-in off, D1 filter off, cloud-gate variants, M5 base (2026-12-09, `RESULTS.md`). Still to run: kumo-close vs kumo-touch exit.
- [x] R5 cost grid, price-proportional spread, swaps post hoc (2026-12-09): holdout break-even spread S1 $0.17, T_d1trend $0.37; swaps negligible (0.2 nights per trade). Needs XM's real GOLDm# spread and swap history (Q6) to settle. (Costs stay in scope: they decide whether the signal has a net edge.)
- [x] R6 part 1 (2026-12-09): block bootstrap CIs, paired weekly tests, deflated Sharpe (trial range), time-shifted H4/D1 placebo, vol regimes. Still to do: SPA/Reality Check and PBO (need E7), more placebo draws (≥ 100) for the final paper.
- [ ] E7 Build the variant census (every experiment, data used, verdict) for the multiple-testing disclosure.
- [ ] R7 MT5 real-tick confirmations of headline rows, fixed lot (author's machine). Add one holdout year (e.g. 2018 or 2021) to confirm the R2 result. Compile S1T in MetaEditor and run it beside S1 on the same years. Sizing rows moved to FUTURE-PAPERS A.
- [ ] R8, R9, R11, R13 Cross-asset, second data feed, forward log, Ichimoku period sensitivity. (R10 live shortfall and R12 S2 in MT5 moved to FUTURE-PAPERS C and B.)

## Later papers (see `FUTURE-PAPERS.md`)
- [ ] A sizing and survival; B key-level exit (S2); C live implementation; D conservative H1+H4; E multi-asset portfolio; F kumo-dwell kihon breakout; G JOSS software paper. Nothing here before the first paper is submitted, except collecting time-sensitive data (FUTURE-PAPERS "Time-sensitive").

## Discovered during review (docs, not production code)
- [ ] README "Cloud bias gate" and the `CheckAlign` offset table disagree with the code (PAPER-PLAN Appendix B). Fix the docs in a separate change if the author wants; never edit the live EA for this.
