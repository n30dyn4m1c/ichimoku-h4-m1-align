# 2026-12-09-tests: paper tests [SIM]

Systems: S1 and T_d1trend (S1 + D1 aligned for every tier). Fixed 0.1 lot, P/L per oz, 2010-01-01 .. 2026-11-13, data `XAUUSD-long.pkl`. Holdout = trades opened 2010-01-01 .. 2023-03-31, development = from 2023-04-01. Simulator: HistData M1 bid, no slippage, no intra-minute order.

## R5 — costs

Constant spread (round trip, $ per oz) and a spread proportional to price (bp of the price; 1 bp = $0.30 at $3,000). The live 0.60 entry gate is off here so wide spreads still trade. Slippage is not modelled separately: x ticks of slippage per side is the same as a spread wider by 2x ticks, so read it off the constant-spread rows.

### S1

| spread | holdout PF | holdout $/oz | holdout trades | development PF | development $/oz | development trades |
|---|---:|---:|---:|---:|---:|---:|
| $0.00 | 1.10 | +0.17 | 21407 | 1.35 | +1.44 | 5865 |
| $0.10 | 1.04 | +0.06 | 21205 | 1.33 | +1.38 | 5810 |
| $0.20 | 0.99 | -0.03 | 21046 | 1.29 | +1.24 | 5800 |
| $0.30 | 0.93 | -0.13 | 20845 | 1.28 | +1.19 | 5759 |
| $0.40 | 0.89 | -0.22 | 20782 | 1.26 | +1.13 | 5720 |
| $0.50 | 0.84 | -0.32 | 20639 | 1.23 | +1.02 | 5704 |
| $0.75 | 0.75 | -0.54 | 20341 | 1.18 | +0.83 | 5632 |
| $1.00 | 0.66 | -0.78 | 20295 | 1.13 | +0.61 | 5614 |
| 0.5 bp | 1.06 | +0.10 | 21247 | 1.32 | +1.32 | 5812 |
| 1 bp | 1.01 | +0.02 | 21124 | 1.27 | +1.15 | 5792 |
| 1.5 bp | 0.98 | -0.04 | 20965 | 1.24 | +1.06 | 5719 |
| 2 bp | 0.93 | -0.12 | 20867 | 1.20 | +0.90 | 5700 |

Break-even constant spread (mean P/L per trade crosses zero, linear between grid points): holdout **$0.17**, development above $1.00

### T_d1trend

| spread | holdout PF | holdout $/oz | holdout trades | development PF | development $/oz | development trades |
|---|---:|---:|---:|---:|---:|---:|
| $0.00 | 1.20 | +0.35 | 8245 | 1.73 | +2.61 | 2759 |
| $0.10 | 1.14 | +0.25 | 8203 | 1.72 | +2.59 | 2731 |
| $0.20 | 1.09 | +0.17 | 8133 | 1.67 | +2.45 | 2728 |
| $0.30 | 1.03 | +0.07 | 8061 | 1.64 | +2.42 | 2699 |
| $0.40 | 0.99 | -0.02 | 8069 | 1.63 | +2.38 | 2683 |
| $0.50 | 0.93 | -0.16 | 8035 | 1.58 | +2.24 | 2679 |
| $0.75 | 0.84 | -0.36 | 7953 | 1.50 | +2.02 | 2654 |
| $1.00 | 0.75 | -0.60 | 7972 | 1.42 | +1.75 | 2649 |
| 0.5 bp | 1.16 | +0.29 | 8211 | 1.69 | +2.53 | 2728 |
| 1 bp | 1.11 | +0.21 | 8169 | 1.63 | +2.36 | 2715 |
| 1.5 bp | 1.08 | +0.15 | 8099 | 1.59 | +2.29 | 2671 |
| 2 bp | 1.03 | +0.06 | 8074 | 1.52 | +2.09 | 2668 |

Break-even constant spread (mean P/L per trade crosses zero, linear between grid points): holdout **$0.37**, development above $1.00

## R5 — swaps (post hoc)

XM's GOLDm# swap rates are not in the repo (open question Q6), so a cost per oz per night is charged on every position, long or short (conservative: short gold swaps can be positive), with Wednesday night tripled. Applied to the $0.30 trades.

| system | period | mean nights held | PF no swap | $0.02 | $0.05 | $0.10 | $0.20 |
|---|---|---:|---:|---:|---:|---:|---:|
| S1 | holdout | 0.21 | 0.93 | 0.93 | 0.92 | 0.92 | 0.91 |
| S1 | development | 0.24 | 1.28 | 1.27 | 1.27 | 1.27 | 1.26 |
| T_d1trend | holdout | 0.23 | 1.03 | 1.03 | 1.03 | 1.02 | 1.01 |
| T_d1trend | development | 0.24 | 1.64 | 1.64 | 1.64 | 1.64 | 1.63 |

## Placebo — the H4 and D1 trend shifted in time

The H4 and D1 alignment and the H4 cloud twist (rows A[H4], A[D1], FAR[H4]) are rolled by a random offset between 60 and 700 trading days, 20 draws; everything below H4 and every exit is real. This keeps how often the higher timeframes trend but breaks when. p = share of placebos with a PF at least the real one. $0.30 spread.

