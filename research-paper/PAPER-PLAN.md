# Paper & Submission Plan — Bottom-Up Multi-Timeframe Ichimoku Bias Stack

**Version:** 1.1 · 2026-12-08 (target set to the Journal of Technical Analysis, user decision) · **Source repo:** `github.com/n30dyn4m1c/ichimoku-h4-m1-align` @ `609d37a` (master, 2026-12-08)
**Companion files:** `SPECS.md` (goal and success criteria), `TODO.md` (task list), `FREEZE.md` (S1/S2 hashes, R1 done 2026-12-08), `FORWARD-TEST-PROTOCOL.md` (pre-registration draft, rank-1 experiment). This plan is the primary deliverable named in SPECS.md.

**How to read it.** Section 1 is the one-page summary. Sections 2 to 5 are the working detail, in the order you will need them. Section 6 lists what is unknown and checks the plan against SPECS.md. Appendix A is the claim-traceability table, Appendix B the repo inconsistencies the paper must not inherit, and Appendix C the literature to cite.

**Number policy.** Every figure in this plan is copied from the repo, with its notes section (`§NN` = `experiments/EXPERIMENTAL-NOTES.md`) or file. A figure marked **[MT5]** comes from an MT5 Strategy Tester run the author did. **[SIM]** is the Python simulator `utilities/vps-sim/vpssim.py` (HistData M1, constant $0.30 spread, no swaps or slippage). **[USER]** is a user report with no artifact in the repo. Nothing here is a new measurement. Anything the paper needs that the repo does not have is listed in section 3 as "re-run" or "extract".

---

## 1. Executive summary

**What the paper should be.** Not "an EA that turned $100 into $14,000". That figure is a single compounded path [MT5, §47], it ruins the same account in 2024 [MT5, §50], and reviewers will reject it on sight. The defensible paper is:

> *A bottom-up, multi-timeframe Ichimoku entry rule on intraday gold: specification, ablation of its components, regime dependence of its edge, and the finding that position sizing, not the signal, decides survival.*

**Why this is publishable.** The repo already holds the unusual parts a reviewer wants and rarely gets:
1. A precise, open-source rule set (MQL5) with every design change dated and archived.
2. Component ablations on real ticks: dropping the M5 tier (§48), removing M1 from the chain (§54), tier subsets (§50), exit variants (§47).
3. A simulator calibrated to MT5 that reproduces a ruin date to the day and a year's P&L within 0.1% [§69].
4. A clean separation of signal edge (fixed-lot profit factor) from money management (equity-percentage bands), showing the live bands ruined 60% of rolling $100 starts while the fixed-lot edge was positive in 2024 to 2026 [SIM, §69, §74].
5. Honest negative results: no edge in 2023 [SIM], scalping exits do not pay [MT5, §47], kihon-time filters fail at intraday scale [§68].

**The main risk to the paper** is data snooping. About 86 experimental EAs, 18 archived builds, and six same-day revisions of the §75 key-level exit were all developed and judged on the same 2023 to 2026 gold data. No result in the repo is truly out of sample. The plan's first priority is therefore to manufacture genuine out-of-sample evidence that the repo has never touched: (a) gold 2010 to 2022 on the frozen rules, (b) other instruments, (c) a pre-registered forward test from the freeze date.

**Which system to write about.** Freeze two versions and never edit them during the study:
- **S1, the core system:** the live logic as of 2026-09-23 (M5 tier off, robustness pack, no key-level TP). File: `archives/ichimoku-h4-m1-vps-ea-archived20261201.mq5`. It is the only version with MT5 real-tick results for 2024, 2025 and 2026.
- **S2, the extension:** the current live VPS logic (S1 plus the §75 key-level TP and reversal), live since the 2026-12-02 deploy (§77). It has simulator results only and was never run in the MT5 tester (§76).

The paper's headline claims rest on S1. S2 goes in a clearly labelled extension section, or a follow-on paper.

**Venue (decided 2026-12-08 by the author): the CMT Association's *Journal of Technical Analysis* (JTA).** Practitioner readership, double-blind review, rolling submissions, no fee, 4 to 20 pages with statistical supplements encouraged. Its rules shape the plan: tests over at least one full market cycle, generally at least 30 signals, an anonymized manuscript, a link to the CMT Body of Knowledge, and recent data (see 5.1). Academic journals stay as fallbacks if JTA declines (section 5.1). Do not post an SSRN preprint before JTA's decision unless JTA confirms that a research white paper does not count as prior publication (its page says such papers are eligible; confirm).

**Realistic timeline:** submission-ready around mid-March 2027, about 14 weeks, if the out-of-sample and baseline runs in section 3 go as planned. The 20-page limit means the main text carries the core result and the rest goes in the statistical supplement.

---

## 2. Recommended paper outline

Working title: **"Bottom-Up Multi-Timeframe Ichimoku Alignment in Intraday Gold: Signal Edge, Regime Dependence and the Dominance of Position Sizing"**

Target length: **at most 20 pages** for JTA, aiming for 15 to 18, plus a statistical supplement. Page budget: introduction and literature 2; rule specification 4; evolution and ablations 2.5; out-of-sample, costs and regimes 4; sizing 2.5; live implementation, limitations and conclusion 2.

**JTA framing.** Write for a practitioner with a CMT background: use chart figures to show a chain aligning and a tier opening, explain each design choice as a trading idea first and a statistic second, and tie the method to CMT Body of Knowledge topics (Ichimoku, multi-timeframe analysis, trend following, risk management and position sizing, system testing). Keep the statistics in the main text to confidence intervals, a block bootstrap and one multiple-testing adjustment; put the deflated Sharpe ratio, SPA and PBO details in the supplement. JTA asks that charts and tables support the text rather than carry the argument.

