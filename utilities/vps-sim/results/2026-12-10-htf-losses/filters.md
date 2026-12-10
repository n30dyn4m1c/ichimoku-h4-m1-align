### Post hoc: the baseline trades each rule would block (in = to 2024, out = 2025+)

| rule | blocked | big losers caught | blocked $/oz in | blocked $/oz out | PF in | PF out |
|---|---|---|---|---|---|---|
| A  M15/M30: price within 1 ATR(H4) of the H4 cloud (or in / under it) | 807 | 111 / 456 | -209 | -365 | 1.06 → 1.13 | 1.60 → 1.83 |
| B  M15/M30: price within 0.7 ATR(D1) of the D1 tenkan (or past it) | 869 | 121 / 456 | -229 | -350 | 1.06 → 1.14 | 1.60 → 1.85 |
| C  M15/M30: price over 1 ATR(D1) on the wrong side of the D1 cloud | 767 | 111 / 456 | -205 | -493 | 1.06 → 1.13 | 1.60 → 1.84 |
| D  H1/H4: price over 4.5 ATR(H4) beyond the H4 kijun (stretched) | 87 | 10 / 456 | +4 | -497 | 1.06 → 1.06 | 1.60 → 1.68 |
| E  every tier: H4 not aligned (no H1 stand-in), as a gate | 1043 | 143 / 456 | -78 | -436 | 1.06 → 1.10 | 1.60 → 1.91 |


### Re-simulated with the gate: profit factor at a fixed 0.1 lot (per oz)

| config | 2023 | 2024 | 2025 | 2026 | PF | $/oz | trades | worst trend $/oz | trend loss ≤ −50 $/oz |
|---|---|---|---|---|---|---|---|---|---|
| live VPS (§75 defaults) | 1.01 | 1.10 | 1.44 | 1.71 | 1.42 | +7,927 | 4790 | -260 | 50 |
| A  H4-cloud proximity | 1.00 | 1.23 | 1.64 | 1.67 | 1.51 | +7,620 | 4107 | -260 | 39 |
| B  D1 tenkan stall | 1.03 | 1.21 | 1.69 | 1.81 | 1.58 | +8,409 | 4039 | -260 | 41 |
| C  D1 cloud against | 1.06 | 1.09 | 1.65 | 1.82 | 1.54 | +7,966 | 4029 | -260 | 38 |
| D  H4 stretch cap (H1/H4) | 0.99 | 1.10 | 1.45 | 1.74 | 1.44 | +8,026 | 4712 | -248 | 47 |
| E  no H1 stand-in | 1.02 | 1.14 | 1.66 | 1.73 | 1.52 | +6,722 | 3590 | -260 | 34 |
| A + B | 1.03 | 1.23 | 1.68 | 1.76 | 1.56 | +7,807 | 3925 | -260 | 39 |
| A + B + D | 1.02 | 1.24 | 1.71 | 1.81 | 1.59 | +7,982 | 3846 | -248 | 36 |
| A + B + C + D | 1.03 | 1.25 | 1.77 | 2.06 | 1.70 | +8,657 | 3515 | -248 | 35 |
| §85 d1_all (D1 aligned on every tier) | 1.09 | 1.32 | 1.88 | 2.73 | 1.92 | +7,675 | 2511 | -260 | 26 |
| §85 d1_all + A + D | 1.07 | 1.35 | 1.91 | 2.89 | 1.98 | +7,704 | 2383 | -248 | 22 |


### Rolling accounts at the live bands: 68 starts every 14 days, 12 months each

| config | $100: ruined / below / median | $1,000: ruined / below / median |
|---|---|---|
| live VPS (§75 defaults) | 22% / 47% / $142 | 1% / 38% / $7,917 |
| A  H4-cloud proximity | 22% / 32% / $1,059 | 1% / 26% / $18,064 |
| B  D1 tenkan stall | 21% / 35% / $696 | 1% / 25% / $16,442 |
| C  D1 cloud against | 24% / 43% / $495 | 1% / 28% / $14,790 |
| D  H4 stretch cap (H1/H4) | 21% / 41% / $268 | 0% / 38% / $10,652 |
| E  no H1 stand-in | 24% / 43% / $150 | 1% / 31% / $14,796 |
| A + B | 21% / 34% / $920 | 1% / 26% / $15,838 |
| A + B + D | 13% / 25% / $1,084 | 0% / 25% / $16,400 |
| A + B + C + D | 12% / 22% / $1,380 | 0% / 22% / $16,730 |
| §85 d1_all (D1 aligned on every tier) | 19% / 25% / $498 | 1% / 18% / $17,514 |
| §85 d1_all + A + D | 9% / 19% / $1,051 | 0% / 15% / $18,662 |
