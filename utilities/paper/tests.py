#!/usr/bin/env python3
"""Paper tests R3, R5, R6 and the placebo (research-paper/PAPER-PLAN.md §3.2, §3.4) for the paper's two
systems: S1 (FREEZE.md) and T_d1trend (S1 plus a D1 trend for every tier: the author's gold-trend scope,
RESULTS.md). Fixed 0.1 lot, P/L per oz, on the vps-sim simulator. No vpssim.py change: spreads go in
through Sim.spread_series and the placebo through the alignment arrays.

    python3 utilities/paper/tests.py all            # costs, swaps, placebo, baselines, stats, regimes
    python3 utilities/paper/tests.py costs          # one part

Writes research-paper/results/<date>-tests/summary.md and meta.json. Every number is [SIM].
"""
import argparse
import datetime as dt
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import runs as R  # noqa: E402

sys.path.insert(0, R.SIMDIR)
import vpssim as V  # noqa: E402

SYSTEMS = {"S1": {}, "T_d1trend": dict(d1_all=True)}
PERIODS = [("holdout", "2010-01-01", "2023-04-01"), ("development", "2023-04-01", None)]
NOGATE = dict(max_spread=0.0)               # the 0.60 entry gate off, so wide spreads still trade


def cut(T, p):
    _, a, b = next(x for x in PERIODS if x[0] == p)
    m = T.open >= a
    if b:
        m &= T.open < b
    return T[m]


def stat(T):
    return R.pf(T.oz), T.oz.mean(), len(T)


class Ctx:
    def __init__(self, pair, start):
        self.sim = V.Sim(pair, 0.30, np.zeros_like(V.RISK_LIVE))
        self.start, self.end = start, self.sim.df.index[-1]
        self.base_spread = self.sim.spread_series
        self.cache = {}

    def trades(self, name, spread=0.30, bps=None, P=None, **extra):
        key = (name, spread, bps, P is not None, tuple(sorted(extra.items())))
        if P is None and key in self.cache:
            return self.cache[key]
        s = self.sim
        if bps is not None:
            s.spread_series = lambda sp, roll: s.o * bps * 1e-4
        P0 = s.P
        if P is not None:
            s.P = P
        try:
            T = R.trades(s, self.start, self.end, dict(SYSTEMS[name], spread=spread, **NOGATE, **extra))
        finally:
            s.spread_series = self.base_spread
            s.P = P0
        if P is None:
            self.cache[key] = T
        return T


# ------------------------------------------------------------------ R5 costs
def costs(c, md):
    md += ["## R5 — costs", "",
           "Constant spread (round trip, $ per oz) and a spread proportional to price (bp of the price; "
           "1 bp = $0.30 at $3,000). The live 0.60 entry gate is off here so wide spreads still trade. "
           "Slippage is not modelled separately: x ticks of slippage per side is the same as a spread wider "
           "by 2x ticks, so read it off the constant-spread rows.", ""]
    out = {}
    for name in SYSTEMS:
        rows = []
        for sp in [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.75, 1.0]:
            T = c.trades(name, sp)
            rows.append(("$%.2f" % sp, sp) + tuple(v for p in ("holdout", "development") for v in stat(cut(T, p))))
        for b in [0.5, 1.0, 1.5, 2.0]:
            T = c.trades(name, 0.0, bps=b)
            rows.append((f"{b:g} bp", None) + tuple(v for p in ("holdout", "development") for v in stat(cut(T, p))))
        md += [f"### {name}", "", "| spread | holdout PF | holdout $/oz | holdout trades | development PF | "
               "development $/oz | development trades |", "|---|---:|---:|---:|---:|---:|---:|"]
        md += [f"| {r[0]} | {r[2]:.2f} | {r[3]:+.2f} | {r[4]} | {r[5]:.2f} | {r[6]:+.2f} | {r[7]} |" for r in rows]
        be = {}
        const = [r for r in rows if r[1] is not None]
        for j, p in ((3, "holdout"), (6, "development")):
            xs, ys = [r[1] for r in const], [r[j] for r in const]
            be[p] = next((xs[i] + (xs[i + 1] - xs[i]) * ys[i] / (ys[i] - ys[i + 1])
                          for i in range(len(xs) - 1) if ys[i] > 0 >= ys[i + 1]), None)
        md += ["", "Break-even constant spread (mean P/L per trade crosses zero, linear between grid points): "
               + ", ".join(f"{p} " + (f"**${v:.2f}**" if v is not None else ("above $1.00" if const[-1][3 if p == 'holdout' else 6] > 0 else "below $0.00"))
                           for p, v in be.items()), ""]
        out[name] = be
    return out