### 2.1 Abstract (write last)
Four sentences: the rule; the data (XAUUSD M1 2010 to 2026 plus MT5 real ticks 2024 to 2026 plus forward test); the main findings stated as fixed-lot profit factors with confidence intervals and regime split; the sizing result. **No compounded dollar figures in the abstract.**

### 2.2 Introduction
- Motivation: multi-timeframe confirmation is widespread in practice and almost absent from the literature. Published Ichimoku tests use one timeframe and daily data (Deng et al. 2021, *IJFE*; Che-Ngoc et al. 2023, *Computational Economics*) and found the edge inconsistent across subperiods. Intraday technical rules on gold show weak or parameter-dependent predictability (Batten et al. 2018, *JIFMIM*).
- Gap: no study of a nested, bottom-up multi-timeframe Ichimoku rule; no study that separates signal edge from sizing for such a rule.
- Contributions (each must map to a result section):
  - C1. A formal specification of the bottom-up chain-plus-bias rule (section 2.4).
  - C2. Ablation evidence for each component (section 2.7).
  - C3. Out-of-sample and cross-asset evidence for the frozen rule, with costs and multiple-testing adjustment (section 2.8).
  - C4. The decomposition of outcomes into signal edge and money management, including ruin analysis (section 2.9).
  - C5. An open, calibrated simulator and full reproduction package.
- **Key claim to make cautiously:** "the entry rule shows a positive fixed-lot edge on gold in 2024 to 2026 that did not exist in 2023". Do not claim a general edge until the 2010 to 2022 and cross-asset runs exist.

### 2.3 Related literature (about 1.5 pages)
Four strands (Appendix C has the references):
1. Technical-rule profitability and data snooping (Brock, Lakonishok and LeBaron 1992; Sullivan, Timmermann and White 1999; White 2000; Hansen 2005; Park and Irwin 2007).
2. Ichimoku-specific studies (Deng et al. 2021; Che-Ngoc et al. 2023).
3. Trend-following and time-series momentum (Moskowitz, Ooi and Pedersen 2012; Hurst, Ooi and Pedersen 2017), which is the economic story for why a trend rule does well in a trending gold market.
4. Backtest overfitting and its corrections (Bailey and López de Prado 2014, deflated Sharpe ratio; Bailey et al. 2017, probability of backtest overfitting; Harvey and Liu 2015).
Optional fifth strand: risk-of-ruin and fixed-fraction sizing (Kelly 1956; Vince 1990; MacLean, Thorp and Ziemba 2011) to frame the sizing result.

### 2.4 The trading rule (methodology core; must be exact)
Write it as pseudo-code plus equations, derived **from the code, not from the README** (Appendix B lists where the README is wrong). Source: `ichimoku-h4-m1-vps-ea.mq5`, functions `CheckAlign` (L661), `ChainAligned`, `DailyAlign` (L732), `CloudBiasOK` (L787), `CloudBiasFarOK` (L808), `LevelCloudBiasOK` (L829), `H1BiasOK` (L857), `EntryBiasOK` (L895), entry loop around L2071.

