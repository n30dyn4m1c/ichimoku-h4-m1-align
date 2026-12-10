### Holdout 2017-2022, rules frozen: profit factor at a fixed 0.1 lot (per oz)

MN1 key lines (§75 TP and reversals) only exist from 2021 in this file, so the baseline itself is not the live EA exactly before then; the comparison between rows is what counts.

| config | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | PF | $/oz | trades | worst trend $/oz | trend loss ≤ −50 $/oz |
|---|---|---|---|---|---|---|---|---|---|---|---|
| live VPS (§75 defaults) | 0.91 | 0.93 | 0.87 | 0.81 | 0.91 | 0.96 | 0.88 | -1,582 | 7078 | -95 | 11 |
| A  H4-cloud proximity | 1.00 | 0.87 | 0.91 | 0.86 | 0.93 | 0.99 | 0.92 | -922 | 5803 | -95 | 11 |
| B  D1 tenkan stall | 0.98 | 0.84 | 0.92 | 0.85 | 0.94 | 0.93 | 0.90 | -1,053 | 5797 | -95 | 8 |
| C  D1 cloud against | 0.93 | 0.93 | 0.93 | 0.80 | 1.04 | 1.04 | 0.92 | -911 | 5601 | -95 | 11 |
| D  H4 stretch cap (H1/H4) | 0.91 | 0.92 | 0.89 | 0.83 | 0.89 | 0.96 | 0.89 | -1,475 | 7000 | -86 | 10 |
| E  no H1 stand-in | 1.01 | 0.95 | 0.88 | 0.86 | 1.00 | 0.97 | 0.93 | -741 | 5314 | -95 | 11 |
| A + B | 0.98 | 0.89 | 0.93 | 0.83 | 0.96 | 0.97 | 0.91 | -958 | 5547 | -95 | 11 |
| A + B + D | 0.98 | 0.89 | 0.97 | 0.85 | 0.92 | 0.98 | 0.92 | -857 | 5463 | -86 | 10 |
| A + B + C + D | 1.03 | 0.93 | 1.02 | 0.82 | 1.08 | 0.97 | 0.94 | -584 | 4671 | -86 | 10 |
| §85 d1_all (D1 aligned on every tier) | 1.06 | 1.22 | 1.03 | 0.87 | 1.44 | 1.08 | 1.04 | +233 | 2635 | -95 | 10 |
| §85 d1_all + A + D | 1.03 | 1.18 | 1.01 | 0.88 | 1.39 | 1.08 | 1.04 | +199 | 2557 | -86 | 9 |
