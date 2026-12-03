#!/usr/bin/env python3
"""Notes §80: the §78 BTC build with only the H1 and H4 tiers opening trend trades (M15 and M30 off).

Same data and assumptions as btc_study.py (§79): Binance BTCUSDT M1 in XM server time, 1 lot = 1 BTC,
1:100, spread as % of price, no swaps or slippage, 2023-01-01 .. 2026-11-01.

    python3 utilities/vps-sim/btc_tiers_study.py
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vpssim  # noqa: E402
from btc_study import BTC, LEV, RISK_BTC, START, END, YEARS, ZERO, pf, dd, line  # noqa: E402

OUT = os.path.join(vpssim.HERE, "results", "2026-12-03-btc")
H1H4 = dict(min_tier=3)
VARIANTS = [("all tiers (§79 baseline)", dict(min_tier=0)),
            ("H1 + H4, rH1 reversal (rev tiers 3..3)", dict(H1H4, rev_min_lv=3, rev_max_lv=3)),
            ("H1 + H4, no reversals", dict(H1H4, rev=False)),
            ("H4 only, no reversals", dict(min_tier=4, rev=False))]


def main():
    out = []
    p = lambda s="": (print(s, flush=True), out.append(s))
    s = vpssim.Sim("BTCUSD", 0.0, ZERO, LEV, 8.0, False, 1.0, 0.01, 0.01, **BTC)
    p("# BTCUSD build, H1 + H4 tiers only — simulator backtest (notes §80)\n")
    p(f"Binance BTCUSDT M1, {START} .. {END}, 1 lot = 1 BTC, 1:{LEV:.0f}, no swaps or slippage.\n")

    p("## Edge at a fixed 0.01 lot, by spread\n")
    p("| variant | spread | trades | PF | net per 0.01 lot | 2023 | 2024 | 2025 | 2026 | H1 | H4 | rev |")
    p("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for label, v in VARIANTS:
        for sp in (0.0001, 0.02, 0.04, 0.08):
            T, eq, ru = s.run(START, END, 1e6, ladder_step=0.0, spread_pct=sp, **v)
            yr = []
            for _, a, b in YEARS:
                x = T[(T.open >= a) & (T.open < b)].pnl
                yr.append(f"{pf(x):.2f}")
            cell = lambda m: f"{m.sum():+,.0f} ({pf(m):.2f}, {len(m)})"
            p(f"| {label} | {sp:g}% | {len(T)} | {pf(T.pnl):.2f} | ${T.pnl.sum():+,.0f} | " + " | ".join(yr) + " | "
              + cell(T[T.tier == 'H1'].pnl) + " | " + cell(T[T.tier == 'H4'].pnl) + " | "
              + cell(T[T.tier.str.startswith('r')].pnl) + " |")
    p("\nTier cells: net $ per 0.01 lot (PF, trades).\n")

    best = dict(H1H4, rev=False)
    p("## H1 + H4, no reversals: sizing, spread 0.04%\n")
    p("| regime | start | end | PF | trades | win | max DD | ruined |")
    p("|---|---|---|---|---|---|---|---|")
    for start_eq in (100.0, 500.0, 1000.0, 5000.0):
        for label, over in [("ladder 0.01 / $1,000 (EA default)", {}), ("fixed 0.01", dict(ladder_step=1e12)),
                            ("RISKPCT, BTC percents", dict(ladder_step=0.0, risk=RISK_BTC))]:
            T, eq, ru = s.run(START, END, start_eq, **best, **over)
            p(line(label, T, eq, ru, start_eq))
    p("")
    p("## H1 + H4, no reversals, ladder: each year from $1,000, spread 0.04%\n")
    p("| year | start | end | PF | trades | win | max DD | ruined |")
    p("|---|---|---|---|---|---|---|---|")
    for name, a, b in YEARS:
        T, eq, ru = s.run(a, b, 1000.0, **best)
        p(line(name, T, eq, ru, 1000.0))
    p("")
    p("## Rolling 12-month starts every 14 days, H1 + H4, no reversals, ladder, spread 0.04%\n")
    starts = pd.date_range(START, pd.Timestamp(END) - pd.DateOffset(months=12), freq="14D")
    for start_eq in (100.0, 1000.0):
        ends, dds, ruins = [], [], 0
        for st in starts:
            T, eq, ru = s.run(st, st + pd.DateOffset(months=12), start_eq, **best)
            ends.append(eq.iloc[-1]); dds.append(dd(eq)); ruins += ru is not None
        ends = np.array(ends)
        p(f"- from ${start_eq:,.0f}: {len(starts)} starts, ruined {ruins / len(starts) * 100:.0f}%, below start "
          f"{np.mean(ends < start_eq) * 100:.0f}%, end 10/25/50/75/90%: "
          + " / ".join(f"${np.percentile(ends, q):,.0f}" for q in (10, 25, 50, 75, 90))
          + f", median max DD {np.median(dds):.0f}%")
    T, eq, ru = s.run(START, END, 1000.0, **best)
    p("\nExit reasons (H1 + H4, no reversals, $1,000): "
      + ", ".join(f"{r} {n}" for r, n in T.reason.value_counts().items()))
    T.to_csv(os.path.join(OUT, "trades-h1h4-1000.csv"), index=False)
    open(os.path.join(OUT, "h1h4.md"), "w").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