Subsections:
1. **Ichimoku lines** (9/26/52) and the exact bar offsets: price-side values at the last closed bar; the chikou value is `close[1]`, compared with tenkan, kijun, the cloud and the candle high or low at its plotted position 26 bars back. Explain the `close[1]` choice and the buffer-offset pitfall it avoids (README "Chikou Span handling").
2. **Per-timeframe alignment** `A_tf ∈ {−1, 0, +1}`: price and chikou on the same side of tenkan, kijun and cloud, plus the chikou beyond the reference candle.
3. **The bottom-up chain:** tier `k` (M15, M30, H1, H4) is eligible in direction `d` iff `A_M1 = A_M5 = … = A_k = d`. M1 and M5 are chain rungs only (M5 tier off since 2026-09-23).
4. **Cloud-twist gate:** for S1 as deployed, Span A versus Span B at the far end of the projected cloud on the tier TF and the TF below. State plainly that the "M1-strict" current-plus-future rule is dormant because it only applied to the M5 tier (§48 promotion note; code L831 to L833). The system keeps its historical name; the paper should describe what runs.
5. **Bias gate:** H4 alignment grants direction; the H1 stand-in when H4 is flat (tiers up to M30 only, and H1's future cloud must agree); the D1 filter on the H4 tier.
6. **Tier selection:** largest eligible tier first. **Describe the actual behaviour:** a running tier is skipped and smaller tiers can open beside it, so positions stack (§74 audit finding 1: 2,970 of 4,091 simulated entries opened while another tier was running). Supersede closes smaller tiers only when a larger one opens.
7. **Exits:** kumo-edge touch on the tier TF, checked at each closed M1 bar; break-even (1 ATR, 0.5 on H1/H4, + 15 points); chandelier trail (spike-gated on M15/M30); the 8 × ATR disaster stop.
8. **Sizing:** equity-percentage bands per tier (Table: 1/5/10/20%, halved above $7k, cut to 0.1/0.2/1/2% above $13k) on a 2 × ATR reference distance, capped at 80% of free margin, minimum lot 0.1 on XM Micro.
9. **Execution model:** once per closed M1 bar; spread cap 60 points.
10. **S2 additions** (only in the extension section): key-level TP at H4/D1/W1/MN1 lines ≥ 1 ATR away, late-candle hold, H4+D1 hold, re-entry lock until the line's own TF closes beyond the line, first-touch reversal at half lots (§75 and live header).

**Figure 1:** schematic of the chain, the bias gate and tier selection. **Table 1:** full parameter list with defaults (copy from README "Configuration").

### 2.5 Design evolution (one page plus Table 2)
Present the evolution as the development history. It is also the honest disclosure of how many choices were made on the same data. Table 2 columns: date, change, motivation, evidence type at the time, archive file.

| Date | Change | Evidence at the time | Archive / source |
|---|---|---|---|
| 2026-04-21 to 08-14 | Top-down H4→M1 and H1→M1 alignment builds | none recorded in repo | `archives/*-archived20260811`, `-20260814`, `-20260818` |
| 2026-08-18 | Bottom-up chain plus H4 bias with H1 stand-in (§19, §20) | "very profitable" demo run [USER]; not backtested | `*-archived20260820` |
| 2026-08-20 | M1-strict cloud bias, third cloud-gate iteration (§26) | $100 → $14,000 Jan–Aug 2026 [USER] | `*-archived20260823` |
| 2026-08-23 | Robustness pack R2–R6, no logic change (§36) | code review | `*-archived20260923` |
| 2026-09-23 | M5 tier dropped (§47, §48) | real-tick A/B 2026 and 2025 [MT5] | `*-archived20261201` (= S1) |
| 2026-12-01/02 | §75 key-level TP and reversal merged, deployed 12-02 | simulator only [SIM] | current root (= S2) |

Also name the rejected branches the paper should mention briefly as negative results: scalp capture (§47), M5 tightening (§48), M5-base chain (§54), keep-tiers (§55), quarter disaster stop (§66, sim only), kihon time gates (§38, §67, §68), revamp safety set (§74, sim only), flat-level guard (§78, sim only), conservative H1+H4 fork (§80, sim only).

### 2.6 Data and evaluation protocol
- **Instruments and feeds:** XAUUSD from HistData M1 bid (simulator); XM `GOLDm#` real ticks via MT5 (reference); proposed second tick feed for cross-checks (section 3).
- **Periods:** development data = 2023-04 to 2026-11 (everything the repo touched). True holdout = 2010 to 2022 gold, other instruments, and forward data after the freeze date.
- **Costs:** constant $0.30 spread in the simulator; real spread in MT5 real-tick runs; swaps not modelled anywhere yet; XM Micro has no commission (verify, Q6).
- **Metrics, in order of importance:** (1) fixed-lot profit factor and mean P&L per trade in $/oz with bootstrap confidence intervals; (2) per-tier versions of the same; (3) trade count, win rate, payoff ratio, max drawdown in $/oz; (4) only then compounded-account outcomes, always as distributions over rolling start dates (the §69/§74 `roll` design), never a single path.
- **Statistical tests** (section 3.4 has the full list): stationary block bootstrap; deflated Sharpe ratio with the trial count disclosed; Hansen's SPA or White's Reality Check over the family of variants; probability of backtest overfitting via CSCV; placebo and random-entry baselines.
- **Simulator validity:** report the calibration table from §69 (2024 ruin date matched; 2025 +$14,658 vs MT5 +$14,646) and the known failure (2026 compounded path +$1,396 vs MT5 +$13,295, while tier PFs at a fixed lot agree). This is why fixed-lot metrics are primary.

### 2.7 Results I — component ablations (development data, clearly labelled in-sample)
Use only **[MT5]** numbers here, and re-run where noted.

| Ablation | Repo result | Status |
|---|---|---|
| Drop M5 tier | Account PF 1.38 → 1.52 (2026 to 09-19), 1.88 → 2.03 (2025); net within ±2%; 40–47% fewer trades [MT5, §48] | Supported. Re-run at fixed lot for the paper. |
| M1 removed from the chain (M5 base) | 2026: about a third more trades, PF 1.52 → 1.36, drawdown 44% → 63%; 2025 drawdown 96% [MT5, §54] | Supported. Re-run at fixed lot. |
| Tier subsets | H4 and H1 profitable all three years; M30 and M15 lost in 2024 [MT5, §50] | Supported. |
| Scalp / partial exits | Net within ±3%, drawdown up [MT5, §47] | Supported (negative result). |
| H1 stand-in off (`H1BIAS_OFF`) | **No run recorded** | Must run. |
| D1 filter off | **No run recorded** for the live system | Must run. |
| Cloud-twist gate off / current+future / far-only | Iterations chosen by [USER] reports only (§26 to §29) | Must run. |
| Top-down alignment (archived 2026-08-18 build) vs bottom-up | **No head-to-head recorded** | Must run. This is the paper's central comparison. |
| Kumo-close vs kumo-touch exit | Not A/B'd (§19 caveat) | Should run. |

**Key claims for this section (conditional on the runs):**
- "Requiring M1 agreement at the foot of the chain filters weak entries rather than delaying good ones" (§54).
- "Edge rises with the tier's timeframe; the smallest tiers carry most of the trades and the least edge" (§47, §50; per-tier PF table).
- "Bottom-up beats top-down" is **not** yet supported by any recorded result. Write it only if the head-to-head supports it.

### 2.8 Results II — out-of-sample, cross-asset, costs and regimes
This is the section that decides acceptance. It does not exist yet; everything in it is a re-run (section 3).
- Gold 2010 to 2022, frozen S1, fixed lot: per-year and per-tier PF with confidence intervals.
- Development period for comparison: fixed-lot PF 0.95 (2023 Apr–Dec), 1.05 (2024), 1.41 (2025), 1.46 (2026) [SIM, §69].
- Cross-asset: the same frozen rules on silver, at least two FX majors and one equity index (or BTC, with §35's warning about weekend structure).
- Cost sensitivity: spread from $0.20 to $1.00, slippage 0 to 2 ticks, swaps on. Report the break-even spread. A rough upper bound from repo numbers: average net P&L is about $1.65/oz per trade at a $0.30 spread [SIM, §80 table], which implies a break-even round-trip cost near $1.95/oz. **Recompute it properly; do not quote this back-of-envelope figure.**
- Regime analysis: split by gold trend regime (e.g. 200-day slope or a TSMOM sign) and realised volatility terciles. Hypothesis to test: the edge is concentrated in strong trending regimes (2025–26 gold rally), consistent with 2023's PF below 1.
- Baselines (all on identical data and costs): buy-and-hold gold; a single-timeframe Ichimoku rule in the style of Deng et al. (2021); the archived top-down build; a moving-average or TSMOM rule; random entries with the same exits and holding-time distribution.

### 2.9 Results III — position sizing and survival
Present this as a separate finding, because it is the paper's most robust and most practical result.
- Live bands: 60% of rolling $100 starts ruined within 12 months; 9% of $1,000 starts; 0% of $10,000 starts [SIM, §69].
- Realised loss versus nominal risk: H4 losers cost a median 34% and up to 63% of equity against a nominal 20%, because sizing uses 2 × ATR while exits sit at the cloud or 8 × ATR [SIM, §74 risk-model table].
- Stacked tiers: positions open together and lose together (2026-06-30: H4, H1 and M30 short within three minutes, −34% of equity) [SIM, §69].
- Risk scaling: halving every band removed ruin in all 65 starts [SIM, §69]; the §74 recommended set (size on cloud distance, 30% open-risk cap, drawdown cut, daily and weekly limits, Friday flat) produced no ruin across 67 starts with median max drawdown 28% at × 0.5 [SIM, §74]. Walk-forward and Monte Carlo results in §74 support Friday-flat and the daily limit; the open-risk cap and drawdown cut are risk dials with no single best value.
- Minimum-lot effect: at $100 the 0.1-lot floor forces trades above the nominal risk (§50, §74 finding 10).
- **MT5 check needed:** these are simulator results. Re-run the key rows in MT5 real ticks (2024, 2025, 2026 at × 1.0, × 0.5 and tier-3 bands) before the paper relies on them.

### 2.10 Live implementation (short, honest)
- What can be said: the system runs on a Wine/systemd VPS; the deploy and monitoring setup; a five-day outage from a MetaTrader auto-update (2026-09-18 to 09-23) and its fix (README "The VPS host"). This is useful implementation-risk material.
- What cannot yet be said: any live performance. The repo holds no live statement. The only live data point is a user statement that the live balance was $100 on 2026-10-06 (§69). Live trading spans at least three code versions.
- Plan: export the full MT5 account history, map each trade to the deployed version by date, and report live-versus-simulated slippage and fills for the same periods (implementation shortfall). From the freeze date, report the forward test as pre-registered out-of-sample evidence.

### 2.11 Extension: the key-level exit (S2)
Report the §75 results as in-sample findings with the placebo test: fixed-lot PF 1.28 → 1.48 with the line-TF re-entry lock, while lines shifted by 1% still gave 1.36 to 1.47, so most of the gain is the waiting rule, not the exact level [SIM, §75]. State that it was tuned in six same-day revisions on the development data and has not been run in MT5. Its true test is the forward period. If space is short, move it to a follow-on paper.

### 2.12 Discussion, limitations, conclusion
Limitations to state up front: one instrument for development; one broker; constant-spread simulation; no swaps; heavy iteration on the same data; compounded results are path-dependent; live record is short and multi-version. Conclusion: the signal's contribution, the regime dependence, and the sizing lesson.

### 2.13 Reproducibility statement and appendices
- Tag the repo at the frozen commit; archive it on Zenodo for a DOI. Include the exact S1 and S2 source files, the simulator, `validate.py`, run scripts, and result tables. Market data cannot be redistributed (HistData and broker terms); give download scripts (`download.py`) and checksums.
- Online appendix: full parameter table, every variant tried with its outcome (supports the multiple-testing disclosure), per-year per-tier tables, calibration tables.

---

## 3. Evidence and data requirements

### 3.1 Extract from the repo (no new runs)
| # | Item | Source |
|---|---|---|
| E1 | MT5 real-tick tables: 2026 live vs variants; 2025 out-of-sample | §47, §48 |
| E2 | Tier-subset table 2024/2025/2026 at $100 and 2024 at $10k | §50 |
| E3 | M5-base comparison and per-tier PFs | §54 |
| E4 | Simulator calibration and fixed-lot PFs 2023–2026 | §69 |
| E5 | Risk-model table, rolling-account tables, walk-forward and Monte Carlo | §74 and `utilities/vps-sim/results/2026-11-10-revamp/*.md` |
| E6 | Key-level edge, placebo and rolling tables | §75, `results/2026-11-27-keylevels/*.md` |
| E7 | Variant census: every experiment, its date, the data it was judged on, its verdict | notes §1–§80, README experiment table, `git log` |
| E8 | Design-evolution table with archive files | README "Archived Builds", AGENTS.md |
| E9 | MT5 tester report files (HTML/XML) behind E1–E3, if the author kept them | **Not in repo.** Ask the author (Q3). |

### 3.2 Re-run or new runs (ordered; P0 blocks submission)
| ID | Run | Tool | Priority |
|---|---|---|---|
| R1 | Freeze S1 and S2: tag the commit; record file hashes | git | P0 — hashes done (`FREEZE.md`); tag pending merge |
| R2 | S1 on gold 2010–2022, fixed 0.1 lot, per year and tier | `vpssim.py run --fixed-lot` (needs older HistData) | P0 |
| R3 | Baselines B1–B5 (buy-and-hold, single-TF Ichimoku, archived top-down build, TSMOM or MA rule, random entry with same exits) on 2010–2026 | port each into the simulator `sim()` (README says other EAs need a port) | P0 |
| R4 | Ablations listed as "must run" in 2.7 (H1 stand-in off, D1 off, cloud gate variants, top-down) at fixed lot, 2010–2026 | simulator flags plus small ports | P0 |
| R5 | Cost grid: spread $0.20–$1.00, slippage 0–2 ticks, swaps on (add a swap model) | simulator extension | P0 |
| R6 | Statistical pack (section 3.4) on R2–R5 output | new Python, e.g. `utilities/paper/stats.py` | P0 |
| R7 | MT5 real-tick confirmations: S1 fixed lot 2024/2025/2026; ablation headline rows; sizing headline rows | MT5 tester (author's machine) | P0 |
| R8 | Cross-asset: S1 frozen on silver, EURUSD, USDJPY, one index | simulator (data download) plus MT5 spot checks | P1 |
| R9 | Second data feed cross-check (e.g. Dukascopy ticks with real bid/ask) for 2023–2026 | new loader | P1 |
| R10 | Live statement export and version mapping; implementation shortfall | MT5 account history from the author | P1 |
| R11 | Forward test log from the freeze date (paper or live), weekly snapshot | VPS plus a script | P1 (starts now, runs through revision) |
| R12 | S2 in MT5 tester 2024–2026 with `InpRevEnabled` on and off | MT5 | P2 |
| R13 | Sensitivity of Ichimoku periods (9/26/52 vs nearby) as a robustness surface, not a tuning step | simulator | P2 |

### 3.3 What every results table must show
Period, instrument, feed, cost assumptions, fixed-lot or compounded, trade count, PF with 95% CI, mean $/oz per trade with CI, max drawdown, and whether the period was used during development.

### 3.4 Statistical and robustness checks (minimum set)
1. **Stationary block bootstrap** (Politis and Romano 1994) on daily or weekly P&L for CIs on PF, mean return and Sharpe. Weekly blocks keep the clustering §74 identified.
2. **Deflated Sharpe ratio** (Bailey and López de Prado 2014). Use an honest trial count: at least the number of distinct variants evaluated on this data (86 experimental EAs plus simulator configurations; the census E7 gives the number).
3. **Reality Check / SPA** (White 2000; Hansen 2005) over the family of variants that can be re-run in the simulator, against the buy-and-hold and random-entry benchmarks.
4. **Probability of backtest overfitting** via combinatorially symmetric cross-validation (Bailey et al. 2017) across the same variant family.
5. **Placebos:** random entries with matched holding times and direction mix; Ichimoku periods shifted; time-shifted higher-timeframe data (breaks real alignment while keeping its frequency).
6. **Subperiod stability:** per-year and per-regime PFs; a simple structural-break test on rolling PF.
7. **Bias checks:** no look-ahead (the simulator uses closed bars; document the higher-timeframe bar mapping and the HistData New York timestamp conversion noted in the README); survivorship is not an issue for a single commodity.

---

## 4. Prioritized future experiments

Scored by value to the paper (V), feasibility in the existing tooling (F) and cost. P0 items are already in section 3. These are the next ones.

| Rank | Experiment | Why | Tooling | V/F |
|---|---|---|---|---|
| 1 | **Pre-registered forward test of frozen S1 and S2** from 2026-12-08, with a written protocol (rules, metrics, stopping rule) posted publicly before data accrue (e.g. an OSF pre-registration or a dated commit) | The only evidence reviewers cannot attribute to snooping | VPS demo account plus logging | High / High |
| 2 | **Bottom-up vs top-down head-to-head** at matched costs | The paper's core novelty claim currently has no number | archived build port | High / Medium |
| 3 | **Regime-conditioned edge** (trend strength, volatility, session) | Explains 2023 vs 2025–26 and makes the result economic, not lucky | simulator plus labels | High / High |
| 4 | **Sizing on the real exit distance** (§74 #2) in MT5 | Converts the strongest simulator finding into a reference result | §74 revamp EA in MT5 | High / Medium |
| 5 | **Volatility-targeted sizing** (risk per trade scaled by realised volatility) vs fixed bands | Standard in trend-following literature; a natural referee request | simulator | Medium / High |
| 6 | **Conservative H1+H4 system** (§80: fixed-lot PF 1.96 vs 1.42 [SIM]) | Strong but chosen after seeing tier results; test only on holdout data | simulator, MT5 | Medium / High |
| 7 | **Key-level re-entry lock alone** (without TP or reversal) | §75 placebo says the lock carries the gain; isolate it | simulator | Medium / High |
| 8 | **Multi-asset portfolio** of the frozen rule | Diversification is a common referee question for single-asset papers | simulator | Medium / Medium |
| 9 | **Machine-readable spec plus Python reference implementation** with unit tests and CI | Needed for JOSS and for reviewers to trust the port | Python | Medium / Medium |
| 10 | Kumo-dwell kihon breakout on D1 (§67) as its own short paper | The only kihon-time result with an edge against placebos; separate topic | existing scripts | Low for this paper |

Do not spend time on: new tiers (M1/M2 scalping, §39–§45 already negative or unrecorded), more §75 revisions on development data, or any change to the production files.

---

## 5. Journal submission plan

### 5.1 Ranked venues
**Primary target (author's choice, 2026-12-08): P1, the Journal of Technical Analysis.** The academic journals below are fallbacks, in order, if JTA declines.

JTA requirements to meet (from its submission page, checked 2026-12-08):
- Tests over at least one full market cycle and generally at least 30 signals. The trade counts per tier are in the hundreds to thousands, so the signal count is met; "full market cycle" is the reason the 2010 to 2022 gold run (R2), which covers a full bear and bull cycle, is now essential.
- "Test data must end no later than one year before the submission deadline" — read literally, the data must end within a year of submission, i.e. be recent. Ask the editor to confirm the meaning before submitting.
- 4 to 20 pages; statistical supplements encouraged; charts and tables support the text.
- Fully anonymized: no names, repo URLs, broker account details, or acknowledgements in the text, footnotes or supplement. Cite the code as "available from the author" or via an anonymized mirror during review, and restore the public repo link on acceptance.
- Work already published commercially is not eligible; research white papers are. Do not publish the plan or results on commercial sites before the decision.
- Authors keep copyright and sign a waiver. Submit through the CMT Association's Submittable page (free account).

| Rank | Venue | Fit | Notes to verify before submitting |
|---|---|---|---|
| A1 (fallback) | ***Computational Economics*** (Springer) | Published an Ichimoku trading-rule study (Che-Ngoc et al. 2023); values simulation and computational method, which matches C5 | Check scope page, word limits, APC for open access (optional) |
| A2 | ***International Journal of Finance & Economics*** (Wiley) | Published Deng et al. (2021), the main Ichimoku precedent | Higher bar on economic contribution; the regime and sizing sections carry it |
| A3 | ***Journal of Risk and Financial Management*** (MDPI, open access) | Broad scope, fast review, has run technical-analysis special issues | APC CHF 1,600 per accepted paper (MDPI page, checked 2026-12-08). Fast, but lower prestige |
| A4 (stretch) | *Journal of International Financial Markets, Institutions & Money*; *Finance Research Letters*; *Quantitative Finance* | Intraday precious-metal rules appeared in JIFMIM (Batten et al. 2018) | High desk-reject risk for a single-asset EA paper without strong OOS |
| **P1 (primary)** | ***Journal of Technical Analysis*** (CMT Association) | Practitioner, double-blind, rolling deadlines, no fee; 4–20 pages; wants at least one full market cycle and ≥ 30 signals; anonymized manuscript | Its page says test data must end no later than one year before the deadline; confirm the exact meaning with the editor |
| P2 | *IFTA Journal* | Practitioner; the 2028 edition's call is released in 2027 | Read the call and style guide when released |
| S1 | ***Journal of Open Source Software*** (companion) | For the simulator and validation harness, not the trading result | Repo must be public > 6 months (it has been since 2026-04-21), and single-author projects need tests and CI |
| Pre | SSRN, then arXiv q-fin.TR | Establishes priority, gets feedback | arXiv may require an endorsement for a first submission in that category |

**Do not submit the same paper to an academic journal and JTA at the same time.** JTA first; move to A1 only after a JTA rejection, revising to academic length and adding the full statistics to the main text. A JOSS software paper is a separate, compatible publication. The CMT Association's Charles H. Dow Award has run in past years; check whether a 2027 round is open and whether a JTA submission can also be entered.

### 5.2 Expected reviewer objections and the answer to each
| Objection | Answer the paper must contain |
|---|---|
| Data snooping: many variants on the same data | Variant census, DSR, SPA, PBO; 2010–2022 holdout; cross-asset; pre-registered forward test |
| Single instrument in a historic gold bull market | Regime analysis; buy-and-hold and TSMOM baselines; cross-asset runs; 2023 negative result reported |
| Costs and execution unrealistic | Real-tick MT5 confirmation; cost grid with break-even spread; swaps modelled; live implementation shortfall |
| Compounded returns are meaningless | Fixed-lot metrics primary; rolling-start distributions; no headline dollar figures |
| Simulator not trustworthy | Calibration table, including the known 2026 compounded divergence; MT5 confirmation of headline rows |
| Ichimoku is folklore | Treat it as a specified rule; placebo with shifted periods; cite prior Ichimoku studies |
| No economic explanation | Link to trend-following and time-series momentum; regime conditioning |
| Code is MQL5, not reproducible | Python reference implementation and simulator; Zenodo DOI; data download scripts |
| Author-run live account, conflict of interest | Disclose; present live data as implementation evidence only |
| Risky sizing promotes gambling | Frame the sizing section as a cautionary result; strong disclaimer |

### 5.3 Submission checklist
- [ ] Frozen versions S1, S2 tagged; hashes in the paper
- [ ] All P0 runs (R1–R7) done; every table carries the fields in 3.3
- [ ] Variant census and multiple-testing section complete
- [ ] Figures: system schematic; equity at fixed lot with drawdown; per-tier PF by year; cost sensitivity curve; rolling-start ruin distribution; regime chart
- [ ] Replication package on Zenodo; README in the package explains how to reproduce each table
- [ ] Disclaimers: not investment advice; author trades the system
- [ ] AI-assistance disclosure (most journals now require one; the repo's development used AI assistance)
- [ ] Anonymized version (JTA and most double-blind journals): remove repo links and names, or use an anonymized mirror
- [ ] Cover letter naming the contribution, the out-of-sample design and the open code
- [ ] No preprint before JTA's decision, unless the editor confirms it is allowed

### 5.4 Timeline (from 2026-12-08)
| Weeks | Dates (approx.) | Work |
|---|---|---|
| 1 | Dec 8–14 | Freeze S1/S2 (R1); write and post the forward-test protocol (experiment 1); answer open questions Q1–Q6 |
| 2–6 | Dec 15 – Jan 18 | Data download 2010–2022 and cross-asset; baselines and ablations ports (R2–R4); cost and swap model (R5) |
| 7–9 | Jan 19 – Feb 8 | Statistical pack (R6); regime analysis; variant census (E7) |
| 8–11 | Jan 26 – Feb 22 | MT5 real-tick confirmations on the author's machine (R7) |
| 10–13 | Feb 9 – Mar 8 | Write sections 2.4–2.10 to the 20-page budget; chart figures; statistical supplement |
| 14 | Mar 9–15 | Internal review against section 5.2; anonymize; confirm the data-recency rule and preprint policy with the JTA editor |
| 15 | about Mar 16, 2027 | Submit on Submittable |
| — | to Jun 2027 | Forward test reaches 6 months; add it if the editor asks for revisions |

JTA assigns papers to the next issue not already under review, so the publication date depends on its issue calendar; ask the editor when submitting.

### 5.5 Risks and mitigations
| Risk | Mitigation |
|---|---|
| 2010–2022 shows no edge | Still publishable as an honest regime-dependent result; reframe around sizing and the methodology of separating signal from sizing |
| HistData blocked from the cloud sandbox (has happened, AGENTS.md) | Download on the author's machine or VPS; commit checksums, not data |
| MT5 tester time on the author's machine | Batch runs; prioritise the R7 headline rows |
| Live account loss or change during the study | The paper does not depend on live P&L; keep the forward test on a demo account as well |
| A production change mid-study | The study uses frozen tags; record any VPS deploy in the forward-test log |
| Desk rejection at A1/A2 | Fall back to A3 within two weeks, with reviewer comments addressed |

---

## 6. Assumptions, open questions and self-check

### 6.1 Assumptions made in this plan
1. Target venue is the Journal of Technical Analysis (author's decision, 2026-12-08); academic journals are fallbacks.
2. The author can run the MT5 tester for the R7 confirmations and can download HistData on their own machine.
3. The system studied is frozen; the live EA may keep evolving, but the paper does not follow it.
4. HistData has XAUUSD M1 for 2010–2022 in the same format `download.py` handles (to be checked).
5. XM Micro charges no commission on `GOLDm#` (spread only).

### 6.2 Open questions for the author
- **Q1.** ~~Academic or practitioner track?~~ Decided 2026-12-08: JTA.
- **Q2.** Will you share the live MT5 account history (statement export) since the first live deploy, and the list of deploy dates?
- **Q3.** Do you still have the MT5 tester report files behind §47, §48, §50, §54?
- **Q4.** Should the paper name the broker (XM) and the account type, or describe them generically?
- **Q5.** Single-author, or would you add a co-author with an academic affiliation (it helps at A1/A2)?
- **Q6.** Swap rates and commission on your account for `GOLDm#`.
- **Q7.** Is a demo account available for the pre-registered forward test alongside the live one?

### 6.3 Data gaps
No live trade log; no MT5 runs for 2023 or earlier; no MT5 run of S2; no ablation for the H1 stand-in, D1 filter, cloud-gate variants or top-down vs bottom-up; no cross-asset results except an untested BTC fork (§35); no swap or slippage model; one data feed; the "$100 → $14,000" and "very profitable" figures are user reports whose runs are not in the repo (the MT5 reproduction in §47 is the citable number).

### 6.4 Self-check against SPECS.md success criteria
| Criterion | Met? | Where |
|---|---|---|
| Self-contained, executable without further direction | Yes, given answers to Q1–Q7; every task has a tool and priority | §3.2, §5.4 |
| Methodology, evolution and claims precise and traceable | Yes; claims table and code line references; README errors listed | §2.4, §2.5, App. A, App. B |
| Overfitting, costs, regimes, statistics, OOS and live evidence handled | Yes | §2.6–2.10, §3.4 |
| Future experiments prioritised and feasible | Yes | §4 |
| Realistic journal plan with reviewer objections | Yes; JTA chosen, its rules built into §2 and §5; items to verify flagged | §5 |
| Assumptions, uncertainties and missing data explicit | Yes | §6.1–6.3 |
| Progressive disclosure, reusable across sessions | Yes; summary first, appendices last; TODO.md tracks state | whole document |
| No invented metrics | Yes; every number carries a source tag; the one derived figure (break-even cost) is marked "recompute" | whole document |

---

## Appendix A — Claim traceability

| # | Claim the paper may make | Evidence | Status |
|---|---|---|---|
| A1 | Dropping the M5 tier raised PF at unchanged net | §48 [MT5] | Supported in-sample (2026) and on 2025 |
| A2 | M1 at the chain's foot filters weak entries | §54 [MT5] | Supported in-sample |
| A3 | Higher tiers carry more edge per trade | §47, §50 [MT5]; §69 [SIM] | Supported, with 2024 exceptions for M15/M30 |
| A4 | The entry edge is regime-dependent (none in 2023) | §69 [SIM] | Needs MT5 2023 and 2010–2022 runs |
| A5 | Live sizing, not the signal, caused ruin | §69, §74 [SIM]; §50 2024 ruin [MT5] | Partly supported; needs MT5 sizing runs |
| A6 | Realised losses exceed nominal risk by up to about 3× | §74 [SIM] | Needs MT5 confirmation |
| A7 | Scalping exits do not add value | §47 [MT5] | Supported |
| A8 | The key-level gain comes mostly from the re-entry lock | §75 [SIM] placebo | In-sample only; tuned on the same data |
| A9 | Bottom-up beats top-down | none | **Unsupported; must run** |
| A10 | H1 stand-in improves the system | none | **Unsupported; must run** |
| A11 | $100 → about $13,500 in 2026 to 09-19 | §47 [MT5] ($13,681 one-minute OHLC; $13,464 real ticks) | True but a single compounded path; do not headline |
| A12 | The simulator reproduces MT5 | §69 | Supported for 2024–25 and fixed-lot 2026; fails for compounded 2026 |

## Appendix B — Repo inconsistencies the paper must not inherit
1. **README "Cloud bias gate"** says the gate checks current and future cloud on the tier TF and the one below. The code checks only the future cloud on both, except M1 below the M5 tier (L829–833), which no longer trades. The "M1-strict" rule is dormant in the deployed configuration.
2. **README `CheckAlign` offset table** lists the price-side cloud read at shift `sh + Kijun`; the code reads Senkou buffers at shift `sh` (1) for the price-side cloud and `chShift` for the chikou-side cloud, and `1 − Kijun` for the far future cloud. Describe the code's offsets and confirm their semantics against MT5's shifted-buffer indexing.
3. **"One position per symbol"** appears in docs and the header, but tiers stack (§74 finding 1).
4. **Live header says "No entry stop loss"**, but the 8 × ATR disaster stop has been on since 2026-08-23 (§74 finding 15).
5. **README callout says the §75 merge was "not compiled in MetaEditor"**; the VPS build including it was compiled and deployed on 2026-12-02 (§77). It has still never been run in the MT5 tester.
6. **"$100 → $14,000"** is a user report; the reproducible MT5 numbers are in §47.

## Appendix C — References to collect
- Bailey, D. H., Borwein, J., López de Prado, M. and Zhu, Q. J. (2017). The probability of backtest overfitting. *Journal of Computational Finance*.
- Bailey, D. H. and López de Prado, M. (2014). The deflated Sharpe ratio. *Journal of Portfolio Management*.
- Batten, J. A., Lucey, B. M., McGroarty, F., Peat, M. and Urquhart, A. (2018). Does intraday technical trading have predictive power in precious metal markets? *JIFMIM* 52, 102–113.
- Brock, W., Lakonishok, J. and LeBaron, B. (1992). Simple technical trading rules and the stochastic properties of stock returns. *Journal of Finance*.
- Che-Ngoc, H., Do-Thi, N. and Nguyen-Trang, T. (2023). Profitability of Ichimoku-based trading rule in Vietnam stock market in the context of the COVID-19 outbreak. *Computational Economics* 62(4), 1781–1799.
- Deng, S., Yu, H., Wei, C., Yang, T. and Tatsuro, S. (2021). The profitability of Ichimoku Kinkohyo based trading rules in stock markets and FX markets. *IJFE* 26(4), 5321–5336.
- Hansen, P. R. (2005). A test for superior predictive ability. *Journal of Business & Economic Statistics*.
- Harvey, C. R. and Liu, Y. (2015). Backtesting. *Journal of Portfolio Management*.
- Hurst, B., Ooi, Y. H. and Pedersen, L. H. (2017). A century of evidence on trend-following investing. *Journal of Portfolio Management*.
- Moskowitz, T., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics*.
- Park, C.-H. and Irwin, S. H. (2007). What do we know about the profitability of technical analysis? *Journal of Economic Surveys*.
- Politis, D. N. and Romano, J. P. (1994). The stationary bootstrap. *JASA*.
- Sullivan, R., Timmermann, A. and White, H. (1999). Data-snooping, technical trading rule performance, and the bootstrap. *Journal of Finance*.
- White, H. (2000). A reality check for data snooping. *Econometrica*.
- Ichimoku background: Patel, *Trading with Ichimoku Clouds* (Wiley); Elliott, *Ichimoku Charts* (Harriman House); `ICHIMOKU-THEORIES.md` §8.

Verify every citation's details against the publisher before submission; the Ichimoku and Batten entries were checked on RePEc on 2026-12-08, the others are from memory.

**Venue sources checked 2026-12-08:** [JTA submission page](https://cmtassociation.submittable.com/submit/189542/journal-of-technical-analysis-submission), [IFTA Journal](https://ifta.org/journal), [JRFM APC](https://www.mdpi.com/journal/jrfm/apc), [JOSS submitting](https://joss.readthedocs.io/en/latest/submitting.html), [Deng et al. 2021](https://ideas.repec.org/a/wly/ijfiec/v26y2021i4p5321-5336.html), [Che-Ngoc et al. 2023](https://ideas.repec.org/a/kap/compec/v62y2023i4d10.1007_s10614-022-10319-6.html), [Batten et al. 2018](https://ideas.repec.org/a/eee/intfin/v52y2018icp102-113.html).
