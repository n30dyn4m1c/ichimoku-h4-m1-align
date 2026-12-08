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

## Next: decisions needed from the author
- [ ] Q1 Choose the track: academic journal (recommended: Computational Economics) or practitioner (Journal of Technical Analysis).
- [ ] Q2 Share the live MT5 account history export and the list of deploy dates.
- [ ] Q3 Locate the MT5 tester reports behind notes §47, §48, §50, §54.
- [ ] Q4–Q7 Broker naming, co-author, swap/commission rates, demo account for the forward test.

## Next: execution (P0 blocks submission)
- [ ] R1 Freeze S1 and S2 with a git tag; record file hashes.
- [ ] Write and post the pre-registered forward-test protocol (PAPER-PLAN §4, rank 1) before forward data accrue.
- [ ] R2 Run S1 on gold 2010–2022 at a fixed lot (check HistData coverage first).
- [ ] R3 Port and run baselines: buy-and-hold, single-TF Ichimoku, archived top-down build, TSMOM/MA rule, random entry with the same exits.
- [ ] R4 Run the missing ablations: H1 stand-in off, D1 filter off, cloud-gate variants, top-down vs bottom-up.
- [ ] R5 Add swap and slippage models; run the cost grid; compute the break-even spread.
- [ ] R6 Statistical pack: block bootstrap, deflated Sharpe, SPA/Reality Check, PBO, placebos.
- [ ] E7 Build the variant census (every experiment, data used, verdict) for the multiple-testing disclosure.
- [ ] R7 MT5 real-tick confirmations of headline rows (author's machine).
- [ ] R8–R13 Cross-asset, second data feed, live shortfall, forward log, S2 in MT5, Ichimoku period sensitivity.

## Discovered during review (docs, not production code)
- [ ] README "Cloud bias gate" and the `CheckAlign` offset table disagree with the code (PAPER-PLAN Appendix B). Fix the docs in a separate change if the author wants; never edit the live EA for this.