# ------------------------------------------------------------------ swaps (post hoc)
def nights(o, cl):
    """Rollovers held: server midnights into Tue..Sat-equivalents, Wednesday night charged three times."""
    n = np.zeros(len(o))
    for i, (a, b) in enumerate(zip(o, cl)):
        d = pd.date_range(a.normalize() + pd.Timedelta(days=1), b.normalize(), freq="D")
        d = d[d.dayofweek.isin([1, 2, 3, 4])]          # rollover at the start of Tue..Fri (Mon..Thu nights)
        n[i] = len(d) + 2 * (d.dayofweek == 3).sum()   # Wed night (into Thu) is the triple swap
    return n


def swaps(c, md):
    md += ["## R5 — swaps (post hoc)", "",
           "XM's GOLDm# swap rates are not in the repo (open question Q6), so a cost per oz per night is charged "
           "on every position, long or short (conservative: short gold swaps can be positive), with Wednesday "
           "night tripled. Applied to the $0.30 trades.", "",
           "| system | period | mean nights held | PF no swap | $0.02 | $0.05 | $0.10 | $0.20 |", "|---|---|---:|---:|---:|---:|---:|---:|"]
    for name in SYSTEMS:
        T = c.trades(name, 0.30).copy()
        T["nights"] = nights(T.open, T.close)
        for p in ("holdout", "development"):
            x = cut(T, p)
            md.append(f"| {name} | {p} | {x.nights.mean():.2f} | {R.pf(x.oz):.2f} | "
                      + " | ".join(f"{R.pf(x.oz - r * x.nights):.2f}" for r in (0.02, 0.05, 0.10, 0.20)) + " |")
    md.append("")


# ------------------------------------------------------------------ placebo
def placebo(c, md, n=20, seed=7):
    md += ["## Placebo — the H4 and D1 trend shifted in time", "",
           f"The H4 and D1 alignment and the H4 cloud twist (rows A[H4], A[D1], FAR[H4]) are rolled by a random "
           f"offset between 60 and 700 trading days, {n} draws; everything below H4 and every exit is real. This "
           "keeps how often the higher timeframes trend but breaks when. p = share of placebos with a PF at least "
           "the real one. $0.30 spread.", "",
           "| system | period | real PF | placebo PF median | placebo PF 5–95% | p |", "|---|---|---:|---:|---:|---:|"]
    rng = np.random.default_rng(seed)
    A, FAR, NOW, CT, CB, ATR, BID = c.sim.P
    offs = rng.integers(60 * 1380, 700 * 1380, n)
    res = {name: {p: [] for p, _, _ in PERIODS} for name in SYSTEMS}
    for off in offs:
        A2, F2 = A.copy(), FAR.copy()
        A2[5], A2[6], F2[5] = np.roll(A[5], off), np.roll(A[6], off), np.roll(FAR[5], off)
        for name in SYSTEMS:
            T = c.trades(name, 0.30, P=(A2, F2, NOW, CT, CB, ATR, BID))
            for p, _, _ in PERIODS:
                res[name][p].append(R.pf(cut(T, p).oz))
    for name in SYSTEMS:
        T = c.trades(name, 0.30)
        for p, _, _ in PERIODS:
            real, v = R.pf(cut(T, p).oz), np.array(res[name][p])
            md.append(f"| {name} | {p} | {real:.2f} | {np.median(v):.2f} | {np.percentile(v, 5):.2f}–"
                      f"{np.percentile(v, 95):.2f} | {(v >= real).mean():.2f} |")
    md.append("")


