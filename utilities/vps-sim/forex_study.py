#!/usr/bin/env python3
"""Notes §81: the live VPS EA (§75 defaults, keylevel_study.EA) on EURUSD, GBPUSD and USDCHF.

The trading rules are the VPS build's, unchanged; only the symbol changes. Sized like an XM
Ultra Low Micro account (1 lot = 1,000 units, 0.1 lot minimum, 1:1000), 5-digit prices.
The spreads are assumptions, not XM's history. vpssim.py, screening only: no swaps (which
matter more on forex than the sim's other gaps), slippage or varying spread.

Each pair runs on its own account. The experimental EA (experiments/experimental-forex-majors-vps-ea.mq5)
splits the risk across the symbols it trades (InpRiskSplitSymbols): with three pairs, each runs
at a third of the live risk, so the 1/3-risk tables are per-pair shares of that. The shared-equity
path of three pairs on one account is NOT simulated.

    python3 utilities/vps-sim/download.py --pair EURUSD     # and GBPUSD, USDCHF
    python3 utilities/vps-sim/forex_study.py                # tables to results/2026-12-09-forex/
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vpssim  # noqa: E402
from keylevel_study import EA, YEARS, START, END, FIXED, pf, md  # noqa: E402

OUT = os.path.join(vpssim.HERE, "results", "2026-12-09-forex")
PT = 0.00001
MAXSPREAD_PTS = 30          # the experimental EA's InpMaxSpreadPoints
PAIRS = {                   # spread in price: assumed typical XM Ultra Low spreads
    "EURUSD": dict(spread=0.00010, usd_base=False),
    "GBPUSD": dict(spread=0.00015, usd_base=False),
    "USDCHF": dict(spread=0.00015, usd_base=True),
}
RISKS = {"live risk": 1.0, "1/3 risk (split over 3 pairs)": 1 / 3}


def make(pair, spread_mult=1.0):
    p = PAIRS[pair]
    return vpssim.Sim(pair, spread=p["spread"] * spread_mult, contract=1000.0, lotmin=0.1,
                      point=PT, usd_base=p["usd_base"], max_spread=MAXSPREAD_PTS * PT)


def edge(sims):
    """Fixed minimum lot; result in $ per 10,000 units (= pips on EURUSD/GBPUSD)."""
    rows, tiers, why = [], [], []
    for name, s in sims.items():
        per = lambda T: T.pnl / (T.lots * 1000.0) * 10000.0
        r = {"pair": name}
        for y, a, b in YEARS:
            T, _, _ = s.run(a, b, 100000.0, risk=FIXED, **EA)
            r[y] = f"{pf(per(T)):.2f} ({len(T)})"
        T, _, _ = s.run(START, END, 100000.0, risk=FIXED, **EA)
        po = per(T)
        r["2023-26 PF"] = f"{pf(po):.2f}"
        r["pips"] = f"{po.sum():+,.0f}"
        r["trades"] = len(T)
        r["win %"] = f"{(po > 0).mean() * 100:.0f}"
        r["pips/trade"] = f"{po.mean():+.1f}"
        r["worst trade"] = f"{po.min():+,.0f}"
        rows.append(r)
        t = {"pair": name}
        for tier, g in T.groupby("tier"):
            t[tier] = f"{pf(per(g)):.2f} ({len(g)}, {per(g).sum():+,.0f})"
        tiers.append(t)
        w = {"pair": name}
        for reason, g in T.groupby("reason"):
            w[reason] = f"{len(g)} ({per(g).sum():+,.0f})"
        why.append(w)
    return pd.DataFrame(rows), pd.DataFrame(tiers).fillna(""), pd.DataFrame(why).fillna("")


H1H4 = dict(EA, min_lv=3, rev_min_lv=3, rev_max_lv=3)   # the §80 conservative fork's tiers


def diag():
    """Is the loss the spread, or no edge at all? Fixed lot, 2023-26, with and without the spread."""
    rows = []
    for p in PAIRS:
        r = {"pair": p}
        for label, mult, cf in (("live, assumed spread", 1.0, EA), ("live, zero spread", 0.0, EA),
                                ("H1+H4 only, assumed spread", 1.0, H1H4), ("H1+H4 only, zero spread", 0.0, H1H4)):
            T, _, _ = make(p, mult).run(START, END, 100000.0, risk=FIXED, **cf)
            po = T.pnl / (T.lots * 1000.0) * 10000.0
            r[label] = f"{pf(po):.2f} ({len(T)}, {po.sum():+,.0f})"
        rows.append(r)
    return pd.DataFrame(rows)


def years(sims, scale):
    rows = []
    for name, s in sims.items():
        r = {"pair": name}
        for y, a, b in YEARS:
            T, eq, ru = s.run(a, b, 100.0, risk=vpssim.RISK_LIVE * scale, **EA)
            dd = ((eq.cummax() - eq) / eq.cummax()).max() * 100
            r[y] = (f"ruined {ru:%m-%d}" if ru is not None else f"${eq.iloc[-1]:,.0f}") + \
                f", PF {pf(T.pnl):.2f}, DD {dd:.0f}%"
        rows.append(r)
    return pd.DataFrame(rows)


def roll(sims, scale, months=12, step=7):
    end = pd.Timestamp(END)
    starts = pd.date_range(START, end - pd.DateOffset(months=months), freq=f"{step}D")
    rows = []
    for name, s in sims.items():
        ends, dds, ruins = [], [], 0
        for st in starts:
            T, eq, ru = s.run(st, st + pd.DateOffset(months=months), 100.0, risk=vpssim.RISK_LIVE * scale, **EA)
            ends.append(eq.iloc[-1]); dds.append(((eq.cummax() - eq) / eq.cummax()).max()); ruins += ru is not None
        ends, dds = np.array(ends), np.array(dds)
        rows.append({"pair": name, "starts": len(starts), "ruined": f"{ruins / len(starts) * 100:.0f}%",
                     "below $100": f"{np.mean(ends < 100) * 100:.0f}%",
                     "end 10/50/90%": " / ".join(f"${np.percentile(ends, q):,.0f}" for q in (10, 50, 90)),
                     "median max DD": f"{np.median(dds) * 100:.0f}%"})
    return pd.DataFrame(rows)


def main():
    os.makedirs(OUT, exist_ok=True)
    sims = {p: make(p) for p in PAIRS}
    parts = []
    e, t, w = edge(sims)
    parts += ["## Edge at a fixed minimum lot (PF; trades in brackets; pips = $ per 10k units)\n", md(e),
              "\n## Per tier (PF, trades, pips)\n", md(t), "\n## Exit reasons (count, pips)\n", md(w)]
    parts += ["\n## Spread or no edge? Fixed minimum lot, 2023-26: PF (trades, pips)\n", md(diag())]
    e2, _, _ = edge({p: make(p, 2.0) for p in PAIRS})
    parts += ["\n## Spread stress: double the assumed spread, fixed minimum lot\n", md(e2)]
    for label, sc in RISKS.items():
        parts += [f"\n## Each year from $100, {label}\n", md(years(sims, sc)),
                  f"\n## Rolling 12-month starts every 7 days from $100, {label}\n", md(roll(sims, sc))]
    text = "".join(parts)
    spreads = ", ".join(f"{p} {v['spread'] / PT / 10:.1f} pips" for p, v in PAIRS.items())
    open(os.path.join(OUT, "README.md"), "w").write(
        "# §81 the live VPS EA on forex majors (vpssim.py, screening only)\n\n"
        f"Live §75 defaults, M5 tier off. Data {START} .. {END} (HistData M1 bid). XM Ultra Low Micro sizing: "
        f"1 lot = 1,000 units, 0.1 lot minimum, 1:1000. Constant assumed spreads ({spreads}); entry spread "
        f"gate {MAXSPREAD_PTS} points. No swaps, slippage or varying spread. Each pair on its own account. "
        "Generated by `utilities/vps-sim/forex_study.py`.\n\n" + text)
    print(text)


if __name__ == "__main__":
    main()
