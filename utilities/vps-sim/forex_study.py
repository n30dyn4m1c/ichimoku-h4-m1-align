#!/usr/bin/env python3
"""Notes §81/§82: the live VPS EA (§75 defaults, keylevel_study.EA) on forex pairs.

Two sets: "majors" (§81: EURUSD, GBPUSD, USDCHF) and "jpy" (§82: EURJPY, GBPJPY; their yen P/L is
converted to USD with USDJPY, which must be downloaded too).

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
    python3 utilities/vps-sim/download.py --pair EURJPY     # and GBPJPY, USDJPY
    python3 utilities/vps-sim/forex_study.py --set jpy      # tables to results/2026-12-09-jpy/
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vpssim  # noqa: E402
from keylevel_study import EA, YEARS, START, END, FIXED, pf, md  # noqa: E402

MAXSPREAD_PTS = 30          # the experimental EA's InpMaxSpreadPoints
# spread in price: assumed typical XM Ultra Low spreads. pip: the pip in price.
SETS = {
    "majors": dict(out="2026-12-09-forex", sec=81, title="forex majors", pairs={
        "EURUSD": dict(spread=0.00010, point=0.00001, pip=0.0001),
        "GBPUSD": dict(spread=0.00015, point=0.00001, pip=0.0001),
        "USDCHF": dict(spread=0.00015, point=0.00001, pip=0.0001, usd_base=True)}),
    "jpy": dict(out="2026-12-09-jpy", sec=82, title="EURJPY and GBPJPY", pairs={
        "EURJPY": dict(spread=0.015, point=0.001, pip=0.01, conv_pair="USDJPY"),
        "GBPJPY": dict(spread=0.025, point=0.001, pip=0.01, conv_pair="USDJPY")}),
}
SET = SETS["majors"]
PAIRS = SET["pairs"]
SIMS = {}


def make(pair, spread_mult=1.0):
    """A Sim per pair and spread. The entry spread gate is left at MAXSPREAD_PTS unless the stressed
    spread is above it (then off, so the stress run still trades)."""
    if spread_mult == 1.0 and pair in SIMS:          # only the base spread is cached (~1 GB a Sim)
        return SIMS[pair]
    p = PAIRS[pair]
    spr = p["spread"] * spread_mult
    gate = MAXSPREAD_PTS * p["point"]
    s = vpssim.Sim(pair, spread=spr, contract=1000.0, lotmin=0.1, point=p["point"],
                   usd_base=p.get("usd_base", False), conv_pair=p.get("conv_pair", ""),
                   max_spread=gate if spr <= gate else 0.0)
    if spread_mult == 1.0:
        SIMS[pair] = s
    return s


def pips_fn(s, pair):
    """Per trade: $ per 10,000 units for the majors (= pips on EURUSD/GBPUSD, as §81 reported); true
    pips for a cross converted with conv_pair (the P/L divided back by the exit minute's rate)."""
    p = PAIRS[pair]
    if p.get("conv_pair"):
        cv = s.conv(s.cfg)
        return lambda T: T.pnl / (T.lots * 1000.0 * cv[T.kc.values]) / p["pip"]
    return lambda T: T.pnl / (T.lots * 1000.0) * 10000.0


def edge(sims):
    """Fixed minimum lot; result in $ per 10,000 units (= pips on EURUSD/GBPUSD)."""
    rows, tiers, why = [], [], []
    for name, s in sims.items():
        per = pips_fn(s, name)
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
        per = pips_fn(make(p), p)
        for label, mult, cf in (("live, assumed spread", 1.0, EA), ("live, zero spread", 0.0, EA),
                                ("H1+H4 only, assumed spread", 1.0, H1H4), ("H1+H4 only, zero spread", 0.0, H1H4)):
            T, _, _ = make(p, mult).run(START, END, 100000.0, risk=FIXED, **cf)
            po = per(T)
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
    global SET, PAIRS
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", choices=sorted(SETS), default="majors")
    SET = SETS[ap.parse_args().set]
    PAIRS = SET["pairs"]
    n = len(PAIRS)
    risks = {"live risk": 1.0, f"1/{n} risk (split over {n} pairs)": 1 / n}
    OUT = os.path.join(vpssim.HERE, "results", SET["out"])
    os.makedirs(OUT, exist_ok=True)
    sims = {p: make(p) for p in PAIRS}
    parts = []
    e, t, w = edge(sims)
    unit = "pips = $ per 10k units" if not any(v.get("conv_pair") for v in PAIRS.values()) else "true pips"
    parts += [f"## Edge at a fixed minimum lot (PF; trades in brackets; {unit})\n", md(e),
              "\n## Per tier (PF, trades, pips)\n", md(t), "\n## Exit reasons (count, pips)\n", md(w)]
    parts += ["\n## Spread or no edge? Fixed minimum lot, 2023-26: PF (trades, pips)\n", md(diag())]
    e2, _, _ = edge({p: make(p, 2.0) for p in PAIRS})
    parts += ["\n## Spread stress: double the assumed spread, fixed minimum lot\n", md(e2)]
    for label, sc in risks.items():
        parts += [f"\n## Each year from $100, {label}\n", md(years(sims, sc)),
                  f"\n## Rolling 12-month starts every 7 days from $100, {label}\n", md(roll(sims, sc))]
    text = "".join(parts)
    spreads = ", ".join(f"{p} {v['spread'] / v['pip']:.1f} pips" for p, v in PAIRS.items())
    conv = "" if not any(v.get("conv_pair") for v in PAIRS.values()) else \
        " Yen P/L converted to USD with USDJPY at each minute's open; pips are true pips."
    open(os.path.join(OUT, "README.md"), "w").write(
        f"# §{SET['sec']} the live VPS EA on {SET['title']} (vpssim.py, screening only)\n\n"
        f"Live §75 defaults, M5 tier off. Data {START} .. {END} (HistData M1 bid). XM Ultra Low Micro sizing: "
        f"1 lot = 1,000 units, 0.1 lot minimum, 1:1000. Constant assumed spreads ({spreads}); entry spread "
        f"gate {MAXSPREAD_PTS} points (off in a stress run whose spread is above it). No swaps, slippage or "
        f"varying spread. Each pair on its own account.{conv} "
        "Generated by `utilities/vps-sim/forex_study.py`.\n\n" + text)
    print(text)


if __name__ == "__main__":
    main()