# ------------------------------------------------------------------ R3 baselines
def daily_pnl(T, idx):
    return T.groupby(T.close.dt.normalize()).oz.sum().reindex(idx, fill_value=0.0)


def baselines(c, md):
    df = c.sim.df
    d = df.c.resample("1D").last().dropna()
    d = d[d.index.dayofweek < 5]
    chg = d.diff().fillna(0.0)
    rules = {"buy and hold": pd.Series(1.0, index=d.index)}
    for L in (63, 252):
        rules[f"TSMOM {L}d"] = np.sign(d / d.shift(L) - 1).shift(1).fillna(0.0)
    rules["MA 50/200"] = np.sign(d.rolling(50).mean() - d.rolling(200).mean()).shift(1).fillna(0.0)
    pnl = {}
    for k, pos in rules.items():
        cost = pos.diff().abs().fillna(pos.abs()) / 2 * 0.30       # $0.30 per round trip, a flip = one round trip
        pnl[k] = pos * chg - cost
    for name in SYSTEMS:
        pnl[name] = daily_pnl(c.trades(name, 0.30), d.index)
    md += ["## R3 — baselines (daily P/L per oz, $0.30 per round trip)", "",
           "Buy-and-hold, time-series momentum (sign of the 63- or 252-day return, held 1 oz long or short) and a "
           "50/200-day moving-average rule, against the two systems' daily P/L (each trade 1 oz, summed by close "
           "day; the systems can hold several tiers at once). Sharpe = mean / sd of daily P/L × √252. "
           "Random-entry baseline with the same exits: not run (needs a change inside the simulator's entry loop).", "",
           "| rule | holdout $/oz per year | holdout Sharpe | development $/oz per year | development Sharpe |",
           "|---|---:|---:|---:|---:|"]
    sl = lambda s, p: s[(s.index >= pd.Timestamp(dict((x[0], x[1]) for x in PERIODS)[p])) &
                        (s.index < pd.Timestamp(dict((x[0], x[2] or "2100-01-01") for x in PERIODS)[p]))]
    for k, s in pnl.items():
        cells = []
        for p in ("holdout", "development"):
            x = sl(s, p)
            cells += [f"{x.mean() * 252:+,.0f}", f"{x.mean() / x.std() * np.sqrt(252):.2f}"]
        md.append(f"| {k} | " + " | ".join(cells) + " |")
    md += ["", "Is the systems' P/L just trend exposure? OLS of each system's daily P/L on TSMOM 252d and "
           "buy-and-hold (both together); alpha in $/oz per year with its t-statistic (plain OLS errors).", "",
           "| system | period | corr with TSMOM 252d | corr with buy-and-hold | alpha $/oz per year | t(alpha) | beta TSMOM | beta B&H |",
           "|---|---|---:|---:|---:|---:|---:|---:|"]
    for name in SYSTEMS:
        for p in ("holdout", "development"):
            y = sl(pnl[name], p).values
            X = np.column_stack([np.ones(len(y)), sl(pnl["TSMOM 252d"], p).values, sl(pnl["buy and hold"], p).values])
            b, *_ = np.linalg.lstsq(X, y, rcond=None)
            e = y - X @ b
            se = np.sqrt(np.diag(np.linalg.inv(X.T @ X)) * (e @ e) / (len(y) - 3))
            md.append(f"| {name} | {p} | {np.corrcoef(y, X[:, 1])[0, 1]:.2f} | {np.corrcoef(y, X[:, 2])[0, 1]:.2f} | "
                      f"{b[0] * 252:+,.0f} | {b[0] / se[0]:.2f} | {b[1]:.3f} | {b[2]:.3f} |")
    md.append("")


