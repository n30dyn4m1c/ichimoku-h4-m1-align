#!/usr/bin/env python3
"""Notes §80: the conservative H1+H4 fork at a fixed 0.01 lot on a STANDARD gold account.

Standard XAUUSD: 1 lot = 100 oz, so 0.01 lot = 1 oz and $1 per $1 move; broker minimum 0.01.
(The other studies use XM Micro GOLDm#: 1 lot = 1 oz, minimum 0.1.) Fixed lot = every risk %
at 0 and InpFixedLots = 0.01 in the EA: RiskLots() then returns ApplyMinLots(0.01) = 0.01, and a
reversal (half lots) is raised back to the 0.01 floor. The live VPS EA is shown for comparison
at the same fixed 0.01 standard lot. vpssim.py, screening only.

    python3 utilities/vps-sim/download.py
    python3 utilities/vps-sim/standard_study.py                  # 1:500, results/2026-12-08-standard-001/
    python3 utilities/vps-sim/standard_study.py --leverage 1000
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vpssim  # noqa: E402
from keylevel_study import EA, YEARS, START, END, FIXED, pf, md  # noqa: E402
from conservative_study import CONS  # noqa: E402

OUT = os.path.join(vpssim.HERE, "results", "2026-12-08-standard-001")
STD = dict(contract=100.0, lotmin=0.01, lotstep=0.01, risk=FIXED)
CONFIGS = {
    "conservative H1+H4 (the §80 default, chain from M1)": CONS,
    "live VPS (M15-H4) for comparison": EA,
}
BALANCES = (100.0, 250.0, 500.0, 1000.0, 2000.0)


def streak(p):
    best = cur = 0
    for x in p:
        cur = cur + 1 if x < 0 else 0
        best = max(best, cur)
    return best


def dd_money(T):
    """Max peak-to-trough of closed-trade P&L in $ (fixed lot, so independent of the balance)."""
    c = T.sort_values("close").pnl.cumsum()
    c = pd.concat([pd.Series([0.0]), c.reset_index(drop=True)])
    return (c.cummax() - c).max()


def edge(s):
    rows, tiers = [], []
    for name, cf in CONFIGS.items():
        r = {"config": name}
        for y, a, b in YEARS:
            T, _, _ = s.run(a, b, 1e6, **cf)
            r[y] = f"{T.pnl.sum():+,.0f} (PF {pf(T.pnl):.2f}, {len(T)})"
        T, _, _ = s.run(START, END, 1e6, **cf)
        mo = T.set_index("close").pnl.resample("MS").sum()
        r.update({"2023-26 net": f"{T.pnl.sum():+,.0f}", "PF": f"{pf(T.pnl):.2f}", "trades": len(T),
                  "win %": f"{(T.pnl > 0).mean() * 100:.0f}", "avg/trade": f"{T.pnl.mean():+.2f}",
                  "worst trade": f"{T.pnl.min():+,.0f}", "best trade": f"{T.pnl.max():+,.0f}",
                  "max losing streak": streak(T.sort_values("close").pnl.values),
                  "max closed DD $": f"{dd_money(T):,.0f}",
                  "months +/-": f"{(mo > 0).sum()}/{(mo < 0).sum()}", "worst month": f"{mo.min():+,.0f}",
                  "lots used": ", ".join(f"{v:g}" for v in sorted(T.lots.unique()))})
        rows.append(r)
        t = {"config": name}
        for tier, g in T.groupby("tier"):
            t[tier] = f"{g.pnl.sum():+,.0f} (PF {pf(g.pnl):.2f}, {len(g)})"
        tiers.append(t)
    return pd.DataFrame(rows), pd.DataFrame(tiers).fillna("")


def balances(s):
    rows = []
    for name, cf in CONFIGS.items():
        for b0 in BALANCES:
            T, eq, ru = s.run(START, END, b0, **cf)
            dd = ((eq.cummax() - eq) / eq.cummax()).max() * 100
            low = eq.min()
            rows.append({"config": name, "start": f"${b0:,.0f}",
                         "end 2026-11-13": f"ruined {ru:%Y-%m-%d}" if ru is not None else f"${eq.iloc[-1]:,.0f}",
                         "lowest equity": f"${low:,.0f}", "max DD %": f"{dd:.0f}%", "trades": len(T)})
    return pd.DataFrame(rows)


def roll(s, months=12, step=7):
    starts = pd.date_range(START, pd.Timestamp(END) - pd.DateOffset(months=months), freq=f"{step}D")
    rows = []
    for name, cf in CONFIGS.items():
        for b0 in BALANCES:
            ends, dds, ruins = [], [], 0
            for st in starts:
                T, eq, ru = s.run(st, st + pd.DateOffset(months=months), b0, **cf)
                ends.append(eq.iloc[-1]); dds.append(((eq.cummax() - eq) / eq.cummax()).max()); ruins += ru is not None
            ends, dds = np.array(ends), np.array(dds)
            rows.append({"config": name, "start": f"${b0:,.0f}", "starts": len(starts),
                         "ruined": f"{ruins / len(starts) * 100:.0f}%",
                         "below start": f"{np.mean(ends < b0) * 100:.0f}%",
                         "end 10/50/90%": " / ".join(f"${np.percentile(ends, q):,.0f}" for q in (10, 50, 90)),
                         "median / worst max DD": f"{np.median(dds) * 100:.0f}% / {dds.max() * 100:.0f}%"})
    return pd.DataFrame(rows)


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--leverage", type=float, default=500.0)
    lev = ap.parse_args().leverage
    out = OUT if lev == 500.0 else f"{OUT}-lev{lev:g}"
    os.makedirs(out, exist_ok=True)
    s = vpssim.Sim(lev=lev, **STD)
    e, t = edge(s)
    parts = ["## Fixed 0.01 lot (= 1 oz), $ per year (PF, trades)\n", md(e),
             "\n## Per tier, 2023-04-15 .. 2026-11-13 ($, PF, trades)\n", md(t),
             "\n## Whole period from each starting balance\n", md(balances(s)),
             "\n## Rolling 12-month starts every 7 days\n", md(roll(s))]
    text = "".join(parts)
    open(os.path.join(out, "README.md"), "w").write(
        "# §80 conservative fork, fixed 0.01 lot, standard account (vpssim.py, screening only)\n\n"
        f"Standard XAUUSD: 100 oz per lot, minimum 0.01, step 0.01; leverage 1:{lev:g}. Data {START} .. {END}, "
        "constant 0.30 spread, no swaps, commission or slippage. Generated by "
        "`utilities/vps-sim/standard_study.py`.\n\n" + text)
    print(text)


if __name__ == "__main__":
    main()
