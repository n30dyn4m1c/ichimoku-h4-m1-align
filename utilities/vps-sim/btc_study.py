#!/usr/bin/env python3
"""Notes §79: backtest of the BTCUSD VPS build (experiments/experimental-btcusd-vps-ea.mq5) in the simulator.

Binance BTCUSDT M1 bars (download_binance.py) in XM server time, every day of the week, run through
vpssim.sim() with the EA's defaults: the live logic with the §75 key-level TP and reversals, the lot
ladder (0.01 per $1,000 of equity, at least 0.01, capped at 1 lot), the BE cover at 0.01% of price and
the 8 x ATR disaster stop. 1 lot = 1 BTC. Spread and leverage are assumptions, not a broker's history.

    python3 utilities/vps-sim/download_binance.py --from 2017-09 --out BTCUSD-long
    python3 -c "import pandas as pd; d=pd.read_pickle('utilities/vps-sim/data/BTCUSD-long.pkl'); \
d[d.t>='2022-06-01'].reset_index(drop=True).to_pickle('utilities/vps-sim/data/BTCUSD.pkl')"
    python3 utilities/vps-sim/btc_study.py
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vpssim  # noqa: E402
from keylevel_study import EA  # noqa: E402   the .mq5 §75 defaults

OUT = os.path.join(vpssim.HERE, "results", "2026-12-03-btc")
START, END = "2023-01-01", "2026-11-01"
YEARS = [("2023", "2023-01-01", "2024-01-01"), ("2024", "2024-01-01", "2025-01-01"),
         ("2025", "2025-01-01", "2026-01-01"), ("2026", "2026-01-01", "2026-11-01")]
SPREAD_PCT, LEV = 0.04, 100.0                  # ~$40 at $100k; 1:100
BTC = dict(EA, spread_pct=SPREAD_PCT, max_spread=0.0, ladder_step=1000.0, max_lots=1.0, be_cover_pct=0.01)
RISK_BTC = np.array([[0.5, 0.5, 1.0, 2.0, 3.0], [0.25, 0.25, 0.5, 1.0, 1.5], [0.1, 0.1, 0.2, 0.5, 1.0]])
ZERO = np.zeros((3, 5))


def pf(x):
    gp, gl = x[x > 0].sum(), -x[x < 0].sum()
    return gp / gl if gl else np.inf


def dd(eq):
    return ((eq.cummax() - eq) / eq.cummax()).max() * 100


def line(label, T, eq, ru, start_eq):
    return (f"| {label} | ${start_eq:,.0f} | ${eq.iloc[-1]:,.0f} | {pf(T.pnl):.2f} | {len(T)} | "
            f"{(T.pnl > 0).mean() * 100:.0f}% | {dd(eq):.0f}% | {'' if ru is None else f'{ru:%Y-%m-%d}'} |")


def main():
    os.makedirs(OUT, exist_ok=True)
    out = []
    p = lambda s="": (print(s, flush=True), out.append(s))
    s = vpssim.Sim("BTCUSD", 0.0, ZERO, LEV, 8.0, False, 1.0, 0.01, 0.01, **BTC)
    p(f"# BTCUSD VPS build — simulator backtest (notes §79)\n")
    p(f"Binance BTCUSDT M1, {START} .. {END} (server time EET), spread {SPREAD_PCT}% of price, 1:{LEV:.0f}, "
      "1 lot = 1 BTC, no swaps or slippage.\n")

    # 1. the edge: every trade at 0.01, no compounding (P/L per 0.01 lot)
    p("## Edge at a fixed 0.01 lot (no compounding)\n")
    p("| period | trades | PF | net per 0.01 lot | win | " + " | ".join(vpssim.TIER[1:5] + ["rev"]) + " |")
    p("|---|---|---|---|---|" + "---|" * 5)
    for name, a, b in YEARS + [("all", START, END)]:
        T, eq, ru = s.run(a, b, 1e6, ladder_step=0.0)
        g = lambda m: T[m]
        cells = []
        for t in vpssim.TIER[1:5]:
            x = T[T.tier == t].pnl
            cells.append(f"{len(x)} / {pf(x):.2f} / ${x.sum():+,.0f}")
        x = T[T.tier.str.startswith("r")].pnl
        cells.append(f"{len(x)} / {pf(x):.2f} / ${x.sum():+,.0f}")
        p(f"| {name} | {len(T)} | {pf(T.pnl):.2f} | ${T.pnl.sum():+,.0f} | {(T.pnl > 0).mean() * 100:.0f}% | "
          + " | ".join(cells) + " |")
    p("\nTier cells: trades / PF / net $ at 0.01 lot.\n")

    # 2. the ladder vs the alternatives, whole period and per year
    p("## Sizing regimes, whole period\n")
    p("| regime | start | end | PF | trades | win | max DD | ruined |")
    p("|---|---|---|---|---|---|---|---|")
    regimes = [("ladder 0.01 / $1,000 (EA default)", {}),
               ("ladder 0.01 / $500", dict(ladder_step=500.0)),
               ("ladder 0.01 / $2,000", dict(ladder_step=2000.0)),
               ("fixed 0.01", dict(ladder_step=1e12)),
               ("RISKPCT, BTC percents", dict(ladder_step=0.0, risk=RISK_BTC)),
               ("RISKPCT, gold percents (live)", dict(ladder_step=0.0, risk=vpssim.RISK_LIVE))]
    for start_eq in (100.0, 1000.0, 5000.0):
        for label, over in regimes:
            T, eq, ru = s.run(START, END, start_eq, **over)
            p(line(label, T, eq, ru, start_eq))
    p("")

    p("## EA default, each year from a fresh start\n")
    p("| year | start | end | PF | trades | win | max DD | ruined |")
    p("|---|---|---|---|---|---|---|---|")
    for start_eq in (100.0, 1000.0):
        for name, a, b in YEARS:
            T, eq, ru = s.run(a, b, start_eq)
            p(line(name, T, eq, ru, start_eq))
    p("")

    p("## Stress: EA default from $1,000, whole period\n")
    p("| variant | start | end | PF | trades | win | max DD | ruined |")
    p("|---|---|---|---|---|---|---|---|")
    for label, over in [("spread ~0 (0.0001%)", dict(spread_pct=0.0001)), ("spread 0.02%", dict(spread_pct=0.02)), ("spread 0.04% (base)", {}),
                        ("spread 0.08%", dict(spread_pct=0.08)), ("spread 0.12%", dict(spread_pct=0.12)),
                        ("no key-level TP / reversals (pre-§75 logic)", dict(kl=False, rev=False)),
                        ("no reversals", dict(rev=False)), ("leverage 1:20", dict(lev=20.0))]:
        T, eq, ru = s.run(START, END, 1000.0, **over)
        p(line(label, T, eq, ru, 1000.0))
    p("")

    p("## Rolling 12-month starts, EA default (every 14 days)\n")
    for start_eq in (100.0, 1000.0):
        starts = pd.date_range(START, pd.Timestamp(END) - pd.DateOffset(months=12), freq="14D")
        ends, dds, ruins = [], [], 0
        for st in starts:
            T, eq, ru = s.run(st, st + pd.DateOffset(months=12), start_eq)
            ends.append(eq.iloc[-1]); dds.append(dd(eq)); ruins += ru is not None
        ends = np.array(ends)
        p(f"- from ${start_eq:,.0f}: {len(starts)} starts, ruined {ruins / len(starts) * 100:.0f}%, below start "
          f"{np.mean(ends < start_eq) * 100:.0f}%, end 10/25/50/75/90%: "
          + " / ".join(f"${np.percentile(ends, q):,.0f}" for q in (10, 25, 50, 75, 90))
          + f", median max DD {np.median(dds):.0f}%")
    p("")

    T, eq, ru = s.run(START, END, 1000.0)
    T.to_csv(os.path.join(OUT, "trades-ladder-1000.csv"), index=False)
    eq.resample("1D").last().dropna().to_csv(os.path.join(OUT, "equity-ladder-1000.csv"))
    p("Exit reasons (EA default from $1,000): " + ", ".join(f"{r} {n}" for r, n in T.reason.value_counts().items()))
    open(os.path.join(OUT, "summary.md"), "w").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
