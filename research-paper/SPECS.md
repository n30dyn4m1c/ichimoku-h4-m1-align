# SPECS.md — Ichimoku Multi-Timeframe Paper & Submission Plan

## Goal
Produce a rigorous, self-contained plan for writing and submitting a paper on the multi-timeframe Ichimoku bottom-up bias-stack approach (centered on the live VPS EA in https://github.com/n30dyn4m1c/ichimoku-h4-m1-align). The plan must cover paper structure, evidence requirements, prioritized future experiments, and a realistic journal submission path. Audience: the author working in Claude Project sessions, plus any later human or model collaborators.

## Scope (decided 2026-12-08 by the author)
The first paper introduces **one concept: the bottom-up multi-timeframe Ichimoku alignment**. Position sizing, risk, the key-level exit (S2), live implementation and other side topics are out of scope and kept in `FUTURE-PAPERS.md` for later papers. Results are at a fixed lot; the exits are part of the fixed rule and are not studied.

**Applicability (decided 2026-12-09 by the author):** the paper states that the strategy is for **gold in trending markets**. It is not for consolidation, ranging markets or higher-timeframe price inside the cloud. H4 is the minimum trend, with price and chikou clear, and the H1 stand-in is kept. Tested objectively as T_d1trend (D1 trend for every tier; `RESULTS.md`).

## Ownership
You own the framing, structure, claims emphasis, success criteria refinement, journal targeting, and prioritization of future work. The repository (README, live VPS EA `ichimoku-h4-m1-vps-ea.mq5`, ICHIMOKU-THEORIES.md, experiments/, utilities/, notes, and archives) is primary source material and inspiration only. Do not invent performance numbers; extract or clearly flag what must be re-extracted/re-run.

## Success criteria
- Plan is self-contained: a researcher can execute the paper and submission without further high-level direction.
- Methodology, evolution (top-down → bottom-up, M1-strict cloud bias, tier drops, robustness pack, etc.), and claims are precise and traceable to the repo.
- The paper stays on its one concept; anything else goes to `FUTURE-PAPERS.md`, not into the paper.
- Results guidance explicitly handles overfitting, transaction costs/slippage, regime dependence, statistical/robustness checks, and out-of-sample + forward-test evidence.
- Future experiments are prioritized, feasible, and strengthen the paper or clear follow-on work.
- Journal plan is realistic for an open-source trading-systems paper and anticipates common reviewer objections.
- Assumptions, uncertainties, and missing data are listed explicitly.
- Output is structured for progressive disclosure and easy reuse across sessions.

## Constraints
- Do not invent hard performance figures or claim live results that are not supported by the repo or user statements.
- Prefer academic rigor while remaining practical for a trading-system paper with open code.
- Keep the live VPS EA logic and deployment notes accurate; do not propose casual edits to production files.

## Assumptions & open questions
Expanded 2026-12-08 after the repo review. Full detail is in `PAPER-PLAN.md` §6.
- Exact live performance metrics and account history beyond repo notes and user reports. **Finding:** the repo holds no live statement; the only live figure is a user statement that the live balance was $100 on 2026-10-06 (notes §69). Live trading spans at least three code versions and a five-day outage (2026-09-18 to 09-23).
- Preferred target audience: **decided 2026-12-08 — practitioner, the CMT Association's Journal of Technical Analysis** (4–20 pages, double-blind, anonymized, at least one full market cycle and about 30+ signals). Academic journals are fallbacks.
- Available compute/data for additional rigorous backtests or robustness runs. HistData downloads have been blocked from the cloud sandbox before; MT5 tester runs happen only on the author's machine.
- Any unpublished live equity curves, trade logs, or additional instruments beyond GOLDm#. Also unknown: whether the MT5 tester reports behind notes §47, §48, §50 and §54 were kept.
- No result in the repo is truly out of sample: all design choices were judged on 2023–2026 gold. MT5 real-tick reference runs exist only for 2024, 2025 and 2026 to 09-19.
- The current live EA includes the §75 key-level TP, deployed 2026-12-02, which has never been run in the MT5 tester. It is S2, out of scope for the first paper.
- Several README statements differ from the code (listed in `PAPER-PLAN.md` Appendix B); the code is authoritative.

## Evidence policy (added 2026-12-08)
- Tag every figure with its source: **[MT5]** author's Strategy Tester run, **[SIM]** `utilities/vps-sim` simulator, **[USER]** user report without an artifact. Cite the notes section (§NN) or file.
- The paper studies frozen versions: **S1** = live logic as of 2026-09-23 (`archives/ichimoku-h4-m1-vps-ea-archived20261201.mq5`), **S2** = S1 plus the §75 key-level TP (current live logic). The first paper studies S1 only; S2 is kept frozen for a later paper.
- Fixed-lot metrics (profit factor, $/oz per trade, with confidence intervals) only. The first paper reports no compounded-account results; when the sizing paper does, it reports them only as distributions over rolling start dates, never as a single path.
- Any result on 2023–2026 gold is labelled in-sample/development data.

## Output / structure requirements
The primary deliverable is `research-paper/PAPER-PLAN.md`. Out-of-scope ideas live in `research-paper/FUTURE-PAPERS.md`.

Structure every major deliverable as:
1. Executive summary
2. Recommended paper outline with section-by-section guidance and key claims
3. Evidence & data requirements (extract or re-run from repo/simulators)
4. Prioritized future experiments and explorations
5. Journal submission plan (targets, checklist, risks, timeline)
6. Assumptions, open questions, and self-check against these success criteria

Use progressive disclosure. Make the final plan self-contained.

## Verification
Before finishing any major update:
- Check every success criterion above.
- Confirm no invented metrics.
- List residual gaps and open questions.
- Update TODO.md with newly discovered items.

## Effort
High. Think carefully and thoroughly; improve the long-term research outcome beyond the literal request when justified.