# ------------------------------------------------------------------ R6 statistics
def weekly(T):
    return T.groupby(T.close.dt.to_period("W-SUN")).oz.sum()


def boot_mean(x, reps=4000, block=4, seed=3):
    rng = np.random.default_rng(seed)
    x = np.asarray(x); W = len(x); m = np.empty(reps)
    for r in range(reps):
        idx = np.empty(W, np.int64); i = rng.integers(W)
        for t in range(W):
            if t and rng.random() < 1 / block:
                i = rng.integers(W)
            idx[t] = i; i = (i + 1) % W
        m[r] = x[idx].mean()
    return np.percentile(m, [2.5, 97.5]), (m <= 0).mean()


def dsr(sr, n_obs, skew, kurt, n_trials, var_sr):
    """Deflated Sharpe ratio (Bailey and López de Prado 2014), per-period Sharpe; returns the probability."""
    from math import erf, sqrt, e
    em = 0.5772156649
    Phi = lambda z: 0.5 * (1 + erf(z / sqrt(2)))
    from statistics import NormalDist
    Z = NormalDist().inv_cdf
    sr0 = sqrt(var_sr) * ((1 - em) * Z(1 - 1 / n_trials) + em * Z(1 - 1 / (n_trials * e)))
    return Phi((sr - sr0) * sqrt(n_obs - 1) / sqrt(1 - skew * sr + (kurt - 1) / 4 * sr ** 2))


