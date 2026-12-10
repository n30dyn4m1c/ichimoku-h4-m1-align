#!/usr/bin/env python3
"""Notes §86: where the live VPS EA's big M15-H4 losses happen on the higher timeframes, and whether
that context makes a usable HTF entry filter. vpssim.py, live VPS build (§75 defaults = keylevel_study.EA).

    python3 utilities/vps-sim/download.py
    python3 utilities/vps-sim/download.py --from-year 2015 --out XAUUSD-long   # W1/MN1 clouds need it
    python3 utilities/vps-sim/htf_loss_study.py autopsy    # loser profile + feature bins
    python3 utilities/vps-sim/htf_loss_study.py filters    # candidate filters, post hoc and re-simulated
    python3 utilities/vps-sim/htf_loss_study.py holdout    # the same rules, frozen, on 2017-2022
    python3 utilities/vps-sim/htf_loss_study.py all        # all three, to results/2026-12-10-htf-losses/

Every feature is read at the entry minute from the last CLOSED bar of its timeframe (MT5 shift 1) and
the minute's open price, so the EA could compute it live. Signed features are multiplied by the trade's
direction d: positive = in the trade's favour (a long above the H4 cloud has cl_H4 > 0).

    cl_TF    distance beyond the cloud under the bar, ATR(TF) units (negative: inside or wrong side)
    kj_TF    distance from the kijun (stretch), ATR(TF)
    tk_TF    distance from the tenkan, ATR(TF)
    tkx_TF   tenkan minus kijun, ATR(TF)
    ks_TF    kijun change over the last 5 closed bars, ATR(TF) (0 = flat kijun)
    fut_TF   future cloud twist (+1 with the trade, -1 against)
    al_TF    the family's alignment on TF (+1 with, 0 none, -1 against)
    age_TF   closed TF bars the alignment has been with the trade (0 if not aligned)
    rng_TF   place in the last 52 closed bars' range, 1 = at the extreme in the trade's direction
    vol_TF   ATR(14) / its 100-bar mean
    bar_TF   last closed bar's body in the trade's direction, ATR(TF)
    room     distance to the nearest H4-MN1 key line ahead (tenkan, kijun, Span A/B), ATR(H4)
    back     distance to the nearest such line behind, ATR(H4)
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vpssim  # noqa: E402
from keylevel_study import EA, FIXED, pf, md  # noqa: E402

OUT = os.path.join(vpssim.HERE, "results", "2026-12-10-htf-losses")
START = "2023-04-15"
TFS = {"H1": 60, "H4": 240, "D1": 1440, "W1": "W"}
SPLIT = "2025-01-01"                     # in-sample (rules are read here) / out-of-sample
AGG = {"o": "first", "h": "max", "l": "min", "c": "last"}


# ------------------------------------------------------------------ context arrays
def tfbars(src, m):
    if m == "W":
        key = src.index.normalize() - pd.to_timedelta((src.index.dayofweek + 1) % 7, unit="D")
        r = src.groupby(key).agg(AGG)
        return r, (r.index + pd.Timedelta(days=7)).values
    r = src.resample(f"{m}min", label="left", closed="left", origin="start_day").agg(AGG).dropna()
    return r, (r.index + pd.Timedelta(minutes=m)).values


def context(main, pair="XAUUSD"):
    """Per-TF Ichimoku context of the last closed bar, mapped onto every M1 minute of main."""
    path = os.path.join(vpssim.HERE, "data", f"{pair}-long.pkl")
    src = vpssim.load(pair + "-long") if os.path.exists(path) else main
    t = main.index.values
    C = {}
    for name, m in TFS.items():
        r, close_t = tfbars(src, m)
        h, l, c = r.h, r.l, r.c
        mid = lambda n: (h.rolling(n).max() + l.rolling(n).min()) / 2
        tk, kj = mid(9), mid(26)
        fa, fb = (tk + kj) / 2, mid(52)
        sa, sb = fa.shift(26), fb.shift(26)
        tr = pd.concat([h - l, (h - c.shift()).abs(), (l - c.shift()).abs()], axis=1).max(axis=1)
        atr = tr.rolling(14).mean()
        x = vpssim.ichi(r)
        al = pd.Series(x["align"])
        run = al.groupby((al != al.shift()).cumsum()).cumcount() + 1          # bars in the current state
        cols = dict(tk=tk, kj=kj, ct=np.fmax(sa, sb), cb=np.fmin(sa, sb), fut=np.sign(fa - fb), atr=atr,
                    ks=kj - kj.shift(5), al=al.values, run=run.values, hi=h.rolling(52).max(),
                    lo=l.rolling(52).min(), vol=atr / atr.rolling(100).mean(), body=c - r.o)
        ix = np.searchsorted(close_t, t, side="right") - 1
        ok = ix >= 0
        jx = np.clip(ix, 0, None)
        for k, v in cols.items():
            v = np.asarray(v, float)
            C[f"{k}_{name}"] = np.where(ok, v[jx], np.nan)
    return C


def features(C, px, d, KL, KLA, k, only=None):
    """Feature columns (signed by d) at the minutes k (arrays), price px; only = the TF names to build."""
    F = {}
    for n in (only or TFS):
        a = C[f"atr_{n}"][k]
        edge = np.where(d == 1, C[f"ct_{n}"][k], C[f"cb_{n}"][k])
        F[f"cl_{n}"] = d * (px - edge) / a
        F[f"kj_{n}"] = d * (px - C[f"kj_{n}"][k]) / a
        F[f"tk_{n}"] = d * (px - C[f"tk_{n}"][k]) / a
        F[f"tkx_{n}"] = d * (C[f"tk_{n}"][k] - C[f"kj_{n}"][k]) / a
        F[f"ks_{n}"] = d * C[f"ks_{n}"][k] / a
        F[f"fut_{n}"] = d * C[f"fut_{n}"][k]
        F[f"al_{n}"] = d * C[f"al_{n}"][k]
        F[f"age_{n}"] = np.where(F[f"al_{n}"] > 0, C[f"run_{n}"][k], 0)
        hi, lo = C[f"hi_{n}"][k], C[f"lo_{n}"][k]
        F[f"rng_{n}"] = np.where(d == 1, px - lo, hi - px) / (hi - lo)
        F[f"vol_{n}"] = C[f"vol_{n}"][k]
        F[f"bar_{n}"] = d * C[f"body_{n}"][k] / a
    if only is not None:
        return F
    a4 = KLA[3, k]
    L = KL[3:7, :, k].reshape(16, -1)                    # H4..MN1 x (tenkan, kijun, Span A, Span B)
    rel = (L - px) * d / a4
    F["room"] = np.nanmin(np.where(rel > 0, rel, np.nan), axis=0)
    F["back"] = np.nanmin(np.where(rel <= 0, -rel, np.nan), axis=0)
    return F


# ------------------------------------------------------------------ the baseline trades
def baseline(s, end):
    T, _, _ = s.run(START, end, 100000.0, risk=FIXED, **EA)
    T = T[T.tier.isin(["M15", "M30", "H1", "H4"])].copy()        # trend trades, M5 is off
    T["oz"] = T.pnl / T.lots
    T["d"] = T.d.astype(int)
    k = T.ko.values
    T["atr_tier"] = [s.P[5][lv + 1, kk] for lv, kk in zip(T.lvl, k)]
    T["R"] = T.oz / (2 * T.atr_tier)                    # in units of the 2 x ATR(tier) the lot is sized on
    T["px"] = s.o[k]
    return T


def attach(s, T, C):
    KL, _, KLA = s.klarrays(True)[:3]
    F = features(C, T.px.values, T.d.values, KL, KLA, T.ko.values)
    for c, v in F.items():
        T[c] = v
    T["hour"] = T.open.dt.hour
    T["dow"] = T.open.dt.dayofweek
    return T, list(F) + ["hour", "dow"]


def big_losers(T, q=0.10):
    """Per tier, the worst q of trades by $/oz (the tiers' scales differ)."""
    cut = T.groupby("tier").oz.transform(lambda x: x.quantile(q))
    return T.oz <= cut


# ------------------------------------------------------------------ reports
def autopsy(T, feats):
    big = big_losers(T)
    T = T.assign(big=big)
    out = []
    loss = -T.oz[T.oz < 0].sum()
    out.append(f"Trend trades M15-H4, fixed 0.1 lot, {T.open.min():%Y-%m-%d} .. {T.close.max():%Y-%m-%d}: "
               f"{len(T)} trades, PF {pf(T.oz):.2f}, {T.oz.sum():+,.0f} $/oz\n")
    out.append(f"Big losers = the worst 10% of each tier by $/oz: {big.sum()} trades, "
               f"{-T.oz[big].sum():,.0f} $/oz = {-T.oz[big].sum() / loss * 100:.0f}% of all gross loss.\n")
    rows = []
    for tier, g in T.groupby("tier"):
        b = g[g.big]
        rows.append({"tier": tier, "trades": len(g), "PF": f"{pf(g.oz):.2f}", "$/oz": f"{g.oz.sum():+,.0f}",
                     "big losers": len(b), "their $/oz": f"{b.oz.sum():+,.0f}",
                     "share of tier loss": f"{-b.oz.sum() / -g.oz[g.oz < 0].sum() * 100:.0f}%",
                     "median R": f"{b.R.median():.2f}",
                     "exits": ", ".join(f"{r} {n}" for r, n in b.reason.value_counts().items())})
    out.append("### Big losers per tier\n\n" + md(pd.DataFrame(rows)))
    rows = []
    for f in feats:
        w, b, a = T[T.oz > 0][f], T[T.big][f], T[f]
        rows.append({"feature": f, "all median": f"{a.median():.2f}", "winners": f"{w.median():.2f}",
                     "big losers": f"{b.median():.2f}",
                     "shift (big − win) / IQR": f"{(b.median() - w.median()) / (a.quantile(.75) - a.quantile(.25) + 1e-9):+.2f}"})
    R = pd.DataFrame(rows)
    R["_s"] = R["shift (big − win) / IQR"].astype(float).abs()
    R = R.sort_values("_s", ascending=False).drop(columns="_s")
    out.append("### Feature medians: winners vs big losers (sorted by the gap)\n\n" + md(R))
    out.append("### Feature quintiles: PF and big-loser share per bin, in-sample (to 2024) | out-of-sample (2025+)\n")
    ins = T.open < SPLIT
    for f in R.feature[:20]:
        v = T[f]
        if v.nunique() <= 6:
            bins = v
        else:
            qs = np.unique(np.nanquantile(v[ins], [0, .2, .4, .6, .8, 1]))
            qs[0], qs[-1] = -np.inf, np.inf
            bins = pd.cut(v, qs)
        rows = []
        for b, g in T.groupby(bins, observed=True):
            gi, go = g[g.open < SPLIT], g[g.open >= SPLIT]
            rows.append({"bin": str(b), "n": len(g), "PF in": f"{pf(gi.oz):.2f}", "PF out": f"{pf(go.oz):.2f}",
                         "$/oz in": f"{gi.oz.sum():+,.0f}", "$/oz out": f"{go.oz.sum():+,.0f}",
                         "big-loser share": f"{g.big.mean() * 100:.0f}%"})
        out.append(f"**{f}**\n\n" + md(pd.DataFrame(rows)))
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["autopsy", "filters", "holdout", "all"])
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    if a.mode in ("holdout", "all"):
        from htf_filters import run_holdout      # noqa: E402
        t = run_holdout()
        print(t, flush=True)
        open(os.path.join(OUT, "holdout.md"), "w").write(t)
        if a.mode == "holdout":
            return
    s = vpssim.Sim()
    end = s.df.index[-1]
    C = context(s.df)
    T, feats = attach(s, baseline(s, end), C)
    B = T[big_losers(T)].sort_values("oz")
    B.drop(columns=["lvl", "ko", "kc", "why"]).round(3).to_csv(os.path.join(OUT, "big_losers.csv"), index=False)
    if a.mode in ("autopsy", "all"):
        t = autopsy(T, feats)
        print(t, flush=True)
        open(os.path.join(OUT, "autopsy.md"), "w").write(t)
    if a.mode in ("filters", "all"):
        from htf_filters import run_filters      # noqa: E402  (second stage, below)
        t = run_filters(s, C, T, end)
        print(t)
        open(os.path.join(OUT, "filters.md"), "w").write(t)


if __name__ == "__main__":
    main()
