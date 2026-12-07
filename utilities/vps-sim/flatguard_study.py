#!/usr/bin/env python3
"""Notes §78: the flat-level continuation guard on top of the live VPS EA (§75 defaults), vpssim.py.

    python3 utilities/vps-sim/download.py
    python3 utilities/vps-sim/download.py --from-year 2015 --out XAUUSD-long
    python3 utilities/vps-sim/flatguard_study.py          # tables to results/2026-12-07-flatguard/
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vpssim  # noqa: E402
from keylevel_study import EA, YEARS, START, END, FIXED, pf, md  # noqa: E402

OUT = os.path.join(vpssim.HERE, "results", "2026-12-07-flatguard")
G = dict(EA, fl=True)
CONFIGS = {
    "live VPS (§75 defaults)": EA,
    "guard + tight stop at the M5 kijun, cap 0.5 ATR(H4), flat over 9 bars (EA default)": G,
    "guard + fixed tight stop 0.5 ATR(H4)": dict(G, fl_stop=2),
    "guard, normal disaster stop": dict(G, fl_stop=0),
    "guard, one H4 close (no extra bar)": dict(G, fl_nc=1),
    "guard, three H4 closes": dict(G, fl_nc=3),
    "guard, zone 0.5 ATR(H4)": dict(G, fl_zone=0.5),
    "guard, zone 2 ATR(H4)": dict(G, fl_zone=2.0),
    "guard, decisive 0.5 ATR(H4)": dict(G, fl_brk=0.5),
    "guard, flat over 3 bars": dict(G, fl_bars=3),
    "guard, flat over 5 bars (first default)": dict(G, fl_bars=5),
    "guard + tight stop cap 1.0 ATR(H4)": dict(G, fl_cap=1.0),
    "guard + tight stop cap 0.25 ATR(H4)": dict(G, fl_cap=0.25),
}
ROLL = list(CONFIGS)[:4]


def edge(s):
    rows, tiers = [], []
    for name, cf in CONFIGS.items():
        r = {"config": name}
        for y, a, b in YEARS:
            T, _, _ = s.run(a, b, 100000.0, risk=FIXED, **cf)
            r[y] = f"{pf(T.pnl / T.lots):.2f}"
        T, _, _ = s.run(START, END, 100000.0, risk=FIXED, **cf)
        po = T.pnl / T.lots
        r["2023-26 PF"] = f"{pf(po):.2f}"
        r["$/oz"] = f"{po.sum():+,.0f}"
        r["trades"] = len(T)
        ts = T[T.reason == "flat-level tight stop"]
        r["tight stops hit ($/oz)"] = f"{len(ts)} ({(ts.pnl / ts.lots).sum():+,.0f})"
        tr = T[~T.tier.str.startswith("r")]
        r["worst trend trade $/oz"] = f"{(tr.pnl / tr.lots).min():+,.0f}"
        rows.append(r)
        t = {"config": name}
        for tier, g in T.groupby("tier"):
            t[tier] = f"{pf(g.pnl / g.lots):.2f} ({len(g)}, {(g.pnl / g.lots).sum():+,.0f})"
        tiers.append(t)
    return pd.DataFrame(rows), pd.DataFrame(tiers).fillna("")


def roll(s, start_eq):
    rows = []
    starts = pd.date_range(START, pd.Timestamp(END) - pd.DateOffset(months=12), freq="14D")
    for name in ROLL:
        ends, dds, ru = [], [], 0
        for st in starts:
            T, eq, r = s.run(st, st + pd.DateOffset(months=12), start_eq, **CONFIGS[name])
            ends.append(eq.iloc[-1]); dds.append(((eq.cummax() - eq) / eq.cummax()).max()); ru += r is not None
        ends, dds = np.array(ends), np.array(dds)
        rows.append({"config": name, "ruined": f"{ru / len(starts) * 100:.0f}%",
                     "below start": f"{np.mean(ends < start_eq) * 100:.0f}%",
                     "end 10/50/90%": " / ".join(f"${np.percentile(ends, q):,.0f}" for q in (10, 50, 90)),
                     "median max DD": f"{np.median(dds) * 100:.0f}%"})
    return f"### Live bands: {len(starts)} accounts, 12 months each, from ${start_eq:,.0f}\n\n" + md(pd.DataFrame(rows))


def main():
    os.makedirs(OUT, exist_ok=True)
    s = vpssim.Sim()
    e, tiers = edge(s)
    t = "### Profit factor at a fixed 0.1 lot (per oz)\n\n" + md(e) + "\n### Per tier: PF (trades, $/oz)\n\n" + md(tiers)
    print(t, flush=True); open(os.path.join(OUT, "edge.md"), "w").write(t)
    t = roll(s, 100.0) + "\n" + roll(s, 1000.0)
    print(t); open(os.path.join(OUT, "roll.md"), "w").write(t)


if __name__ == "__main__":
    main()