def stats(c, md):
    md += ["## R6 — paired comparisons and the deflated Sharpe ratio", "",
           "Paired: weekly net P/L per oz of two variants on the same weeks; the mean weekly difference with a "
           "stationary block bootstrap CI (mean block 4 weeks, 4,000 draws) and the one-sided bootstrap p that "
           "the difference is ≤ 0. $0.30 spread, live entry gate on (as RESULTS.md).", "",
           "| comparison | period | mean weekly difference $/oz [95% CI] | p (≤ 0) |", "|---|---|---|---|"]
    sim = c.sim
    W = {n: R.trades(sim, c.start, c.end, sw) for n, sw in
         [("S1", {}), ("T_d1trend", dict(d1_all=True)), ("topdown", dict(td_top=5))]}
    for a, b in (("T_d1trend", "S1"), ("topdown", "S1")):
        for p in ("holdout", "development"):
            wa, wb = weekly(cut(W[a], p)), weekly(cut(W[b], p))
            ix = wa.index.union(wb.index)
            dlt = wa.reindex(ix, fill_value=0) - wb.reindex(ix, fill_value=0)
            (lo, hi), pv = boot_mean(dlt.values)
            md.append(f"| {a} − {b} | {p} | {dlt.mean():+.2f} [{lo:+.2f}, {hi:+.2f}] | {pv:.3f} |")
    sw = {n: v[0] for n, v in R.VARIANTS.items()}
    srs = {}
    for n, s in sw.items():
        x = weekly(cut(R.trades(sim, c.start, c.end, s), "development"))
        srs[n] = x.mean() / x.std()
    var_sr = np.var(list(srs.values()), ddof=1)
    md += ["", f"Deflated Sharpe ratio on weekly net P/L. The variance of Sharpe across trials is taken from the "
           f"{len(srs)} R4 variants on the development data (weekly SR sd {np.sqrt(var_sr):.3f}); the number of "
           "trials is not known until the variant census (E7) is done, so a range is shown. The repo holds about "
           "86 experimental EAs plus simulator configurations.", "",
           "| system | period | weekly SR | annualised | PSR (vs 0) | DSR, 10 trials | 50 | 100 | 200 |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for n in ("S1", "T_d1trend"):
        for p in ("holdout", "development"):
            x = weekly(cut(W[n], p)).values
            sr = x.mean() / x.std()
            sk, ku = pd.Series(x).skew(), pd.Series(x).kurt() + 3
            psr = dsr(sr, len(x), sk, ku, 2, 1e-12)
            md.append(f"| {n} | {p} | {sr:.3f} | {sr * np.sqrt(52):.2f} | {psr:.3f} | "
                      + " | ".join(f"{dsr(sr, len(x), sk, ku, k, var_sr):.3f}" for k in (10, 50, 100, 200)) + " |")
    md.append("")


# ------------------------------------------------------------------ regimes
def regimes(c, md):
    d = c.sim.df.c.resample("1D").last().dropna()
    vol = np.log(d).diff().rolling(20).std() * np.sqrt(252) * 100
    vol = vol.shift(1)
    md += ["## Regimes — realised volatility at entry", "",
           "20-day realised volatility of daily gold closes (annualised, known before the entry day), split into "
           "terciles over 2010–2026. $0.30 spread.", "",
           "| system | period | low vol PF (n) | mid vol PF (n) | high vol PF (n) |", "|---|---|---|---|---|"]
    q = vol.quantile([1 / 3, 2 / 3]).values
    md.insert(len(md) - 2, f"Tercile edges: {q[0]:.1f}% and {q[1]:.1f}% a year.\n")
    for name in SYSTEMS:
        T = c.trades(name, 0.30).copy()
        v = vol.reindex(T.open.dt.normalize()).values
        T["vt"] = np.digitize(v, q)
        for p in ("holdout", "development"):
            x = cut(T, p)
            md.append(f"| {name} | {p} | " + " | ".join(
                f"{R.pf(x[x.vt == i].oz):.2f} ({(x.vt == i).sum()})" for i in range(3)) + " |")
    md.append("")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("part", nargs="*", default=["all"],
                    choices=["all", "costs", "swaps", "placebo", "baselines", "stats", "regimes"])
    ap.add_argument("--pair", default="XAUUSD-long")
    ap.add_argument("--from", dest="start", default="2010-01-01")
    ap.add_argument("--placebos", type=int, default=20)
    ap.add_argument("--run-id", default=None)
    a = ap.parse_args()
    parts = ["costs", "swaps", "placebo", "baselines", "stats", "regimes"] if "all" in a.part else a.part
    c = Ctx(a.pair, a.start)
    rid = a.run_id or f"{dt.date.today():%Y-%m-%d}-tests"
    out = os.path.join(R.ROOT, "research-paper", "results", rid)
    os.makedirs(out, exist_ok=True)
    md = [f"# {rid}: paper tests [SIM]", "",
          f"Systems: S1 and T_d1trend (S1 + D1 aligned for every tier). Fixed 0.1 lot, P/L per oz, "
          f"{a.start} .. {c.end:%Y-%m-%d}, data `{a.pair}.pkl`. Holdout = trades opened 2010-01-01 .. 2023-03-31, "
          "development = from 2023-04-01. Simulator: HistData M1 bid, no slippage, no intra-minute order.", ""]
    meta = dict(run_id=rid, created=dt.datetime.now().isoformat(timespec="seconds"), parts=parts,
                vpssim_sha256=R.sha(os.path.join(R.SIMDIR, "vpssim.py")), runs_sha256=R.sha(R.__file__),
                tests_sha256=R.sha(__file__), data_sha256=R.sha(os.path.join(R.SIMDIR, "data", f"{a.pair}.pkl")),
                systems=SYSTEMS, placebos=a.placebos, source="[SIM]")
    for p in parts:
        print("running", p, flush=True)
        if p == "costs":
            meta["break_even"] = costs(c, md)
        elif p == "placebo":
            placebo(c, md, a.placebos)
        else:
            globals()[p](c, md)
        open(os.path.join(out, "summary.md"), "w").write("\n".join(md) + "\n")
    json.dump(meta, open(os.path.join(out, "meta.json"), "w"), indent=1, default=str)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
