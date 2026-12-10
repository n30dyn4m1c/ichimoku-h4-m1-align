"""Notes §86, second stage of htf_loss_study.py: candidate HTF entry filters read off the big-loser profile.

Each rule blocks a trend entry (tier, direction) at a minute from the HTF context alone. It is scored
twice: post hoc (the baseline trades it would have removed, in and out of sample) and re-simulated
through vpssim's GATE hook (blocking changes the trades that follow: a smaller tier may open instead,
supersedes differ), at a fixed 0.1 lot per year and on rolling 12-month accounts at the live bands.
"""
import numpy as np
import pandas as pd

import vpssim
from htf_loss_study import TFS, SPLIT, START, EA, FIXED, pf, md, features, big_losers

LV = {"M15": 1, "M30": 2, "H1": 3, "H4": 4}

# name -> (TF names the rule reads, tiers it applies to, rule on the feature dict -> True = block)
RULES = {}


def rule(name, tfs, tiers=("M15", "M30", "H1", "H4")):
    def deco(f):
        RULES[name] = (tfs, tiers, f)
        return f
    return deco


def gate(s, C, names):
    """GATE[lv, k] bit mask for vpssim: the OR of the named rules, both directions, every minute."""
    n = len(s.o)
    G = np.zeros((5, n), np.int8)
    KL, _, KLA = s.klarrays(True)[:3]
    k = np.arange(n)
    for name in names:
        tfs, tiers, f = RULES[name]
        for d, bit in ((1, 1), (-1, 2)):
            F = features(C, s.o, np.full(n, d), KL, KLA, k, only=tfs)
            with np.errstate(invalid="ignore"):
                m = np.asarray(f(F), bool)
            for t in tiers:
                G[LV[t]] |= np.where(m, bit, 0).astype(np.int8)
    return G


def posthoc(T, names):
    rows = []
    big = big_losers(T)
    ins = T.open < SPLIT
    for name in names:
        tfs, tiers, f = RULES[name]
        with np.errstate(invalid="ignore"):
            m = np.asarray(f({c: T[c].values for c in T.columns}), bool) & T.tier.isin(tiers).values
        kept = T[~m]
        rows.append({"rule": name, "blocked": int(m.sum()), "big losers caught": f"{(m & big).sum()} / {big.sum()}",
                     "blocked $/oz in": f"{T.oz[m & ins].sum():+,.0f}", "blocked $/oz out": f"{T.oz[m & ~ins].sum():+,.0f}",
                     "PF in": f"{pf(T.oz[ins]):.2f} → {pf(kept.oz[kept.open < SPLIT]):.2f}",
                     "PF out": f"{pf(T.oz[~ins]):.2f} → {pf(kept.oz[kept.open >= SPLIT]):.2f}"})
    return md(pd.DataFrame(rows))


def resim(s, C, configs, end, years, roll_eq=(100.0, 1000.0), start=START):
    rows, rolls = [], []
    for name, names in configs.items():
        extra = {}
        if isinstance(names, tuple):                 # (rules, extra vpssim switches)
            names, extra = names
        cf = dict(EA, **extra)
        if names:
            cf["gate"] = gate(s, C, names)
        r = {"config": name}
        for y, a, b in years:
            T, _, _ = s.run(a, b, 100000.0, risk=FIXED, **cf)
            r[y] = f"{pf(T.pnl / T.lots):.2f}"
        T, _, _ = s.run(start, end, 100000.0, risk=FIXED, **cf)
        po = T.pnl / T.lots
        tr = T[~T.tier.str.startswith("r")]
        r.update({"PF": f"{pf(po):.2f}", "$/oz": f"{po.sum():+,.0f}", "trades": len(T),
                  "worst trend $/oz": f"{(tr.pnl / tr.lots).min():+,.0f}",
                  "trend loss ≤ −50 $/oz": int(((tr.pnl / tr.lots) <= -50).sum())})
        rows.append(r)
        if not roll_eq:
            print(r, flush=True)
            continue
        starts = pd.date_range(START, pd.Timestamp(end) - pd.DateOffset(months=12), freq="14D")
        rr = {"config": name}
        for eq0 in roll_eq:
            ends, dds, ru = [], [], 0
            for st in starts:
                _, eq, x = s.run(st, st + pd.DateOffset(months=12), eq0, **cf)
                ends.append(eq.iloc[-1]); dds.append(((eq.cummax() - eq) / eq.cummax()).max()); ru += x is not None
            ends = np.array(ends)
            rr[f"${eq0:,.0f}: ruined / below / median"] = (f"{ru / len(starts) * 100:.0f}% / "
                                                          f"{np.mean(ends < eq0) * 100:.0f}% / ${np.median(ends):,.0f}")
        rolls.append(rr)
        print(r, rr, flush=True)
    if not roll_eq:
        return md(pd.DataFrame(rows))
    return md(pd.DataFrame(rows)), md(pd.DataFrame(rolls)), len(starts)


