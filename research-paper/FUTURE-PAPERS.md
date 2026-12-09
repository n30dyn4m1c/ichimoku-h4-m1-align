# Future Papers — Ideas Out of Scope for the First Paper

**Created:** 2026-12-08, when the author narrowed the first paper to one concept: **the bottom-up multi-timeframe Ichimoku alignment** (author's decision: "Risk and all that can be investigated later. I want to introduce just one concept.").
**Companion files:** `PAPER-PLAN.md` (the first paper), `FREEZE.md` (S1/S2 hashes), `FORWARD-TEST-PROTOCOL.md` (forward test).

Everything below was moved out of `PAPER-PLAN.md` v1.1. None of it goes into the first paper, beyond the one-line mentions the plan allows (for example "position sizing is out of scope"). The same number policy applies: every figure is copied from the repo and tagged **[MT5]**, **[SIM]** or **[USER]**, with its notes section (`§NN` = `experiments/EXPERIMENTAL-NOTES.md`). Nothing here is a new measurement.

**Order suggested:** A first, because it has the most evidence already. B and C depend on forward and live data, which take months to collect. D to G are smaller or separate topics.

## Time-sensitive: collect now, even though these papers come later

Some evidence for these papers cannot be gathered after the fact:
1. **Forward-test arm F2 (S2 on demo) and arm L (live)** in `FORWARD-TEST-PROTOCOL.md`. If they don't start with F1, paper B has no out-of-sample period that matches paper 1's, and paper C has no live record. Recommendation: set up D2 at the same time as D1.
2. **The live MT5 account history** since the first live deploy, and the list of deploy dates (old open question Q2). The broker may not keep it forever.
3. **The MT5 tester report files** behind §47, §48, §50, §54 (Q3). These also serve paper 1.

---

## A. Position sizing and survival (risk paper)

**Idea.** With the entry signal held fixed, money management, not the signal, decided whether the account survived. A cautionary result for practitioners.

**Moved from:** PAPER-PLAN §2.9 (Results III), contribution C4, the fifth literature strand, §2.4 item 8 (the sizing description), §4 ranks 4 and 5, extract E5, claims A5 and A6, the sizing rows of R7, the "risky sizing" reviewer objection, the rolling-start ruin figure, compounded-account metrics.

**Evidence already in the repo:**
- Live sizing: equity-percentage bands per tier (1/5/10/20%, halved above $7k, cut to 0.1/0.2/1/2% above $13k) on a 2 × ATR reference distance, capped at 80% of free margin, minimum lot 0.1 on XM Micro.
- Live bands: 60% of rolling $100 starts ruined within 12 months; 9% of $1,000 starts; 0% of $10,000 starts [SIM, §69].
- Realised loss versus nominal risk: H4 losers cost a median 34% and up to 63% of equity against a nominal 20%, because sizing uses 2 × ATR while exits sit at the cloud or 8 × ATR [SIM, §74 risk-model table].
- Stacked tiers: positions open together and lose together (2026-06-30: H4, H1 and M30 short within three minutes, −34% of equity) [SIM, §69].
- Risk scaling: halving every band removed ruin in all 65 starts [SIM, §69]; the §74 recommended set (size on cloud distance, 30% open-risk cap, drawdown cut, daily and weekly limits, Friday flat) produced no ruin across 67 starts with median max drawdown 28% at × 0.5 [SIM, §74]. Walk-forward and Monte Carlo results in §74 support Friday-flat and the daily limit; the open-risk cap and drawdown cut are risk dials with no single best value.
- Minimum-lot effect: at $100 the 0.1-lot floor forces trades above the nominal risk (§50, §74 finding 10).
- 2024 ruin of the $100 account in the MT5 tester [MT5, §50]; the single compounded $100 → about $13,500 path in 2026 to 09-19 [MT5, §47].
- Related negative or untested risk ideas: quarter disaster stop (§66, sim only), revamp safety set (§74, sim only).
- Sources to extract: §74 and `utilities/vps-sim/results/2026-11-10-revamp/*.md` (old E5).

**Claims (old Appendix A):**
| # | Claim | Evidence | Status |
|---|---|---|---|
| A5 | Live sizing, not the signal, caused ruin | §69, §74 [SIM]; §50 2024 ruin [MT5] | Partly supported; needs MT5 sizing runs |
| A6 | Realised losses exceed nominal risk by up to about 3× | §74 [SIM] | Needs MT5 confirmation |

**Needed before writing:**
- MT5 real-tick runs of the key sizing rows: 2024, 2025, 2026 at × 1.0, × 0.5 and tier-3 bands (the sizing part of old R7).
- **Sizing on the real exit distance** (§74 #2) in MT5 (old §4 rank 4): converts the strongest simulator finding into a reference result.
- **Volatility-targeted sizing** (risk per trade scaled by realised volatility) versus fixed bands (old §4 rank 5): standard in the trend-following literature and a natural referee request. Simulator.
- Compounded results only as distributions over rolling start dates (the §69/§74 `roll` design), never a single path.
- Paper 1's fixed-lot results as the signal baseline, so this paper can cite rather than repeat them.

**Literature:** risk of ruin and fixed-fraction sizing (Kelly 1956; Vince 1990; MacLean, Thorp and Ziemba 2011), plus the trend-following volatility-targeting literature.

**Reviewer objection to prepare for:** "risky sizing promotes gambling". Frame the paper as a cautionary result with a strong disclaimer.

---

## B. The key-level exit (system S2)

**Idea.** Taking profit at higher-timeframe Ichimoku lines (H4/D1/W1/MN1, ≥ 1 ATR away), with a late-candle hold, an H4+D1 hold, a re-entry lock until the line's own timeframe closes beyond the line, and a first-touch reversal at half lots (§75 and the live header). This is an exit concept, separate from paper 1's entry concept.

**Moved from:** PAPER-PLAN §1 (S2 as the "extension"), §2.4 item 10, §2.11, §4 rank 7, extract E6, claim A8, run R12.

**System:** S2, frozen in `FREEZE.md` (`archives/ichimoku-h4-m1-vps-ea-archived20261208.mq5`). Live on the VPS since 2026-12-02 (§77).

**Evidence already in the repo:**
- Fixed-lot PF 1.28 → 1.48 with the line-TF re-entry lock, while lines shifted by 1% still gave 1.36 to 1.47, so most of the gain is the waiting rule, not the exact level [SIM, §75].
- Tuned in six same-day revisions on the development data. Never run in the MT5 tester (§76).
- Sources to extract: §75, `utilities/vps-sim/results/2026-11-27-keylevels/*.md` (old E6).

**Claim (old Appendix A):** A8 — the key-level gain comes mostly from the re-entry lock. §75 [SIM] placebo. In-sample only; tuned on the same data.

**Needed before writing:**
- S2 in the MT5 tester 2024–2026 with `InpRevEnabled` on and off (old R12).
- **The re-entry lock alone**, without the TP or the reversal (old §4 rank 7): the placebo says the lock carries the gain; isolate it. Simulator.
- Forward-test arm F2 and hypothesis H4 ("S2 adds edge over S1 out of sample") in `FORWARD-TEST-PROTOCOL.md`. This is its true test.

---

## C. Live implementation and implementation shortfall

**Idea.** What running the system live costs compared with its backtest: fills, slippage, outages, and multi-version drift.

**Moved from:** PAPER-PLAN §2.10, run R10, open question Q2, the live-account objection, forward-test arm L.

**Evidence already in the repo:**
- The system runs under Wine as a systemd service on a VPS; deploy and monitoring setup in README "The VPS host".
- A five-day outage from a MetaTrader auto-update (2026-09-18 to 09-23) and its fix (`tools/mt5-run.sh`).
- No live statement is in the repo. The only live data point is a user statement that the live balance was $100 on 2026-10-06 [USER, §69]. Live trading spans at least three code versions.

**Needed before writing:**
- The full MT5 account history, with each trade mapped to the deployed version by date; live-versus-simulated slippage and fills for the same periods (old R10).
- Forward-test arm L (descriptive only: slippage per fill, missed or failed orders).
- Disclose that the author trades the system (conflict of interest).

---

## D. The conservative H1+H4 system

**Idea.** Trade only the two highest tiers. Fixed-lot PF 1.96 versus 1.42 for the full system [SIM, §80].

**Moved from:** PAPER-PLAN §4 rank 6.

**Why it is not in paper 1:** it is a different system, chosen after seeing the tier results on the development data. Paper 1 can still report per-tier results of S1 (claim A3); it does not propose a new system.

**Needed:** test only on holdout data (gold 2010–2022, other instruments, forward data), in the simulator and MT5.

---

## E. Multi-asset portfolio

**Idea.** The frozen rule run as a portfolio across instruments.

**Moved from:** PAPER-PLAN §4 rank 8.

**Why it is not in paper 1:** portfolio construction is a risk and allocation question. Paper 1 keeps the cross-asset test of the concept (R8: the same rule on each instrument, reported one by one), not the portfolio.

**Needed:** the R8 cross-asset results from paper 1, then a portfolio layer in the simulator.

---

## F. Kumo-dwell kihon breakout on D1

**Idea.** The only kihon-time result with an edge against placebos (§67). A separate topic: Ichimoku time theory, not multi-timeframe alignment.

**Moved from:** PAPER-PLAN §4 rank 10.

**Needed:** existing scripts; holdout data; its own literature review (`ICHIMOKU-THEORIES.md`).

---

## G. Software paper (Journal of Open Source Software)

**Idea.** A software paper on the simulator and validation harness (`utilities/vps-sim/`), not on the trading result.

**Moved from:** PAPER-PLAN §5.1 venue row "S1 (companion)", and the JOSS part of §4 rank 9.

**Requirements (JOSS page, checked 2026-12-08):** the repo must be public for more than six months (it has been since 2026-04-21); single-author projects need tests and CI.

**Needed:** a Python reference implementation with unit tests and CI (paper 1 needs the machine-readable spec and the reference implementation for reviewers anyway; the JOSS packaging is what is extra).
