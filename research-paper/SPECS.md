# SPECS.md — Ichimoku Multi-Timeframe Paper & Submission Plan

## Goal
Produce a rigorous, self-contained plan for writing and submitting a paper on the multi-timeframe Ichimoku bottom-up bias-stack approach (centered on the live VPS EA in https://github.com/n30dyn4m1c/ichimoku-h4-m1-align). The plan must cover paper structure, evidence requirements, prioritized future experiments, and a realistic journal submission path. Audience: the author working in Claude Project sessions, plus any later human or model collaborators.

## Ownership
You own the framing, structure, claims emphasis, success criteria refinement, journal targeting, and prioritization of future work. The repository (README, live VPS EA `ichimoku-h4-m1-vps-ea.mq5`, ICHIMOKU-THEORIES.md, experiments/, utilities/, notes, and archives) is primary source material and inspiration only. Do not invent performance numbers; extract or clearly flag what must be re-extracted/re-run.

## Success criteria
- Plan is self-contained: a researcher can execute the paper and submission without further high-level direction.
- Methodology, evolution (top-down → bottom-up, M1-strict cloud bias, tier drops, key-level TP, robustness pack, etc.), and claims are precise and traceable to the repo.
- Results guidance explicitly handles overfitting, transaction costs/slippage, regime dependence, statistical/robustness checks, and out-of-sample + live evidence.
- Future experiments are prioritized, feasible, and strengthen the paper or clear follow-on work.
- Journal plan is realistic for an open-source trading-systems paper and anticipates common reviewer objections.
- Assumptions, uncertainties, and missing data are listed explicitly.
- Output is structured for progressive disclosure and easy reuse across sessions.

## Constraints
- Do not invent hard performance figures or claim live results that are not supported by the repo or user statements.
- Prefer academic rigor while remaining practical for a trading-system paper with open code.
- Keep the live VPS EA logic and deployment notes accurate; do not propose casual edits to production files.

## Assumptions & open questions
(To be expanded explicitly by the model as it analyzes the repo.)
- Exact live performance metrics and account history beyond repo notes and user reports.
- Preferred target audience (pure academic vs. practitioner-oriented journal).
- Available compute/data for additional rigorous backtests or robustness runs.
- Any unpublished live equity curves, trade logs, or additional instruments beyond GOLDm#.

## Output / structure requirements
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