LOW = ("M15", "M30")
HIGH = ("H1", "H4")


@rule("A  M15/M30: price within 1 ATR(H4) of the H4 cloud (or in / under it)", ["H4"], LOW)
def _a(F):
    return F["cl_H4"] <= 1.0


@rule("B  M15/M30: price within 0.7 ATR(D1) of the D1 tenkan (or past it)", ["D1"], LOW)
def _b(F):
    return F["tk_D1"] < 0.7


@rule("C  M15/M30: price over 1 ATR(D1) on the wrong side of the D1 cloud", ["D1"], LOW)
def _c(F):
    return F["cl_D1"] < -1.0


@rule("D  H1/H4: price over 4.5 ATR(H4) beyond the H4 kijun (stretched)", ["H4"], HIGH)
def _d(F):
    return F["kj_H4"] > 4.5


@rule("E  every tier: H4 not aligned (no H1 stand-in), as a gate", ["H4"], LOW)
def _e(F):
    return F["al_H4"] < 1


CONFIGS = {
    "live VPS (§75 defaults)": [],
    "A  H4-cloud proximity": ["A  M15/M30: price within 1 ATR(H4) of the H4 cloud (or in / under it)"],
    "B  D1 tenkan stall": ["B  M15/M30: price within 0.7 ATR(D1) of the D1 tenkan (or past it)"],
    "C  D1 cloud against": ["C  M15/M30: price over 1 ATR(D1) on the wrong side of the D1 cloud"],
    "D  H4 stretch cap (H1/H4)": ["D  H1/H4: price over 4.5 ATR(H4) beyond the H4 kijun (stretched)"],
    "E  no H1 stand-in": ["E  every tier: H4 not aligned (no H1 stand-in), as a gate"],
    "A + B": None, "A + B + D": None, "A + B + C + D": None,
}
for k in ("A + B", "A + B + D", "A + B + C + D"):
    CONFIGS[k] = [n for n in RULES if n[0] in k.replace(" ", "").split("+")]
CONFIGS["§85 d1_all (D1 aligned on every tier)"] = ([], dict(d1_all=True))
CONFIGS["§85 d1_all + A + D"] = ([n for n in RULES if n[0] in "AD"], dict(d1_all=True))

YEARS = [("2023", "2023-04-15", "2024-01-01"), ("2024", "2024-01-01", "2025-01-01"),
         ("2025", "2025-01-01", "2026-01-01"), ("2026", "2026-01-01", "2026-11-14")]


def run_filters(s, C, T, end):
    out = ["### Post hoc: the baseline trades each rule would block (in = to 2024, out = 2025+)\n",
           posthoc(T, list(RULES))]
    e, r, n = resim(s, C, CONFIGS, end, YEARS)
    out += ["\n### Re-simulated with the gate: profit factor at a fixed 0.1 lot (per oz)\n", e,
            f"\n### Rolling accounts at the live bands: {n} starts every 14 days, 12 months each\n", r]
    return "\n".join(out)


HOLD = [(str(y), f"{y}-01-01", f"{y + 1}-01-01") for y in range(2017, 2023)]


def run_holdout():
    """The same rules, untouched, on 2017-2022 (data/XAUUSD-long.pkl), years the thresholds never saw."""
    from htf_loss_study import context
    s = vpssim.Sim("XAUUSD-long")
    C = context(s.df)
    e = resim(s, C, CONFIGS, "2023-01-01", HOLD, roll_eq=(), start="2017-01-01")
    return ("### Holdout 2017-2022, rules frozen: profit factor at a fixed 0.1 lot (per oz)\n\n"
            "MN1 key lines (§75 TP and reversals) only exist from 2021 in this file, so the baseline itself is "
            "not the live EA exactly before then; the comparison between rows is what counts.\n\n" + e)
