# Forward-Test Protocol — Pre-Registration (draft for the author's approval)

**Status:** DRAFT, written 2026-12-08. It becomes the pre-registration when the author approves it and it is merged to `master`; the merge commit's date is the registration date. Nothing below may be changed after that except through a dated amendment in §10, made before the data it affects exist.
**Plan reference:** `PAPER-PLAN.md` §4 rank 1 and run R11. **Systems:** S1, S1T and S2 exactly as fixed in `FREEZE.md`.
**Scope note (2026-12-08, before approval):** the first paper studies S1 only (one concept, the bottom-up alignment). Arm F1 and hypotheses H1–H3 serve it. Arm F2 with H4, and arm L, are kept and run at the same time, but they serve the later papers B and C in `FUTURE-PAPERS.md`.
**Trend-scope update (2026-12-10, before approval):** the author scoped the paper to trending gold markets (`PAPER-PLAN.md`, `RESULTS.md`). The trend system S1T (S1 plus a D1 trend for every tier, `experiments/experimental-gold-trend-d1-all-tiers-vps-ea.mq5`) was chosen after the 2010–2023 holdout had been examined. This forward test is therefore its clean test, and arm F1T's hypothesis H1T is the primary one.

## 1. Why this test exists

Every result in the repo was developed and judged on 2023–2026 gold (PAPER-PLAN §1). A forward test whose rules, metrics, hypotheses and end date are fixed before any forward data exist is the one kind of evidence a reviewer cannot attribute to data snooping. This file fixes them.

## 2. What is tested

| Arm | System | Account | Sizing | Role in the paper |
|---|---|---|---|---|
| **F1T** | S1T | Demo account D1 (beside F1) or D3 | Fixed lot (§3) | **Primary, first paper:** out-of-sample edge of the gold-trend system |
| **F1** | S1 | Demo account D1 | Fixed lot (§3) | First paper, secondary: out-of-sample signal edge of the core system, and the paired comparison with F1T |
| **F2** | S2 | Demo account D2 | Fixed lot (§3) | Later paper B (`FUTURE-PAPERS.md`): does the §75 key-level exit add edge out of sample |
| **L** | S2 as deployed on the VPS | The author's live account | Live equity-percentage bands | Later paper C (`FUTURE-PAPERS.md`): implementation evidence only — fills, slippage, outages. **No hypothesis is tested on L.** |

- F1 and F2 run on two separate demo accounts, at the same broker and account type as the live account (XM Ultra Low Micro, symbol `GOLDm#`), so spreads and contract specifications match the live trading.
- S1 and S2 both use magic `20260858`. They must never share an account with each other or with the live EA. S1T uses magic `20260899`, so it may run on D1 beside S1; each arm's trades are then separated by magic number. A separate demo account D3 is also fine.
- The files run unmodified. The forward test checks each terminal's source against the hashes in `FREEZE.md` before attaching (git blob id in a checkout, or SHA-256 of an LF-normalised copy).

## 3. Settings, fixed in advance

**Demo accounts D1 and D2:** starting balance $10,000, leverage 1:1000 (as the live account and the simulator default). $10,000 keeps the 80%-of-free-margin cap (`InpMarginUsePct`) from ever shrinking a 0.20-lot order, and avoids the minimum-lot distortions seen at $100 (notes §50, §74 finding 10).

**Inputs:** every input at its default in the frozen file, except:

| Input | Value | Why |
|---|---|---|
| `Symbols` | the broker's gold symbol (`GOLDm#` at XM Micro) | only if the demo server names it differently |
| all 15 `InpRiskPct*` inputs (tiers 1–3, M5 to H4) | `0` | `RiskLots()` then returns `InpFixedLots` for every trade (code: `if(riskPct <= 0) return InpFixedLots;`), so P&L measures the signal, not the sizing |
| `InpFixedLots` | `0.20` | trend trades 0.20 lot; S2 reversal trades `0.20 × InpRevLotMult 0.5 = 0.10`, which stays at or above XM Micro's 0.1 minimum, so S2 keeps its intended half-size reversals |
| `InpTelegramToken`, `InpTelegramChatId` (F2 only) | empty | no trading effect; keeps demo alerts off the live chat |

