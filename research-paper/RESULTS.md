# RESULTS.md — Paper runs (phase 2: execution)

One entry per run, newest last. Every number here is **[SIM]** unless tagged otherwise: `utilities/vps-sim` on HistData M1 bid bars, constant spread, no swaps, no slippage, no intra-minute order. Simulator numbers are screening; MT5 real ticks are the reference (R7, author's machine). Full tables are in `results/<run-id>/summary.md`; the run's hashes are in its `meta.json`. Trade lists (`trades-*.csv`) are not committed (tens of MB). `utilities/paper/runs.py --run-id <id>` regenerates them from the same data.

## Provenance

- **Simulator.** `vpssim.py` no longer has the hash in `FREEZE.md` §2. Notes §80–§82 had already added switches before this phase started, and this phase adds four more: `td_top`, `no_h1s`, `no_d1` and `cloud_mode`, all off by default. FREEZE.md §2 requires the new hash and a check, so here they are. New hash: sha256 `059b7140dcfb906258b4dbb785726067de1b513fde483c3da28f536da166fb9d`, git blob `59ed261ab73091c8c3bef4ce949b678183fe1c10`.
- **Regression check (2026-12-09).** With every switch off, the current `vpssim.py` and the frozen one (`git show eb68f53:utilities/vps-sim/vpssim.py`, whose sha256 matches FREEZE.md) give **identical trade lists**: 26,604 trades, 2010-01-01 to 2026-12-01, fixed lot, $0.30 spread (`runs.py --regress`). Every S1 number below is therefore what the frozen simulator gives. The MT5 calibration (`vpssim.py calibrate`, notes §69) was not re-run: the default path is unchanged trade for trade.
- **Data.** HistData XAUUSD M1, downloaded 2026-12-09 with `download.py --from-year 2009 --out XAUUSD-long`: 6,189,770 bars, 2009-03-15 to 2026-11-13 (New York time), sha256 `548ab92ff3da2f56167a16451af4fb15e2e868c3cd1162561a633decb65e2602`. Each year from 2010 to 2022 has 346k–355k bars, with no gap over 3.5 days except weekends and holidays. Data-quality caveat: HistData's March–July 2023 files are thin, at 19k–23k bars a month against about 30k elsewhere. December 2026 is not published yet.
- **Definitions.** S1 = the simulator with every switch off (FREEZE.md S1). Lot fixed at 0.1 oz, P/L per oz. *Holdout* = trades opened 2010-01-01 to 2023-03-31, which the repo's design work never used. *Development* = trades opened from 2023-04-01. CIs come from a stationary block bootstrap over calendar weeks (mean block 4 weeks, 2,000 draws).

## Run 2026-12-09-r2r4 — R2 (S1 on the holdout) and R4 (ablations), $0.30 spread

| Variant | Holdout 2010–2023-03: trades, PF [95% CI], mean $/oz | Development 2023-04–2026-11: trades, PF [95% CI], mean $/oz |
|---|---|---|
| **S1** | 20,845 · **0.93 [0.87, 0.99]** · −0.13 | 5,759 · 1.28 [1.05, 1.57] · +1.19 |
| top-down (`td_top=5`) | 12,812 · 0.99 [0.89, 1.09] · −0.03 | 3,667 · 1.35 [1.05, 1.68] · +1.58 |
| H1 stand-in off | 14,859 · 0.96 [0.88, 1.05] · −0.07 | 4,235 · 1.33 [1.04, 1.67] · +1.40 |
| D1 filter off | 21,800 · 0.93 [0.87, 1.00] · −0.13 | 5,912 · 1.30 [1.07, 1.58] · +1.30 |
| cloud gate off | 23,462 · 0.91 [0.85, 0.97] · −0.16 | 6,429 · 1.25 [1.04, 1.51] · +1.06 |
| cloud gate, tier TF only | 21,694 · 0.92 [0.86, 0.98] · −0.14 | 6,027 · 1.28 [1.05, 1.56] · +1.17 |
| cloud gate, current + future | 12,067 · 0.96 [0.88, 1.04] · −0.07 | 3,671 · 1.31 [1.03, 1.64] · +1.39 |
| no M1 in the chain (M5 base, §54) | 27,132 · 0.91 [0.85, 0.96] · −0.16 | 7,508 · 1.23 [1.04, 1.47] · +0.93 |

S1 by year (PF): 2010 0.74 · 2011 1.11 · 2012 0.90 · 2013 1.06 · 2014 0.87 · 2015 0.81 · 2016 1.09 · 2017 0.91 · 2018 0.84 · 2019 0.90 · 2020 0.86 · 2021 0.85 · 2022 1.01 · 2023 0.97 · 2024 1.05 · 2025 1.41 · 2026 1.34. The development-period years match notes §69: 2023 0.95, 2024 1.05, 2025 1.41 and 2026 1.46. That run started in 2023-04 and ended earlier in 2026.

S1 by tier, holdout (PF, trades): H4 1.20 [0.89, 1.66], 647 · H1 0.97, 3,256 · M30 0.93, 6,619 · M15 0.87 [0.82, 0.92], 10,323.

## Run 2026-12-09-r2r4-spread0 — the same with no spread (gross signal)

| Variant | Holdout PF [95% CI], mean $/oz | Development PF [95% CI], mean $/oz |
|---|---|---|
| S1 | 1.10 [1.03, 1.18] · +0.17 | 1.35 [1.12, 1.65] · +1.44 |
| top-down | 1.17 [1.06, 1.29] · +0.28 | 1.43 [1.12, 1.77] · +1.85 |

## What these runs say (for PAPER-PLAN §2.7–2.8 and Appendix A)

1. **On the holdout, S1 has no net edge at a $0.30 spread.** Its PF of 0.93 has a CI just below 1, and 9 of the 13 holdout years are below 1. The positive fixed-lot edge exists only in 2025–2026, the gold rally, which is the data the system was designed on. Claim A4 (the edge depends on the regime) is now supported on 13 more years of data: the edge does not hold up outside 2025–26.
2. **Before costs, the signal does carry a small edge on the holdout:** PF 1.10 [1.03, 1.18], +$0.17/oz per trade. That is smaller than a $0.30 round-trip spread. The holdout break-even spread is therefore roughly $0.15–0.20 (R5 computes it properly). 2010–2022 gold traded near $1,100–2,000, so a fixed $0.30 is a larger share of price than in 2025–26. The real retail spreads of that era were probably not lower. R5 should model spread in proportion to price as well as constant.
3. **Bottom-up versus top-down (A9): bottom-up does not win.** Top-down has a higher PF in both periods and both cost settings (holdout 0.99 vs 0.93, development 1.35 vs 1.28), with fewer trades. The CIs overlap heavily, so "top-down is better" is not established either. A paired test on the same weeks is the next step (R6).
4. **In this system the two models differ only on the M15 and M30 tiers.** For the H1 and H4 tiers, S1's gates (chain M1..tier plus H4 aligned) already demand full M1→H4 agreement, so `td_top` changes nothing there: the H1 and H4 trades are identical. Top-down drops about half the M15 and M30 trades: the ones where H1 disagrees, and those opened through the H1 stand-in. Those dropped trades are the losing ones (holdout M15 PF 0.87 → 0.94, M30 0.93 → 0.97). The paper's comparison is really "do the lowest tiers need H1 agreement", and it should be framed that way.
5. **Ablations.** Two components help in both periods: the cloud gate, since turning it off lowers PF in both, and M1 at the chain's foot, since the M5 base lowers PF in both (A2 holds on the holdout too). Two do not help in either period: the D1 filter, whose removal changes little, and the H1 stand-in, whose removal raises PF in both periods (A10 is **not supported**). The stricter "current + future" cloud gate raises PF in both periods.
6. **Every variant has PF ≤ 1.0 on the holdout at $0.30.** The whole family has no net edge there. That stands against the reading that one variant was simply unlucky.

These are simulator results on one feed and should be confirmed: MT5 real ticks on a sample holdout year (R7) and a second feed (R9).

## Consequences for the plan (not yet decided; the author decides)

- The paper's headline cannot be "a profitable bottom-up rule". The data supports a different one: *a multi-timeframe Ichimoku alignment rule whose gross edge is small and positive over 2010–2026, disappears after realistic costs except in the 2025–26 gold trend, and is not improved by building the chain bottom-up rather than top-down.* That is a publishable, honest negative or regime-dependent result for JTA (PAPER-PLAN §5.5 already names it as the fallback). It is a change of thesis, and the author should decide it.
- R3 (baselines, especially TSMOM and buy-and-hold) and the regime split now matter more. The question becomes whether the 2025–26 edge is anything beyond trend exposure.
- Before anything is written, check the regime result on the live account's own spread history (Q6) and with one MT5 real-tick holdout year (R7).