| system | period | real PF | placebo PF median | placebo PF 5–95% | p |
|---|---|---:|---:|---:|---:|
| S1 | holdout | 0.93 | 0.87 | 0.83–0.89 | 0.00 |
| S1 | development | 1.28 | 1.21 | 1.11–1.30 | 0.15 |
| T_d1trend | holdout | 1.03 | 0.78 | 0.74–0.85 | 0.00 |
| T_d1trend | development | 1.64 | 1.19 | 0.99–1.42 | 0.05 |

## R3 — baselines (daily P/L per oz, $0.30 per round trip)

Buy-and-hold, time-series momentum (sign of the 63- or 252-day return, held 1 oz long or short) and a 50/200-day moving-average rule, against the two systems' daily P/L (each trade 1 oz, summed by close day; the systems can hold several tiers at once). Sharpe = mean / sd of daily P/L × √252. Random-entry baseline with the same exits: not run (needs a change inside the simulator's entry loop).

| rule | holdout $/oz per year | holdout Sharpe | development $/oz per year | development Sharpe |
|---|---:|---:|---:|---:|
| buy and hold | +64 | 0.28 | +516 | 0.65 |
| TSMOM 63d | +43 | 0.18 | +252 | 0.32 |
| TSMOM 252d | -3 | -0.01 | +431 | 0.55 |
| MA 50/200 | +23 | 0.10 | +519 | 0.66 |
| S1 | -199 | -0.52 | +1,840 | 1.55 |
| T_d1trend | +40 | 0.13 | +1,757 | 1.90 |

Is the systems' P/L just trend exposure? OLS of each system's daily P/L on TSMOM 252d and buy-and-hold (both together); alpha in $/oz per year with its t-statistic (plain OLS errors).

| system | period | corr with TSMOM 252d | corr with buy-and-hold | alpha $/oz per year | t(alpha) | beta TSMOM | beta B&H |
|---|---|---:|---:|---:|---:|---:|---:|
| S1 | holdout | 0.05 | -0.11 | -184 | -1.79 | 0.164 | -0.237 |
| S1 | development | 0.01 | -0.00 | +1,862 | 3.02 | 0.302 | -0.294 |
| T_d1trend | holdout | 0.21 | -0.02 | +48 | 0.62 | 0.305 | -0.123 |
| T_d1trend | development | 0.18 | 0.15 | +1,696 | 3.60 | 0.497 | -0.297 |

## R6 — paired comparisons and the deflated Sharpe ratio

Paired: weekly net P/L per oz of two variants on the same weeks; the mean weekly difference with a stationary block bootstrap CI (mean block 4 weeks, 4,000 draws) and the one-sided bootstrap p that the difference is ≤ 0. $0.30 spread, live entry gate on (as RESULTS.md).

| comparison | period | mean weekly difference $/oz [95% CI] | p (≤ 0) |
|---|---|---|---|
| T_d1trend − S1 | holdout | +4.70 [+2.50, +6.78] | 0.000 |
| T_d1trend − S1 | development | -1.62 [-14.89, +10.08] | 0.590 |
| topdown − S1 | holdout | +3.41 [+1.82, +5.04] | 0.000 |
| topdown − S1 | development | -5.42 [-14.96, +2.69] | 0.902 |

Deflated Sharpe ratio on weekly net P/L. The variance of Sharpe across trials is taken from the 9 R4 variants on the development data (weekly SR sd 0.033); the number of trials is not known until the variant census (E7) is done, so a range is shown. The repo holds about 86 experimental EAs plus simulator configurations.

| system | period | weekly SR | annualised | PSR (vs 0) | DSR, 10 trials | 50 | 100 | 200 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| S1 | holdout | -0.082 | -0.59 | 0.021 | 0.000 | 0.000 | 0.000 | 0.000 |
| S1 | development | 0.173 | 1.25 | 1.000 | 0.994 | 0.979 | 0.969 | 0.957 |
| T_d1trend | holdout | 0.028 | 0.20 | 0.703 | 0.324 | 0.185 | 0.145 | 0.114 |
| T_d1trend | development | 0.264 | 1.90 | 1.000 | 1.000 | 0.999 | 0.999 | 0.998 |

## Regimes — realised volatility at entry

20-day realised volatility of daily gold closes (annualised, known before the entry day), split into terciles over 2010–2026. $0.30 spread.

Tercile edges: 11.8% and 15.9% a year.

| system | period | low vol PF (n) | mid vol PF (n) | high vol PF (n) |
|---|---|---|---|---|
| S1 | holdout | 1.10 (8506) | 0.85 (6986) | 0.87 (5353) |
| S1 | development | 1.45 (1514) | 1.21 (1478) | 1.26 (2767) |
| T_d1trend | holdout | 1.22 (3812) | 0.98 (2475) | 0.90 (1774) |
| T_d1trend | development | 2.06 (873) | 1.58 (766) | 1.56 (1060) |

