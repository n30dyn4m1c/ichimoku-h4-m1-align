#!/usr/bin/env python3
"""Paper runs R2 and R4 (research-paper/PAPER-PLAN.md §3.2) on the vps-sim simulator.

S1 (FREEZE.md) is the simulator with every switch off and the key-level TP off; every
trade is at the minimum lot (0.1 oz), so P/L is reported per ounce and measures the
signal without sizing. Variants are the R4 ablations; each is one switch on top of S1.

    python3 utilities/vps-sim/download.py --from-year 2009 --out XAUUSD-long   # once
    python3 utilities/paper/runs.py                       # every variant, 2010 .. end of data
    python3 utilities/paper/runs.py --only S1 topdown     # some variants
    python3 utilities/paper/runs.py --regress FROZEN_DIR  # S1 here == S1 in the frozen vpssim.py

Writes research-paper/results/<run-id>/: trades-<variant>.csv, summary.md, meta.json.
Every number it prints is [SIM]: HistData M1 bid, constant spread, no swaps or slippage.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import subprocess
import sys

import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SIMDIR = os.path.join(ROOT, "utilities", "vps-sim")

# Development data: everything the repo's design work looked at (PAPER-PLAN §2.6).
DEV_FROM = pd.Timestamp("2023-04-01")

VARIANTS = {                                  # name: (switches, what it tests)
    "S1": ({}, "frozen S1 (live logic of 2026-09-23)"),
    "topdown": (dict(td_top=5), "top-down: every tier needs M1..H4 all aligned (same gates and exits)"),
    "no_h1s": (dict(no_h1s=True), "H1 stand-in off: a flat H4 blocks every tier"),
    "no_d1": (dict(no_d1=True), "D1 filter off on the H4 tier"),
    "cloud_off": (dict(cloud_mode=1), "cloud-twist gate off"),
    "cloud_tier": (dict(cloud_mode=2), "cloud-twist gate on the tier TF only"),
    "cloud_now": (dict(cloud_mode=3), "cloud-twist gate: current + future cloud, tier TF and TF below"),
    "m5_base": (dict(chain_base=1), "no M1 in the chain (chain starts at M5, as notes §54)"),
    # Trend-only scope (author, 2026-12-09): the rule is for trending HTFs, not for HTF consolidation
    # or price in the cloud; the H1 stand-in stays. Objective test: D1 price and chikou clear of
    # tenkan, kijun and cloud in the trade's direction, for every tier.
    "T_d1trend": (dict(d1_all=True), "trend-only: D1 aligned for every tier (H1 stand-in kept)"),
}


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def pf(x):
    gp, gl = x[x > 0].sum(), -x[x < 0].sum()
    return gp / gl if gl else np.inf


def boot_ci(pnl, week, reps=2000, mean_block=4, seed=1):
    """Stationary block bootstrap (Politis-Romano) over calendar weeks: 95% CIs for PF and the
    mean P/L per trade. Weeks keep their gross profit, gross loss and trade count together."""
    df = pd.DataFrame(dict(p=pnl, w=week))
    g = df.groupby("w").p
    gp = g.apply(lambda s: s[s > 0].sum()).values
    gl = g.apply(lambda s: -s[s < 0].sum()).values
    n = g.size().values
    W = len(n)
    if W < 4:
        return (np.nan, np.nan), (np.nan, np.nan)
    rng = np.random.default_rng(seed)
    pfs, means = np.empty(reps), np.empty(reps)
    p_new = 1.0 / mean_block
    for r in range(reps):
        idx = np.empty(W, np.int64)
        i = rng.integers(W)
        for t in range(W):
            if t and rng.random() < p_new:
                i = rng.integers(W)
            idx[t] = i
            i = (i + 1) % W
        a, b, c = gp[idx].sum(), gl[idx].sum(), n[idx].sum()
        pfs[r] = a / b if b else np.inf
        means[r] = (a - b) / c if c else np.nan
    q = lambda v: (np.nanpercentile(v, 2.5), np.nanpercentile(v, 97.5))
    return q(pfs), q(means)


def table(T, key):
    rows = []
    for k, g in T.groupby(key):
        (pl, ph), (ml, mh) = boot_ci(g.oz.values, g.week.values)
        cum = g.sort_values("close").oz.cumsum()
        rows.append(dict(group=k, n=len(g), pf=pf(g.oz), pf_lo=pl, pf_hi=ph, mean=g.oz.mean(), mean_lo=ml,
                         mean_hi=mh, win=(g.oz > 0).mean() * 100, net=g.oz.sum(),
                         maxdd=(cum.cummax() - cum).max()))
    return pd.DataFrame(rows)


def fmt(df, first):
    out = [f"| {first} | trades | PF [95% CI] | mean $/oz [95% CI] | win % | net $/oz | max DD $/oz |",
           "|---|---:|---|---|---:|---:|---:|"]
    for r in df.itertuples():
        out.append(f"| {r.group} | {r.n} | {r.pf:.2f} [{r.pf_lo:.2f}, {r.pf_hi:.2f}] | "
                   f"{r.mean:+.2f} [{r.mean_lo:+.2f}, {r.mean_hi:+.2f}] | {r.win:.0f} | {r.net:+,.0f} | {r.maxdd:,.0f} |")
    return "\n".join(out)


def trades(sim, start, end, sw):
    T, _, _ = sim.run(start, end, 1e9, **sw)
    T = T[T.lvl < 5].copy()                       # trend tiers only (no §75 reversal trades exist with kl off)
    T["oz"] = T.pnl / T.lots
    T["year"] = T.open.dt.year
    T["week"] = T.close.dt.to_period("W-SUN").astype(str)
    T["period"] = np.where(T.open >= DEV_FROM, "development 2023-04..", "holdout 2010..2023-03")
    return T


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pair", default="XAUUSD-long")
    ap.add_argument("--from", dest="start", default="2010-01-01")
    ap.add_argument("--to", dest="end", default=None)
    ap.add_argument("--spread", type=float, default=0.30)
    ap.add_argument("--only", nargs="*", default=None)
    ap.add_argument("--run-id", default=None)
    ap.add_argument("--regress", default=None, help="directory holding the frozen vpssim.py (FREEZE.md)")
    a = ap.parse_args()

    sys.path.insert(0, SIMDIR)
    import vpssim as V
    risk0 = np.zeros_like(V.RISK_LIVE)

    if a.regress:                                 # same trades as the frozen simulator, switches off
        sys.path.insert(0, a.regress)
        import importlib.util
        spec = importlib.util.spec_from_file_location("vfrozen", os.path.join(a.regress, "vpssim.py"))
        F = importlib.util.module_from_spec(spec); spec.loader.exec_module(F)
        end = a.end or "2026-12-01"
        new = V.Sim(a.pair, a.spread, risk0).run(a.start, end, 1e9)[0]
        old = F.Sim(a.pair, a.spread, np.zeros_like(F.RISK_LIVE)).run(a.start, end, 1e9)[0]
        cols = ["lvl", "d", "ko", "kc", "lots", "pnl", "why"]
        same = len(new) == len(old) and (new[cols].values == old[cols].values).all()
        print(f"regression {a.pair} {a.start}..{end}: {len(new)} vs {len(old)} trades, identical={same}")
        sys.exit(0 if same else 1)

    sim = V.Sim(a.pair, a.spread, risk0)
    end = pd.Timestamp(a.end) if a.end else sim.df.index[-1]
    rid = a.run_id or f"{dt.date.today():%Y-%m-%d}-r2r4"
    out = os.path.join(ROOT, "research-paper", "results", rid)
    os.makedirs(out, exist_ok=True)
    names = a.only or list(VARIANTS)

    data = os.path.join(SIMDIR, "data", f"{a.pair}.pkl")
    meta = dict(run_id=rid, created=dt.datetime.now().isoformat(timespec="seconds"),
                git=subprocess.run(["git", "-C", ROOT, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip(),
                vpssim_sha256=sha(os.path.join(SIMDIR, "vpssim.py")), runs_sha256=sha(__file__),
                data=f"{a.pair}.pkl", data_sha256=sha(data), data_first=str(sim.df.index[0]), data_last=str(sim.df.index[-1]),
                period=[a.start, str(end)], spread=a.spread, lot=0.1, source="[SIM]",
                variants={n: dict(switches=VARIANTS[n][0], what=VARIANTS[n][1]) for n in names})
    md = [f"# {rid}: R2 holdout and R4 ablations [SIM]", "",
          f"Simulator `vpssim.py` sha256 `{meta['vpssim_sha256'][:16]}…`, data `{a.pair}.pkl` "
          f"({meta['data_first'][:10]} .. {meta['data_last'][:10]}, sha256 `{meta['data_sha256'][:16]}…`), "
          f"{a.start} .. {end:%Y-%m-%d}, constant spread ${a.spread:.2f}, every trade 0.1 oz, P/L per oz. "
          "No swaps, slippage or varying spread. CIs: stationary block bootstrap over weeks (mean block 4, 2,000 draws). "
          "Development data = trades opened from 2023-04-01 (the repo's design work); holdout = before.", ""]
    nhead = len(md)
    head = []
    for n in names:
        sw, what = VARIANTS[n]
        T = trades(sim, a.start, end, sw)
        T.drop(columns=["why"]).to_csv(os.path.join(out, f"trades-{n}.csv"), index=False)
        per = table(T, "period")
        md += [f"## {n}: {what}", "", "By period:", "", fmt(per, "period"), "",
               "By year:", "", fmt(table(T, "year"), "year"), "",
               "By tier, holdout only:", "", fmt(table(T[T.open < DEV_FROM], "tier"), "tier"), "",
               "By tier, development only:", "", fmt(table(T[T.open >= DEV_FROM], "tier"), "tier"), ""]
        for r in per.itertuples():
            head.append(f"| {n} | {r.group} | {r.n} | {r.pf:.2f} [{r.pf_lo:.2f}, {r.pf_hi:.2f}] | {r.mean:+.2f} | {r.net:+,.0f} |")
        print(f"{n}: " + "; ".join(f"{r.group}: n={r.n} PF {r.pf:.2f} [{r.pf_lo:.2f},{r.pf_hi:.2f}] "
                                   f"mean {r.mean:+.2f}/oz" for r in per.itertuples()), flush=True)
    top = ["## Headline: every variant by period", "",
           "| variant | period | trades | PF [95% CI] | mean $/oz | net $/oz |", "|---|---|---:|---|---:|---:|"] + head + [""]
    md = md[:nhead] + top + md[nhead:]
    open(os.path.join(out, "summary.md"), "w").write("\n".join(md) + "\n")
    json.dump(meta, open(os.path.join(out, "meta.json"), "w"), indent=1, default=str)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