Save each arm's input set as a `.set` file on the terminal and record its SHA-256 in the log; the `.set` files themselves are not committed (repo rule: no committed `.set` with credentials; these have none, but the rule is kept simple).

**Live arm L:** whatever is deployed. Its sizing and any later change are recorded, not controlled.

## 4. Dates

- **Start (t0):** 00:00 server time on the Monday after both demo arms are attached and their first `OnInit` log line is recorded. Trades opened before t0 are excluded. The author writes t0 into §9 when it happens.
- **Primary analysis date (T):** t0 + 26 weeks.
- **Minimum sample:** at least 30 closed F1T trend trades (the primary arm; F1 has more) (the JTA's guideline of about 30 signals). If F1T has fewer at T, the test extends in 4-week steps until it has 30, to at most t0 + 52 weeks. The simulator logged thousands of entries on 2023–2026 data [SIM, §74], so a 26-week window is expected to be enough; this rule only covers a surprise.
- **No early stopping for results.** The test stops early only for an operational reason (demo account expired or closed by the broker, broker change), logged in §8. Data up to the stop are analysed with the same rules and labelled "stopped early".
- **Interim look:** one, at the paper's submission (about 2027-03-09, PAPER-PLAN §5.4). It is reported as descriptive and interim. The hypothesis tests may be shown at the interim, labelled interim, but the confirmatory result is the one at T. Seeing the interim changes nothing in this protocol.

## 5. Data collected

Weekly (each Monday) and at T, for each arm:
1. The MT5 account history export (deals and positions, HTML or XLSX) from t0.
2. The `Experts` and `Journal` logs for the week.
3. A note of anything abnormal: terminal restarts, disconnections, broker messages, VPS deploys.

The exports contain account numbers, so they are **not** committed to this public repo. Each week the author commits a line to `research-paper/forward-test/LOG.md` with the date and the SHA-256 of each export file. That timestamps the data without publishing it; the full exports go in the replication package after the paper's decision, with account numbers removed.

## 6. Definitions

- **Trade:** one closed position, identified by its position id. A trend trade has a tier comment (`… M15`, `… M30`, `… H1`, `… H4`); an S2 reversal has its reversal comment (`RevComment()`). A position partly closed by the broker is one trade (match by position id, as notes §47 requires).
- **Net P&L of a trade:** profit + swap + commission, summed over all its deals.
- **Per-ounce P&L:** net P&L ÷ (volume in lots × contract size in oz), the contract size read from the symbol specification at t0. This is the fixed-lot metric of PAPER-PLAN §2.6, comparable with simulator `--fixed-lot` results.
- **Week:** Monday 00:00 to Friday close, server time. Weekly P&L is the sum of per-ounce P&L of trades **closed** in that week.
- **Tier groups:** low = M15 + M30, high = H1 + H4.

## 7. Hypotheses and tests (fixed in advance)

Significance level 5%, one-sided where a direction is stated. Confidence intervals and p-values come from a stationary block bootstrap (Politis and Romano 1994) on the weekly per-ounce P&L series, mean block length 4 weeks, 10,000 resamples, seed 20261208. Weeks with no closed trade count as zero.

| ID | Hypothesis | Statistic | Test |
|---|---|---|---|
| **H1T (primary)** | F1T (S1T, the gold-trend system) has a positive net edge out of sample | mean weekly per-ounce net P&L of F1T | bootstrap one-sided test of mean > 0 |
| H1 | F1 (S1) has a positive net edge out of sample | mean weekly per-ounce net P&L of F1 | bootstrap one-sided test of mean > 0 |
| H5 | The D1 trend requirement adds edge (S1T over S1) | mean weekly per-ounce net P&L, F1T minus F1 (paired by week) | bootstrap one-sided test of mean difference > 0 |
| H2 | F1's profit factor exceeds 1 | PF = gross per-ounce profit ÷ gross per-ounce loss of F1 trades | bootstrap 95% CI (resampling weeks); supported if the lower bound > 1 |
| H3 | In F1, the high tiers earn more per trade than the low tiers (Appendix A claim A3) | mean per-ounce P&L per trade, H1+H4 minus M15+M30 | bootstrap one-sided test of difference > 0 (weeks resampled, both groups together) |
| H4 | S2 adds edge over S1 out of sample | mean weekly per-ounce net P&L, F2 minus F1 (paired by week) | bootstrap one-sided test of mean difference > 0 |

H1T is the single confirmatory hypothesis. H1, H2, H3 and H5 are secondary and are reported in the first paper with Holm's correction across the four. (Before the trend-scope update of 2026-12-10, H1 was the primary hypothesis; the update was made before approval and before any forward data existed.) H4 belongs to the key-level paper (`FUTURE-PAPERS.md` B), where it is that paper's primary pre-registered hypothesis. No other hypothesis may be called "pre-registered" in the paper.

**Descriptive outputs (no test):** trade count, win rate, payoff ratio, per-tier tables, maximum drawdown in $/oz, average spread at entry, the share of F2 exits that were key-level TPs and the per-ounce P&L of F2's reversal trades, and for L the slippage per fill and any missed or failed orders. For each arm the frozen simulator (`FREEZE.md` §2, §6) is run on the same weeks with `--fixed-lot` (F1; F1T with `d1_all`) and the result is reported next to the demo result, as a forward check of the simulator.

**How results will be described:** the paper reports the H1T result whatever it is. A negative or non-significant H1T is reported as such; it is not replaced by a subperiod, a tier subset or a different metric.

## 8. Deviations

Any of these is logged in `research-paper/forward-test/LOG.md` with its date and time, and the affected weeks are marked:
- a demo terminal or EA restart, disconnection longer than one hour, or missed M1 bars;
- a different file, file hash, or input set on any arm (this ends the arm unless it is reversed within one trading day; the trades in between are excluded);
- a broker change to the symbol (contract size, minimum lot, trading hours) or the account;
- any deploy to the live VPS (arm L), with a `diff` of its trading logic against S2.

The primary analysis includes every trade of F1T (and, for the secondary hypotheses, F1) from t0 to T except trades excluded by these rules. A second analysis on all trades, with no exclusions, is reported alongside it.

## 9. Record of the start

| Field | Value |
|---|---|
| Protocol approved and merged (commit, date) | *(to fill)* |
| D1 broker server and account type (no account number) | *(to fill)* |
| D2 broker server and account type (no account number) | *(to fill)* |
| `GOLDm#` contract size, minimum lot, lot step at t0 | *(to fill)* |
| F1T `.set` SHA-256 / F1 `.set` SHA-256 / F2 `.set` SHA-256 | *(to fill)* |
| F1T, F1 and F2 first `OnInit` log time | *(to fill)* |
| F1T account (D1 beside F1, or D3) | *(to fill)* |
| t0 | *(to fill)* |
| T (t0 + 26 weeks) | *(to fill)* |

## 10. Amendments

None yet. An amendment states the date, what changes, why, and confirms that no forward data affected by the change had been looked at.

## Open points for the author before approval

1. A demo account at XM Ultra Low Micro for each of F1 (with F1T beside it, or F1T on its own D3) and F2, and the terminal they run on (the VPS terminal must not be restarted or stopped for this; a second terminal or the author's PC both work). This is open question Q7 in PAPER-PLAN §6.2.
2. Whether the protocol should also be posted outside the repo (for example as an OSF pre-registration) for an independent timestamp. A merged commit on a public GitHub repo already gives a dated record; OSF adds one the author cannot rewrite. For JTA's double-blind review, an OSF link would have to be anonymised (OSF supports view-only anonymous links).
3. The choices in §3 and §7 (the $10,000 balance, 0.20 lot, 26 weeks, 4-week bootstrap blocks) are the draft's proposals; change any of them now, not later.
