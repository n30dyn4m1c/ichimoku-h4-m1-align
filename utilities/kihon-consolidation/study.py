#!/usr/bin/env python3
"""Do Gold consolidations, and the trends after them, last a kihon suchi number of bars? (notes §97)

One clock for both phases: a trend ends, and a consolidation starts, when the Chikou is back in the
candle 26 bars back. The consolidation ends at the next EA alignment that is confirmed by the 9th
candle. Lengths on D1 down to M1 are compared with mirrored gold series put through the same pipeline.
Definitions, test method and verdict rules: investigations/consolidation-kihon/SPECS.md.

The first version of the study (§96: a breakout had to close outside the range, no confirmation, no
trend lengths) is this file at commit c924bdb, with SPECS-v1.md and results/2026-12-22/.

Usage (from the repo root):
    pip install -r utilities/vps-sim/requirements.txt matplotlib
    python3 utilities/vps-sim/download.py --from-year 2009 --out XAUUSD-long
    python3 utilities/kihon-consolidation/study.py selftest     # checks on the counter and on the test itself
    python3 utilities/kihon-consolidation/study.py recount      # 10 gold consolidations and trends, counted twice
    python3 utilities/kihon-consolidation/study.py run          # everything, into results/<date>-confirmed/
"""
import argparse
import datetime as dt
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
from numba import njit

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "vps-sim"))
import vpssim                                                              # noqa: E402

KIHON = [9, 17, 26, 33, 42, 51, 65, 76, 83, 97, 101, 129, 172, 200, 226, 257, 676]
MAIN = [k for k in KIHON if k <= 257]           # the contrast uses these
JUDGED = ["D1", "H4", "H1", "M30", "M15", "M5", "M1"]
TFS = ["MN", "W1"] + JUDGED
RULE = {"MN": "MS", "W1": "W-MON", "D1": 1440, "H4": 240, "H1": 60, "M30": 30, "M15": 15, "M5": 5, "M1": 1}
SETTINGS = [(9, 26, 52), (10, 30, 60), (7, 22, 44)]
SPLIT = np.datetime64("2018-01-01")
SEED = 20261222
LMAX = 700                                      # histogram bins 0..LMAX; the last one holds everything longer
CONFIRM = 9                                     # candles until a breakout is confirmed, the breakout bar being 1
# name: (settings, candles to confirm, breakout must close outside the range)
VARIANTS = {"base": (SETTINGS[0], CONFIRM, False), "10/30/60": (SETTINGS[1], CONFIRM, False),
            "7/22/44": (SETTINGS[2], CONFIRM, False), "confirmed at 17": (SETTINGS[0], 17, False),
            "confirmed at 26": (SETTINGS[0], 26, False), "no confirmation": (SETTINGS[0], 1, False),
            "outside the range": (SETTINGS[0], CONFIRM, True)}
CFG = list(VARIANTS) + ["from extreme"]         # histograms kept per series; the last has consolidations only
PHASES = ["consolidation", "trend"]
ALPHA_STRICT = 0.05 / len(JUDGED)               # what the hardest Holm step asks for
THREADS = os.cpu_count() or 1


# ------------------------------------------------------------------ data
def resample(df, tf):
    """Same resampling as vpssim.build(); the last bar is dropped because it may be unfinished."""
    if tf == "M1":
        return df.iloc[:-1]
    r = RULE[tf]
    kw = dict(origin="start_day") if isinstance(r, int) else {}
    out = df.resample(f"{r}min" if isinstance(r, int) else r, label="left", closed="left", **kw).agg(
        {"o": "first", "h": "max", "l": "min", "c": "last"}).dropna()
    return out.iloc[:-1]


def gold(tfs=TFS):
    df = vpssim.load("XAUUSD-long")
    return {tf: resample(df, tf) for tf in tfs}


def ohlc(r):
    return tuple(np.ascontiguousarray(r[k].values, dtype=np.float64) for k in "ohlc")


# ------------------------------------------------------------------ the pipeline
@njit(nogil=True, cache=True)
def roll_mid(h, l, n, out):
    """(highest high + lowest low) / 2 over n bars; NaN until n bars exist."""
    ih = il = 0
    for t in range(len(h)):
        a = t - n + 1
        if ih < a:
            ih = a
            for j in range(a + 1, t + 1):
                if h[j] >= h[ih]:
                    ih = j
        elif h[t] >= h[ih]:
            ih = t
        if il < a:
            il = a
            for j in range(a + 1, t + 1):
                if l[j] <= l[il]:
                    il = j
        elif l[t] <= l[il]:
            il = t
        out[t] = (h[ih] + l[il]) / 2 if a >= 0 else np.nan


@njit(nogil=True, cache=True)
def align(h, l, c, p, tn, kj, sb, out):
    """vpssim.ichi()'s `align` for settings p = (tenkan, kijun, senkou B); the shift is the kijun period.
    tn, kj, sb are work arrays. Lines that don't exist yet are ignored, as in ichi()."""
    roll_mid(h, l, p[0], tn)
    roll_mid(h, l, p[1], kj)
    roll_mid(h, l, p[2], sb)
    s = p[1]
    for t in range(len(c)):
        out[t] = 0
        if t < s:
            continue
        x, b = c[t], t - s
        up = x > h[b] and not x <= tn[t] and not x <= kj[t] and not x <= tn[b] and not x <= kj[b]
        dn = x < l[b] and not x >= tn[t] and not x >= kj[t] and not x >= tn[b] and not x >= kj[b]
        for q in (b, b - s):                    # the cloud under this bar, and under the bar s bars back
            if q >= 0 and (up or dn):
                fa, fb = (tn[q] + kj[q]) / 2, sb[q]
                up = up and not x <= fa and not x <= fb
                dn = dn and not x >= fa and not x >= fb
        if up:
            out[t] = 1
        elif dn:
            out[t] = -1


@njit(nogil=True, cache=True)
def walk(h, l, c, al, s, confirm, need_range, att, con):
    """Splits a series into phases. Returns the number of rows in att and con.
    att, one row per breakout attempt: consolidation start (-1 before the first trend), candle 1, direction,
        1 confirmed / 0 failed / -1 undecided at the end of the data, bar where the Chikou is back (-1 = never).
    con, one row per consolidation: start, candle 1 of the confirmed breakout (-1 = still open), extreme bar of
        the trend before (first occurrence, start bar included), direction before, direction after, 1 = started
        past the candle (0 = inside). A direct reversal has start == candle 1."""
    n, na, nc, S, t = len(c), 0, 0, -1, 0
    hi, lo = -np.inf, np.inf                    # range of the consolidation before bar t
    while t < n:
        d = al[t]
        if d == 0 or (need_range and S >= 0 and t > S and not (c[t] > hi if d == 1 else c[t] < lo)):
            hi, lo = max(hi, h[t]), min(lo, l[t])
            t += 1
            continue
        f = t + 1                               # the bar where the Chikou is back in price
        while f < n and (c[f] > h[f - s] if d == 1 else c[f] < l[f - s]):
            f += 1
        last = t + confirm - 1
        if confirm == 1:
            ok = 1
        elif f <= last:
            ok = 0 if f < n else -1
        else:
            ok = int(c[last] > c[t] if d == 1 else c[last] < c[t])
        att[na, 0], att[na, 1], att[na, 2], att[na, 3], att[na, 4] = S, t, d, ok, f if f < n else -1
        na += 1
        if ok == -1:
            break
        if ok == 0:                             # same consolidation; look again from the bar where it failed
            q = min(f, last)
            for j in range(t, q):
                hi, lo = max(hi, h[j]), min(lo, l[j])
            t = q
            continue
        if S >= 0:
            con[nc - 1, 1], con[nc - 1, 4] = t, d
        if f == n:
            break
        x = t
        for j in range(t + 1, f + 1):
            if h[j] > h[x] if d == 1 else l[j] < l[x]:
                x = j
        past = c[f] < l[f - s] if d == 1 else c[f] > h[f - s]
        con[nc, 0], con[nc, 1], con[nc, 2], con[nc, 3], con[nc, 4], con[nc, 5] = f, -1, x, d, 0, past
        nc += 1
        S, t, hi, lo = f, f, -np.inf, np.inf
    return na, nc


@njit(nogil=True, cache=True)
def tally(con, nc, col, split, out):
    """Consolidation lengths by half. col 0 counts from the start bar, 2 from the trend's extreme.
    Direct reversals go to bin 0 in both; the open one at the end is dropped."""
    for i in range(nc):
        if con[i, 1] >= 0:
            L = 0 if con[i, 0] == con[i, 1] else con[i, 1] - con[i, col]
            out[0 if con[i, 0] < split else 1, min(L, out.shape[1] - 1)] += 1


@njit(nogil=True, cache=True)
def tally_trend(att, na, split, out):
    """Trend lengths of every attempt by half (candle 1's half); trends still open at the end are dropped."""
    for i in range(na):
        if att[i, 4] >= 0:
            out[0 if att[i, 1] < split else 1, min(att[i, 4] - att[i, 1], out.shape[1] - 1)] += 1


@njit(nogil=True, cache=True)
def chain(p0, F, G, flip, h, l, c):
    """Rebuild prices from per-bar factors on the previous close: F as they were, G mirrored."""
    h[0], l[0], c[0] = p0[1], p0[2], p0[3]
    pc = p0[3]
    for t in range(1, len(c)):
        if flip[t]:
            h[t], l[t], c[t] = pc * G[t, 0], pc * G[t, 1], pc * G[t, 2]
        else:
            h[t], l[t], c[t] = pc * F[t, 0], pc * F[t, 1], pc * F[t, 2]
        pc = c[t]


def factors(o, h, l, c):
    """Per-bar (high, low, close, open) factors on the previous close: as they were, and mirrored around
    the average log return (the mirrored high comes from the low and vice versa)."""
    pc = np.concatenate([c[:1], c[:-1]])
    m = (c[-1] / c[0]) ** (2 / (len(c) - 1))    # exp(2 x average log return per bar)
    return (np.stack([h / pc, l / pc, c / pc, o / pc], axis=1),
            np.stack([m * pc / l, m * pc / h, m * pc / c, m * pc / o], axis=1))


def flips(key, n):
    return np.unpackbits(np.frombuffer(np.random.default_rng(key).bytes(n // 8 + 1), np.uint8))[:n]


class Work:
    """Buffers for one series length."""
    def __init__(self, n):
        self.h, self.l, self.c, self.a, self.b, self.d = (np.empty(n) for _ in range(6))
        self.al, self.al2 = np.empty(n, np.int8), np.empty(n, np.int8)
        self.att, self.con = np.empty((n, 5), np.int64), np.empty((n, 6), np.int64)


def events(h, l, c, variant="base", w=None):
    """(attempts, consolidations) as views of the buffers in w."""
    w = w or Work(len(c))
    p, confirm, need_range = VARIANTS[variant]
    align(h, l, c, p, w.a, w.b, w.d, w.al)
    na, nc = walk(h, l, c, w.al, p[1], confirm, need_range, w.att, w.con)
    return w.att[:na], w.con[:nc]


def hists(h, l, c, split, w, full=True):
    """One series -> histograms [config, phase, half, length]. full=False: the base configuration only."""
    out = np.zeros((len(CFG) if full else 1, 2, 2, LMAX + 1), np.int32)
    old = None
    for i, (p, confirm, need_range) in enumerate(list(VARIANTS.values())[:None if full else 1]):
        if p != old and not (p == SETTINGS[0] and i):
            align(h, l, c, p, w.a, w.b, w.d, w.al if i == 0 else w.al2)
        old = p
        na, nc = walk(h, l, c, w.al if p == SETTINGS[0] else w.al2, p[1], confirm, need_range, w.att, w.con)
        tally(w.con, nc, 0, split, out[i, 0])
        tally_trend(w.att, na, split, out[i, 1])
        if i == 0 and full:
            tally(w.con, nc, 2, split, out[-1, 0])
    return out


def mirrored(bars, key, sims, split=0, full=True, threads=THREADS):
    """Histograms [sim, config, phase, half, length] of `sims` mirrored series. Series i depends only on (key, i)."""
    o, h, l, c = bars
    F, G = factors(o, h, l, c)
    p0 = (o[0], h[0], l[0], c[0])
    out = np.zeros((sims, len(CFG) if full else 1, 2, 2, LMAX + 1), np.int32)

    def job(k):
        w = Work(len(c))
        for i in range(k, sims, threads):
            chain(p0, F, G, flips([SEED, *key, i], len(c)), w.h, w.l, w.c)
            out[i] = hists(w.h, w.l, w.c, split, w, full)
    if threads == 1:
        job(0)
    else:
        with ThreadPoolExecutor(threads) as ex:
            list(ex.map(job, range(threads)))
    return out


# ------------------------------------------------------------------ statistics on histograms [..., length]
def windows(tol=1, numbers=MAIN):
    """Per number: the lengths within tol, and those tol+1..5 bars away that are in no number's window."""
    inside = {k + j for k in numbers for j in range(-tol, tol + 1)}
    W = [[k + j for j in range(-tol, tol + 1)] for k in numbers]
    B = [[k + s * j for s in (-1, 1) for j in range(tol + 1, 6) if k + s * j not in inside] for k in numbers]
    return W, B


def counts(H, tol=1, numbers=MAIN):
    """W and B counts per number: arrays [..., number]."""
    W, B = windows(tol, numbers)
    return (np.stack([H[..., w].sum(-1) for w in W], -1), np.stack([H[..., b].sum(-1) for b in B], -1))


def contrast(H, tol=1):
    w, b = (x.sum(-1) for x in counts(H, tol))
    return w / np.maximum(w + b, 1)


def raw_share(H, tol=1):
    """Share of lengths of 8 or more that lie within tol of any kihon number."""
    ins = sorted({k + j for k in KIHON for j in range(-tol, tol + 1)})
    ins = [i for i in ins if i >= 8]
    return H[..., ins].sum(-1) / np.maximum(H[..., 8:].sum(-1), 1)


def rank_p(g, m):
    """One-sided: how often a mirrored series does at least as well as gold."""
    return (1 + np.sum(m >= g, axis=0)) / (1 + len(m))


def lift_p(Hg, Hm, stat=contrast, **kw):
    g, m = stat(Hg, **kw), stat(Hm, **kw)
    return dict(gold=float(g), null=float(m.mean()), lift=float(g / m.mean()), p=float(rank_p(g, m)))


def holm(p):
    p = np.asarray(p, float)
    o, out = np.argsort(p), np.empty(len(p))
    out[o] = np.minimum(1, np.maximum.accumulate(p[o] * (len(p) - np.arange(len(p)))))
    return out


def bh(p):
    """Benjamini-Hochberg adjusted p-values; NaN entries are not counted as tests."""
    p = np.asarray(p, float)
    out, ok = np.full(len(p), np.nan), np.flatnonzero(~np.isnan(p))
    o = ok[np.argsort(p[ok])]
    q = p[o] * len(o) / np.arange(1, len(o) + 1)
    out[o] = np.minimum(1, np.minimum.accumulate(q[::-1])[::-1])
    return out


def plant(H, share, rng):
    """Move each length 2-5 bars from a kihon number, with probability `share`, to within ±1 of the nearest."""
    H = H.copy()
    inside = {k + j for k in MAIN for j in (-1, 0, 1)}
    for x in range(4, MAIN[-1] + 6):
        k = min(MAIN, key=lambda k: abs(k - x))
        if x in inside or abs(k - x) > 5:
            continue
        mv = rng.binomial(H[:, x], share)
        a = rng.binomial(mv, 1 / 3)
        b = rng.binomial(mv - a, 1 / 2)
        H[:, x] -= mv
        for j, v in ((-1, a), (0, b), (1, mv - a - b)):
            H[:, k + j] += v
    return H


def smallest_lift(Hm, alpha, key):
    """The lift found 80% of the time at p < alpha when a pattern is planted in the mirrored series."""
    null = contrast(Hm)
    s = np.sort(null)
    i = len(s) + 1 - int(np.ceil(alpha * (len(s) + 1) - 1e-9))
    if i >= len(s):
        return float("inf")                     # too few series to reach this p-value at all
    crit = s[i]                                 # a contrast above it has p < alpha
    rng = np.random.default_rng([SEED, *key])
    prev = (1.0, float(np.mean(null > crit)))
    for share in np.concatenate([np.arange(0.004, 0.06, 0.004), np.linspace(0.06, 1, 48)]):
        x = contrast(plant(Hm, share, rng))
        cur = (float(x.mean() / null.mean()), float(np.mean(x > crit)))
        if cur[1] >= 0.8:
            return prev[0] + (cur[0] - prev[0]) * (0.8 - prev[1]) / (cur[1] - prev[1])
        prev = cur
    return float("inf")


SCAN = np.arange(2, 111)


def scan(Hg, Hm):
    """Every length 2..110: its count against the lengths up to 5 bars away (local share), as a z-score on
    the mirrored series. Threshold: 95% of mirrored series have no |z| above it anywhere in the scan.
    Lengths expected fewer than twice are not scanned (NaN), because their z-scores mean nothing."""
    def local(H):
        near = np.stack([H[..., max(1, x - 5):x + 6].sum(-1) for x in SCAN], -1)
        return H[..., SCAN] / np.maximum(near, 1)
    g, m = local(Hg), local(Hm)
    mu, sd = m.mean(0), m.std(0)
    ok = Hm[:, SCAN].mean(0) >= 2
    mu, sd = np.where(ok, mu, np.nan), np.where(ok, sd, np.nan)
    z = (g - mu) / sd
    if not ok.any():
        return dict(z=z, ratio=z, p=z, limit=np.nan)
    top = np.nanmax(np.abs((m - mu) / sd), axis=1)
    pw = np.where(ok, (1 + np.sum(top[:, None] >= np.abs(z), axis=0)) / (1 + len(top)), np.nan)
    return dict(z=z, ratio=g / mu, p=pw, limit=float(np.quantile(top, 0.95)))


def quantile(H, q):
    """Quantile of lengths >= 1 from a histogram."""
    x = np.cumsum(H[1:])
    if x[-1] == 0:
        return None
    return int(np.searchsorted(x, q * x[-1]) + 1)


# ------------------------------------------------------------------ separate recount, plain Python
def recount(h, l, c, b0, d, p=SETTINGS[0]):
    """From a confirmed breakout at bar b0 (direction d), find the next consolidation and the trend after it
    straight from the definitions, slicing the raw bars each time. Shares no code with align()/walk().
    Returns (start, candle 1, direction, end of the trend after, failed attempts), or None if the data ends first."""
    tk, kj, sb = p
    n = len(c)

    def mid(t, k):
        return (max(h[t - k + 1:t + 1]) + min(l[t - k + 1:t + 1])) / 2

    def aligned(t):
        old = t - kj
        levels = [mid(t, tk), mid(t, kj), mid(old, tk), mid(old, kj)]
        for q in (old, old - kj):
            levels += [(mid(q, tk) + mid(q, kj)) / 2, mid(q, sb)]
        if all(c[t] > v for v in levels + [h[old]]):
            return 1
        return -1 if all(c[t] < v for v in levels + [l[old]]) else 0

    def back(t, side):
        """First bar after t where the Chikou is back in price; n if there is none."""
        return next((j for j in range(t + 1, n) if (c[j] <= h[j - kj] if side == 1 else c[j] >= l[j - kj])), n)

    start = t = back(b0, d)
    failed = 0
    while t < n:
        side = aligned(t)
        if side == 0:
            t += 1
            continue
        end, ninth = back(t, side), t + 8
        if end > ninth and (c[ninth] - c[t]) * side > 0:
            return (start, t, side, end, failed) if end < n else None
        failed += 1
        t = min(end, ninth)
    return None


def ten_recounts():
    """2 consolidations each on D1, H4 and H1, 1 each on M30 to M1, with the trends after them, picked at random
    and counted again from bars built here from the M1 file by floor division (not by resample())."""
    df = vpssim.load("XAUUSD-long")
    rng, rows = np.random.default_rng(SEED), []
    for tf in JUDGED:
        r = resample(df, tf)
        att, con = events(*ohlc(r)[1:])
        end = dict(zip(att[:, 1].tolist(), att[:, 4].tolist()))
        ok = [i for i in range(1, len(con)) if con[i, 1] >= 0 and con[i - 1, 1] > 200 and end[con[i, 1]] >= 0]
        for i in sorted(rng.choice(ok, 2 if tf in ("D1", "H4", "H1") else 1, replace=False)):
            b0, s, e, d = con[i - 1, 1], con[i, 0], con[i, 1], con[i, 4]
            f = end[e]
            first = (r.index[s], r.index[e], int(d), r.index[f], int(np.sum((att[:, 0] == s) & (att[:, 3] == 0))))
            t0, t1 = r.index[b0 - 150], r.index[f] + pd.Timedelta(minutes=RULE[tf])
            raw = df[(df.index >= t0) & (df.index < t1)]
            bars = {}
            for t, o, h, l, c in zip(raw.index, *(raw[k].tolist() for k in "ohlc")):
                m = t.hour * 60 + t.minute
                key = t.normalize() + pd.Timedelta(minutes=m - m % RULE[tf])
                q = bars.setdefault(key, [o, h, l, c])
                q[1], q[2], q[3] = max(q[1], h), min(q[2], l), c
            T = list(bars)
            got = recount(*map(list, list(zip(*bars.values()))[1:]), T.index(r.index[b0]), con[i - 1, 4])
            again = (T[got[0]], T[got[1]], got[2], T[got[3]], got[4]) if got else None
            rows.append(dict(tf=tf, start=str(first[0])[:16], breakout=str(first[1])[:16], bars=int(e - s),
                             direction="bull run" if d == 1 else "selloff", trend_end=str(first[3])[:16], trend_bars=int(f - e),
                             failed_attempts=first[4], recount=f"{got[1] - got[0]} / {got[3] - got[1]}" if got else None,
                             match=bool(again == first and got[1] - got[0] == e - s and got[3] - got[1] == f - e)))
    return rows


# ------------------------------------------------------------------ selftest
def check(ok, text):
    print(("PASS  " if ok else "FAIL  ") + text, flush=True)
    if not ok:
        check.failed += 1


check.failed = 0


def hand_made(*parts, first_drop=25.2):
    """120 bars rising 1 a bar (an uptrend), then a drop on bar 120 that puts the Chikou back in the candle 26
    bars back, then `parts`: a number n = n flat bars at that level, a list = closes relative to the level,
    "back" = one close at the close 26 bars before it, which ends a trend. The flat level starts on bar 120."""
    c = [1000.0 + i for i in range(120)]
    lvl = c[-1] - first_drop
    for p in parts:
        c += [c[-26]] if isinstance(p, str) else [lvl] * p if isinstance(p, int) else [lvl + x for x in p]
    c = np.array(c)
    return c + 0.5, c - 0.5, c


def random_bars(n, rng, steps=20, vol=1e-3, cluster=0.0, drift=0.0):
    """Random-walk bars built from `steps` small moves each; cluster > 0 makes calm and busy spells."""
    s = np.full(n, vol)
    if cluster:
        e = rng.standard_normal(n) * cluster
        x = np.empty(n)
        x[0] = 0
        for t in range(1, n):
            x[t] = 0.97 * x[t - 1] + e[t]
        s = vol * np.exp(x)
    p = rng.standard_normal((n, steps))
    p *= (s / np.sqrt(steps))[:, None]
    p += drift / steps
    end = np.cumsum(p.sum(1))
    o = np.concatenate([[0.0], end[:-1]])
    np.cumsum(p, axis=1, out=p)
    b = [o, o + np.maximum(p.max(1), 0), o + np.minimum(p.min(1), 0), end]
    return tuple(1000 * np.exp(v) for v in b)


def test_counter():
    print("\nCounter on hand-made series (the consolidation always starts on bar 120)")
    run = lambda n, step=1: [step * (100 + i) for i in range(n)]            # a jump, then n - 1 more bars the same way
    B = 120
    # name, parts, attempts (start, candle 1, side, confirmed, end), consolidations (start, candle 1, side after, past)
    cases = [
        ("bull run after 40 bars, trend of 20", hand_made(40, run(20), "back"),
         [(B, 160, 1, 1, 180)], [(B, 160, 1, 0), (180, -1, 0, 0)]),
        ("selloff after 60 bars, trend of 12", hand_made(60, run(12, -2), "back"),
         [(B, 180, -1, 1, 192)], [(B, 180, -1, 0), (192, -1, 0, 0)]),
        ("trend of exactly 9 is confirmed", hand_made(30, run(9), "back"),
         [(B, 150, 1, 1, 159)], [(B, 150, 1, 0), (159, -1, 0, 0)]),
        ("trend of 8 is a failed attempt", hand_made(30, run(8), 5),
         [(B, 150, 1, 0, 158)], [(B, -1, 0, 0)]),
        ("failed after 3 bars, then a bull run on bar 90", hand_made(30, run(3), 57, run(15), "back"),
         [(B, 150, 1, 0, 153), (B, 210, 1, 1, 225)], [(B, 210, 1, 0), (225, -1, 0, 0)]),
        ("clear for 12 bars but candle 9 is no further: failed", hand_made(30, [100 - i / 2 for i in range(12)], 5),
         [(B, 150, 1, 0, 162)], [(B, -1, 0, 0)]),
        ("fails at candle 9, which starts the next attempt", hand_made(30, [100] + [90] * 7 + [99 + i for i in range(12)], "back"),
         [(B, 150, 1, 0, 170), (B, 158, 1, 1, 170)], [(B, 158, 1, 0), (170, -1, 0, 0)]),
        ("direct reversal, length 0", hand_made([-i for i in range(15)], "back", first_drop=500),
         [(B, 120, -1, 1, 135)], [(B, 120, -1, 1), (135, -1, 0, 0)]),
        ("still open at the end", hand_made(50), [], [(B, -1, 0, 0)]),
        ("breakout undecided at the end", hand_made(50, run(5)), [(B, 170, 1, -1, -1)], [(B, -1, 0, 0)]),
        ("trend still open at the end", hand_made(50, run(15)), [(B, 170, 1, 1, -1)], [(B, 170, 1, 0)])]
    for name, x, A, C in cases:
        for side, y in ((1, x), (-1, (3000 - x[1], 3000 - x[0], 3000 - x[2]))):
            att, con = events(*y)
            got = ([tuple(r) for r in att[1:].tolist()], [tuple(r) for r in con[:, [0, 1, 4, 5]].tolist()])
            want = ([(s, b, d * side, k, f) for s, b, d, k, f in A], [(s, b, d * side, k) for s, b, d, k in C])
            check(got == want and att[0].tolist()[2:] == [side, 1, B], f"{name}{'' if side == 1 else ', upside down'}: {got[0]}")
    x = cases[4][1]
    check(events(*x, "no confirmation")[1][0, 1] == 150, "the same failed attempt does end it without confirmation")
    x = hand_made(40, run(3), 40, [90 + i / 2 for i in range(15)], "back")      # 160-162 spike to 102, 203 breaks out at 90
    check(events(*x)[1][0, 1] == 203 and len(events(*x, "outside the range")[1]) == 1 and events(*x, "outside the range")[1][0, 1] == -1,
          "a breakout inside the range (after a higher failed attempt) counts, but not in the 'outside the range' variant")
    H = hists(*cases[0][1], 0, Work(181))
    check(H[0, 0].sum() == H[0, 0, 1, 40] == 1 and H[-1, 0, 1, 41] == 1 and H[0, 1, 1, 20] == 1,
          "histograms: 40 from the start bar, 41 from the trend's high, trend of 20")
    H = hists(*hand_made(50, run(15)), 0, Work(185))[0]
    check(H[0].sum() == 1 and H[1].sum() == 1, "a trend open at the end is dropped, the consolidation before it is kept")

    rng = np.random.default_rng([SEED, 1])
    o, h, l, c = random_bars(60_000, rng, cluster=0.15)
    df = pd.DataFrame(dict(o=o, h=h, l=l, c=c))
    w = Work(len(c))
    att, con = events(h, l, c, w=w)
    check(np.array_equal(w.al, vpssim.ichi(df)["align"]), "align equals vpssim.ichi() on 60,000 random bars")
    same = True
    for cut in rng.integers(500, 59_000, 40):
        a, k = events(h[:cut], l[:cut], c[:cut])
        # what is known at the cut: an attempt is decided at candle 9 or when the Chikou is back, if sooner
        when = np.minimum(np.where(att[:, 4] < 0, len(c), att[:, 4]), att[:, 1] + CONFIRM - 1)
        A = att[when < cut].copy()
        A[A[:, 4] >= cut, 4] = -1
        K = con[con[:, 0] < cut].copy()
        gone = (K[:, 1] < 0) | (K[:, 1] + CONFIRM - 1 >= cut)
        K[gone, 1], K[gone, 4] = -1, 0
        same &= np.array_equal(a[a[:, 3] >= 0], A) and np.array_equal(k, K)
    check(same, "no look-ahead past candle 9: cutting the series at 40 places leaves everything decided before unchanged")
    L = [x.tolist() for x in (h, l, c)]
    end = dict(zip(att[:, 1].tolist(), att[:, 4].tolist()))
    k = np.flatnonzero(con[:-2, 1] > 200)[:600]
    fails = np.array([np.sum((att[:, 0] == con[i + 1, 0]) & (att[:, 3] == 0)) for i in k])
    ok = [recount(*L, con[i, 1], con[i, 4]) == (*con[i + 1, [0, 1, 4]], end[con[i + 1, 1]], q) for i, q in zip(k, fails)]
    check(all(ok) and len(ok) > 300, f"plain-Python recount agrees on {sum(ok)} of {len(ok)} random-walk consolidations and the trends after them "
                   f"({fails.sum()} failed attempts, {np.sum(con[k + 1, 0] == con[k + 1, 1])} direct reversals)")


def test_mirror():
    print("\nMirrored series")
    b = random_bars(50_000, np.random.default_rng([SEED, 2]), cluster=0.15, drift=1e-5)
    F, G = factors(*b)
    for name, X in (("original", F), ("mirrored", G)):
        check(np.all(X[:, 0] >= X[:, 1:].max(1) - 1e-12) and np.all(X[:, 1] <= X.min(1) + 1e-12),
              f"every {name} bar is valid: high >= open, close, low and low <= open, close")
    check(np.allclose(F[:, 0] / F[:, 1], G[:, 0] / G[:, 1], rtol=1e-12), "every bar keeps its size, log(high / low)")
    mu = np.log(b[3][-1] / b[3][0]) / (len(F) - 1)
    check(np.allclose(np.log(F[:, 2]) - mu, mu - np.log(G[:, 2]), atol=1e-12),
          "returns are mirrored around the average return, so the drift is kept")
    h, l, c = (np.empty(len(F)) for _ in range(3))
    chain([x[0] for x in b], F, G, np.zeros(len(F), np.uint8), h, l, c)
    check(all(np.allclose(x, y, rtol=1e-9) for x, y in zip((h, l, c), b[1:])), "with no bar flipped the chain returns the input")
    f = flips([SEED, 3, 0], 1_000_000)
    check(abs(f.mean() - 0.5) < 0.002, f"half the bars are flipped ({f.mean():.4f})")
    a, z = mirrored(b, (3,), 8, threads=1, full=False), mirrored(b, (3,), 8, full=False)
    check(np.array_equal(a, z), "same seed gives the same series, whatever the number of threads")


def test_random_walk(bars=8_000_000, parts=8):
    print(f"\nRandom walk of {bars / 1e6:.0f} million bars against the table in SPECS.md")

    def job(i):
        _, h, l, c = random_bars(bars // parts, np.random.default_rng([SEED, 4, i]))
        w, out, k = Work(len(c)), np.zeros((2, 2, LMAX + 1), np.int64), []
        for j, v in enumerate(("base", "10/30/60")):
            att, con = events(h, l, c, v, w)
            H = np.zeros((2, 2, LMAX + 1), np.int64)
            tally(con, len(con), 0, 0, H[0])
            tally_trend(att, len(att), 0, H[1])
            out[j] = H.sum(1)
            k.append((np.sum(att[:, 3] == 1), np.sum(att[:, 3] >= 0)))
        return out, np.array(k)
    with ThreadPoolExecutor(THREADS) as ex:
        got = list(ex.map(job, range(parts)))
    H, k = sum(x[0] for x in got), sum(x[1] for x in got)
    haz = lambda x, n: 100 * x[n] / x[n:].sum()
    rng, N = np.random.default_rng([SEED, 5]), np.array(KIHON)
    moves = rng.integers(3, 6, (1000, len(N))) * rng.choice([-1, 1], (1000, len(N)))
    want = dict(consolidation=(27, 69, (2.2, 3.6, 4.1), (2.7, 3.5, 3.9), 0.35, 0.27, 990),
                trend=(9, 40, (4.1, 4.2, 8.5), (3.1, 3.9, 7.7), 0.40, 0.26, 999))
    for i, (ph, (wm, w9, wa, wb, ws, wn, wins)) in enumerate(want.items()):
        x = H[0, i]
        med, q90 = quantile(x, 0.5), quantile(x, 0.9)
        check(abs(med - wm) <= 1 and abs(q90 - w9) <= 2, f"{ph}: median / 90th percentile {med} / {q90} (table {wm} / {w9}), {x[1:].sum():,} lengths")
        for y, ns, ww, s in ((x, (17, 25, 26), wa, "9/26/52"), (H[1, i], (26, 29, 30), wb, "10/30/60")):
            g = [haz(y, n) for n in ns]
            check(max(abs(a - b) for a, b in zip(g, ww)) < 0.4, f"{ph}, {s}: chance of ending on bar {ns} is "
                  f"{', '.join(f'{v:.1f}%' for v in g)} (table {', '.join(f'{v}%' for v in ww)})")
        share = lambda ks: x[sorted({q + j for q in ks for j in (-1, 0, 1) if 8 <= q + j < LMAX})].sum() / x[8:].sum()
        kihon, sets = share(N), np.array([share(N + m) for m in moves])
        check(abs(kihon - ws) < 0.03 and abs(sets.mean() - wn) < 0.03 and np.sum(kihon > sets) >= wins,
              f"{ph}: within ±1 of a kihon number {kihon:.1%} (table {ws:.0%}), shifted sets {sets.mean():.1%} ({wn:.0%}); "
              f"kihon beats {np.sum(kihon > sets)} of 1,000 sets on pure noise")
    check(abs(k[0, 0] / k[0, 1] - 0.36) < 0.02, f"{k[0, 0] / k[0, 1]:.1%} of {k[0, 1]:,} attempts are confirmed (table 36%)")


def test_false_alarms(series=400, mirrors=99, n=27_000):
    print(f"\nFalse alarms: {series} random series the size of H4, each tested against {mirrors} mirrored copies of itself")

    def job(i):
        b = random_bars(n, np.random.default_rng([SEED, 6, i]), cluster=0.15, drift=2e-5)
        g = hists(*b[1:], 0, Work(n), full=False)[0].sum(1)
        m = mirrored(b, (6, i), mirrors, full=False, threads=1)[:, 0].sum(2)
        return [lift_p(g[j], m[:, j]) for j in (0, 1)]
    with ThreadPoolExecutor(THREADS) as ex:
        r = list(ex.map(job, range(series)))
    for j, ph in enumerate(PHASES):
        p, lift = np.array([x[j]["p"] for x in r]), np.array([x[j]["lift"] for x in r])
        a = np.mean(p <= 0.05)
        check(0.02 <= a <= 0.085, f"{ph}: {a:.1%} come out at p <= 0.05 (want about 5%); at p <= 0.5: {np.mean(p <= 0.5):.1%}; "
                                  f"average lift {lift.mean():.3f}")


def test_planted(sims=200):
    print(f"\nPlanted pattern in {sims} mirrored gold series: smallest lift found 80% of the time")
    print("      TF    phase          lengths per series   at p < 0.05   at p < 0.05/7 (hardest Holm step)")
    small = {ph: [] for ph in PHASES}
    for tf, r in gold(JUDGED).items():
        H = mirrored(ohlc(r), (TFS.index(tf),), sims, full=False)[:, 0].sum(2)
        for j, ph in enumerate(PHASES):
            x = [smallest_lift(H[:, j], a, (7, TFS.index(tf), j)) for a in (0.05, ALPHA_STRICT)]
            small[ph].append(x[0])
            print(f"      {tf:<6}{ph:<15}{H[:, j, 1:].sum(1).mean():>18,.0f}{x[0]:>14.3f}{x[1]:>14.3f}", flush=True)
    for ph, a in small.items():
        check(1.2 < a[0] < 1.9, f"{ph}: D1 needs a large lift (the trial said about 1.5)")
        check(1.1 < a[1] < 1.4, f"{ph}: H4 needs a moderate lift (trial about 1.2)")
        check(max(a[2:]) < 1.15, f"{ph}: H1 and below find small lifts (trial about 1.1)")


def selftest(a):
    t = time.time()
    for f in (test_counter, test_mirror, test_random_walk, test_false_alarms, test_planted):
        f()
    print(f"\n{'ALL CHECKS PASSED' if not check.failed else f'{check.failed} CHECKS FAILED'} in {time.time() - t:.0f} s")
    return 1 if check.failed else 0


def show_recount(a):
    rows = ten_recounts()
    print(pd.DataFrame(rows).to_string(index=False))
    print(f"{sum(r['match'] for r in rows)} of {len(rows)} agree")
    return 0 if all(r["match"] for r in rows) else 1


# ------------------------------------------------------------------ do breakouts at kihon times work better?
@njit(nogil=True, cache=True)
def shuffled(v, lab, first, seed, reps):
    """Mean difference kihon - near, averaged over neighbourhoods with weights n1 n0 / (n1 + n0), for the real
    labels (entry 0) and for labels shuffled inside each neighbourhood. v and lab are sorted by neighbourhood,
    and first[j]..first[j+1] is neighbourhood j."""
    np.random.seed(seed)
    out = np.zeros(reps + 1)
    tot = 0.0
    for j in range(len(first) - 1):
        a, b = first[j], first[j + 1]
        n, n1 = b - a, lab[a:b].sum()
        n0 = n - n1
        if n1 == 0 or n0 == 0:
            continue
        x, S = v[a:b].copy(), v[a:b].sum()
        w = n1 * n0 / n
        tot += w
        s1 = 0.0
        for i in range(n):
            if lab[a + i]:
                s1 += x[i]
        out[0] += w * (s1 / n1 - (S - s1) / n0)
        k = min(n1, n0)                         # draw the smaller group
        for r in range(1, reps + 1):
            s1 = 0.0
            for i in range(k):
                q = np.random.randint(i, n)
                x[i], x[q] = x[q], x[i]
                s1 += x[i]
            if k != n1:
                s1 = S - s1
            out[r] += w * (s1 / n1 - (S - s1) / n0)
    return out / tot if tot > 0 else out * np.nan


def timing(h, l, c, att, reps=5000):
    """confirm: are attempts at a kihon count of bars since the consolidation started confirmed more often than
    attempts 2-5 bars from the same number? move: for the confirmed ones, the move in the breakout direction from
    candle 9 over the next 26 bars, in ATR(14) at candle 9."""
    pc = np.r_[np.nan, c[:-1]]
    atr = pd.Series(np.maximum(h, pc) - np.minimum(l, pc)).rolling(14).mean().values
    a = att[(att[:, 0] >= 0) & (att[:, 3] >= 0)]
    K = np.array(MAIN)
    L = a[:, 1] - a[:, 0]
    near = np.argmin(np.abs(L[:, None] - K), axis=1)
    dist = np.abs(L - K[near])
    nine = a[:, 1] + CONFIRM - 1
    later = np.minimum(nine + 26, len(c) - 1)
    nine = np.minimum(nine, len(c) - 1)
    out = {}
    for name, v, ok in (("confirm", a[:, 3].astype(float), np.ones(len(a), bool)),
                        ("move", a[:, 2] * (c[later] - c[nine]) / atr[nine], (a[:, 3] == 1) & (later == nine + 26) & (atr[nine] > 0))):
        o = np.flatnonzero(ok & (dist <= 5))
        o = o[np.argsort(near[o], kind="stable")]
        k = dist[o] <= 1
        x = shuffled(v[o], k.astype(np.int64), np.searchsorted(near[o], np.arange(len(MAIN) + 1)), SEED, reps)
        avg = lambda y: float(y.mean()) if len(y) else np.nan
        out[name] = dict(n_kihon=int(k.sum()), n_near=int((~k).sum()), kihon=avg(v[o][k]), near=avg(v[o][~k]), diff=float(x[0]),
                         p=float((1 + np.sum(np.abs(x[1:]) >= abs(x[0]) - 1e-12)) / (1 + reps)) if np.isfinite(x[0]) else np.nan)
    return out


def timing_null(bars, key, sims, real, threads=THREADS):
    """The same differences in mirrored series, because the Chikou's 26-bar look-back can tie what happens after
    a breakout to its timing on pure noise, which the label shuffle doesn't see. Adds to each measure in `real`
    the average mirrored difference and gold's two-sided rank around it. Returns the mirrored attempts per
    series and the share confirmed."""
    F, G = factors(*bars)
    p0, n = [x[0] for x in bars], len(bars[3])
    got = [None] * sims

    def job(k):
        w = Work(n)
        for i in range(k, sims, threads):
            chain(p0, F, G, flips([SEED, *key, i], n), w.h, w.l, w.c)
            att, _ = events(w.h, w.l, w.c, w=w)
            f = timing(w.h, w.l, w.c, att, reps=0)
            got[i] = [f["confirm"]["diff"], f["move"]["diff"], np.sum(att[:, 3] >= 0), np.sum(att[:, 3] == 1)]
    with ThreadPoolExecutor(threads) as ex:
        list(ex.map(job, range(threads)))
    got = np.array(got, float)
    for q, x in zip(("confirm", "move"), got.T):
        x = x[np.isfinite(x)]
        m, r = x.mean() if len(x) else np.nan, real[q]
        r.update(null_diff=float(m), null_n=len(x),
                 null_p=float((1 + np.sum(np.abs(x - m) >= abs(r["diff"] - m))) / (1 + len(x))) if np.isfinite(r["diff"]) else np.nan)
    return dict(attempts_null=float(got[:, 2].mean()), confirmed_null=float(got[:, 3].sum() / got[:, 2].sum()))


# ------------------------------------------------------------------ the full run
def per_number(Hg, Hm):
    (wg, bg), (wm, bm) = counts(Hg, 1, KIHON), counts(Hm, 1, KIHON)
    rows = []
    for j, k in enumerate(KIHON):
        m = wm[:, j] / np.maximum(wm[:, j] + bm[:, j], 1)
        g = wg[j] / max(wg[j] + bg[j], 1)
        tested = (wm[:, j] + bm[:, j]).mean() >= 10 and wg[j] + bg[j] > 0
        rows.append(dict(number=k, within=int(wg[j]), near=int(bg[j]), exact=int(Hg[k]), exact_null=float(Hm[:, k].mean()),
                         lift=float(g / m.mean()) if tested else None, p=float(rank_p(g, m)) if tested else None))
    for r, q in zip(rows, bh([np.nan if r["p"] is None else r["p"] for r in rows])):
        r["q"] = None if np.isnan(q) else float(q)
    return rows


def describe(att, con, Hg, Hm):
    """Hg [phase, length] and Hm [sim, phase, length] of the base configuration."""
    done = con[con[:, 1] >= 0]
    L = done[:, 1] - done[:, 0]
    rev = L == 0
    out = dict(consolidations=int(len(done)), direct=int(rev.sum()), still_open=int(len(con) - len(done)),
               direct_null=float(Hm[:, 0, 0].sum() / Hm[:, 0].sum()),
               attempts=int(np.sum(att[:, 3] >= 0)), confirmed=int(np.sum(att[:, 3] == 1)))
    for j, ph in enumerate(PHASES):
        out[ph] = {f"q{q}": [quantile(Hg[j], q / 100), quantile(Hm[:, j].sum(0), q / 100)] for q in (50, 75, 90)}
    T = att[(att[:, 3] == 1) & (att[:, 4] >= 0)]
    T = T[:, 4] - T[:, 1]
    out["confirmed_trend"] = [int(len(T))] + [float(np.quantile(T, q, method="inverted_cdf")) if len(T) else np.nan for q in (0.5, 0.75, 0.9)]
    x = done[~rev]
    for name, k in (("inside", x[:, 5] == 0), ("past", x[:, 5] == 1), ("bull", x[:, 4] == 1), ("sell", x[:, 4] == -1),
                    ("cont", x[:, 4] == x[:, 3]), ("turn", x[:, 4] != x[:, 3])):
        out[name] = [int(k.sum()), float(np.median(L[~rev][k])) if k.any() else np.nan]
    return out


def study_phase(tf, j, G, M):
    """All length statistics of one phase. G [config, half, length], M [sim, config, half, length]."""
    g, m = G.sum(1), M.sum(2)
    N = lambda H: int(H[1:].sum())
    test = lambda Hg, Hm: dict(n=N(Hg), **lift_p(Hg, Hm))
    s, (w, b) = scan(g[0], m[:, 0]), counts(g[0])
    configs = {CFG[i]: test(g[i], m[:, i]) for i in range(1, len(CFG) - j)}         # no "from extreme" for trends
    if j == 0:                                  # breakout bar counted: one bar longer, direct reversals stay out
        plus = lambda H: np.concatenate([H[..., :1], np.zeros_like(H[..., :1]), H[..., 1:-2], H[..., -2:].sum(-1, keepdims=True)], -1)
        configs["breakout bar counted"] = test(plus(g[0]), plus(m[:, 0]))
    R = dict(main=dict(test(g[0], m[:, 0]), W=int(w.sum()), B=int(b.sum())),
             halves=[test(G[0, k], M[:, 0, k]) for k in (0, 1)],
             tol={str(k): lift_p(g[0], m[:, 0], tol=k) for k in (0, 2)},
             raw=dict(n=int(g[0][8:].sum()), **lift_p(g[0], m[:, 0], stat=raw_share)),
             configs=configs, numbers=per_number(g[0], m[:, 0]),
             numbers_alt={CFG[i]: per_number(g[i], m[:, i]) for i in (1, 2)},
             smallest=[smallest_lift(m[:, 0], a, (7, TFS.index(tf), j)) for a in (0.05, ALPHA_STRICT)],
             scan=dict(limit=s["limit"], gold=g[0][SCAN].tolist(), expected=[float(x) for x in m[:, 0, SCAN].mean(0)],
                       **{k: [None if np.isnan(x) else float(x) for x in s[k]] for k in ("z", "ratio", "p")}))
    pct = lambda H: 100 * H / np.maximum(H[..., 1:].sum(-1, keepdims=True), 1)
    mp = pct(m[:, 0])
    return R, np.vstack([pct(g[0]), mp.mean(0), np.quantile(mp, 0.025, axis=0), np.quantile(mp, 0.975, axis=0)])


def study_tf(tf, r, sims):
    """Everything for one timeframe; returns the results and the histograms for the chart."""
    t0 = time.time()
    o, h, l, c = ohlc(r)
    split, key = int(np.searchsorted(r.index.values, SPLIT)), (TFS.index(tf),)
    G = hists(h, l, c, split, Work(len(c)))
    M = mirrored((o, h, l, c), key, sims, split)
    att, con = (x.copy() for x in events(h, l, c))
    R = dict(bars=len(c), first=str(r.index[0]), last=str(r.index[-1]), sims=sims,
             desc=describe(att, con, G[0].sum(1), M[:, 0].sum(2)), timing=timing(h, l, c, att))
    R["desc"].update(timing_null((o, h, l, c), key, min(sims, 100 if tf == "M1" else 200), R["timing"]))
    bands = {}
    for j, ph in enumerate(PHASES):
        R[ph], bands[ph] = study_phase(tf, j, G[:, j], M[:, :, j])
    print(f"{tf}: {R['desc']['consolidations']:,} consolidations, {R['desc']['attempts']:,} attempts, "
          f"{sims:,} mirrored series, {time.time() - t0:.0f} s", flush=True)
    return R, bands


def verdicts(R):
    for ph in PHASES:
        for tf, p in zip(JUDGED, holm([R[tf][ph]["main"]["p"] for tf in JUDGED])):
            x = R[tf][ph]
            x["holm"], lift = float(p), x["main"]["lift"]
            if p < 0.05 and lift >= 1.10 and all(h["lift"] > 1 for h in x["halves"]):
                x["verdict"] = "Pattern"
            elif p < 0.05 and lift < 1.10:
                x["verdict"] = "No practical pattern"
            else:
                x["verdict"] = "No pattern" if x["smallest"][1] <= 1.25 else "Can't tell"


def plain(x):
    """NaN and infinity become null, so the JSON file is valid everywhere."""
    if isinstance(x, dict):
        return {k: plain(v) for k, v in x.items()}
    if isinstance(x, list):
        return [plain(v) for v in x]
    return None if isinstance(x, float) and not np.isfinite(x) else x


def run(a):
    t = time.time()
    bars = gold()
    if a.dry:                                   # a mirrored series poses as gold: exercises the code, shows no gold result
        for tf in TFS:
            b = ohlc(bars[tf])
            o, h, l, c = (x.copy() for x in b)
            F, G = factors(*b)
            f = flips([SEED, 9, TFS.index(tf)], len(c))
            op = np.r_[o[0], np.where(f, G[:, 3], F[:, 3])[1:]]
            chain([x[0] for x in b], F, G, f, h, l, c)
            op[1:] *= c[:-1]
            bars[tf] = pd.DataFrame(dict(o=op, h=h, l=l, c=c), index=bars[tf].index)
    R, bands = {}, {}
    for tf in TFS:
        R[tf], bands[tf] = study_tf(tf, bars[tf], a.sims_m1 if tf == "M1" else a.sims)
    verdicts(R)
    os.makedirs(a.out, exist_ok=True)
    rows = ten_recounts()
    with open(os.path.join(a.out, "results.json"), "w") as f:
        json.dump(plain(dict(timeframes=R, recount=rows)), f, indent=1)
    for tf in JUDGED:
        chart(tf, R[tf], bands[tf], os.path.join(a.out, f"lengths-{tf}.png"))
    with open(os.path.join(a.out, "README.md"), "w") as f:
        f.write(report(R, rows, os.path.basename(os.path.normpath(a.out))))
    print(f"wrote {a.out} in {time.time() - t:.0f} s")
    for ph in PHASES:
        for tf in JUDGED:
            x = R[tf][ph]
            print(f"{ph:<14}{tf:<4} n {x['main']['n']:>8,}  lift {x['main']['lift']:.3f}  p {x['main']['p']:.4f}  Holm {x['holm']:.3f}  {x['verdict']}")
    return 0 if all(r["match"] for r in rows) else 1


# ------------------------------------------------------------------ chart and report
def chart(tf, x, bands, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ink, soft, grid, blue = "#191919", "#666666", "#e7e7e7", "#257de0"
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": "#c4c4c4", "text.color": ink,
                         "axes.labelcolor": soft, "xtick.color": soft, "ytick.color": soft})
    fig, axes = plt.subplots(2, 2, figsize=(17, 7), sharex=True, height_ratios=[3, 2], facecolor="#ffffff")
    n = np.arange(1, 111)
    shown = [k for k in KIHON if k <= 110]
    for ax, ph in zip(axes.T, PHASES):
        m = x[ph]["main"]
        g, mean, lo, hi = bands[ph][:, 1:111]
        base = np.where(mean * m["n"] / 100 >= 2, mean, np.nan)         # no ratio where under 2 lengths are expected
        ratio = [v / base for v in (g, mean, lo, hi)]
        for a, y in zip(ax, ((g, mean, lo, hi), ratio)):
            for k in shown:
                a.axvspan(k - 1.5, k + 1.5, color="#eda100", alpha=0.18, lw=0, label="kihon number ±1" if k == 9 else None)
            a.fill_between(n, y[2], y[3], color="#8a8a8a", alpha=0.35, lw=0, label="mirrored gold, 95% band")
            a.plot(n, y[1], color=soft, lw=1.5, ls="--", label="mirrored gold, average")
            a.plot(n, y[0], color=blue, lw=2, label="gold")
            a.grid(axis="y", color=grid, lw=0.8)
            a.set_axisbelow(True)
            a.spines[["top", "right"]].set_visible(False)
        log = tf not in ("D1", "H4")            # too many empty lengths there for a log axis
        if log:
            ax[0].set_yscale("log")
            ax[0].set_ylim(np.r_[g[g > 0], mean[mean > 0]].min() * 0.7, max(g.max(), mean.max()) * 1.5)
        else:
            ax[0].set_ylim(0, None)
        ax[0].yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}%"))
        ax[0].yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
        ax[0].set_ylabel(f"share of {ph}s" + (" (log)" if log else ""))
        for k in shown:
            ax[0].annotate(str(k), (k, 1.0), xycoords=("data", "axes fraction"), ha="center", va="bottom", fontsize=8, color=soft)
        ax[0].set_title(f"{ph.capitalize()}s: {m['n']:,} lengths, kihon lift {m['lift']:.3f}, corrected p {x[ph]['holm']:.3f}: "
                        f"{x[ph]['verdict'].lower()}", loc="left", fontsize=11, pad=18)
        ax[1].set_ylabel("gold / mirrored average")
        if np.isnan(base).all():
            ax[1].text(0.5, 0.5, "no single length is expected twice: too few for a ratio", transform=ax[1].transAxes, ha="center", color=soft)
            ax[1].set_yticks([])
        else:
            r = 1.1 * np.nanmax(np.abs(np.array(ratio) - 1))
            ax[1].set_ylim(max(0, 1 - r), 1 + r)
        ax[1].set_xticks(range(0, 111, 10))
        ax[1].set_xlim(0, 111)
    axes[0, 1].legend(loc="upper right", frameon=False)
    axes[1, 0].set_xlabel("bars from the start bar up to, not including, candle 1 of the confirmed breakout")
    axes[1, 1].set_xlabel("bars from candle 1 up to, not including, the bar where the Chikou is back in price (every attempt)")
    fig.suptitle(f"{tf} gold", x=0.045, ha="left", fontsize=13)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def table(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]) + "\n"


def report(R, rows, name):
    f3, f4, pc = (lambda v: f"{v:.3f}"), (lambda v: f"{v:.4f}"), (lambda v: f"{100 * v:.1f}%")
    lp = lambda x: f"{x['lift']:.3f} (p {x['p']:.3f}, n {x['n']:,})"
    tag = lambda tf: tf if tf in JUDGED else f"{tf} (interest only)"
    order = JUDGED + ["W1", "MN"]
    d1 = R["M1"]
    both = lambda head, row: [y for ph in PHASES for y in (f"**{ph.capitalize()} length**\n", table(["TF"] + head(ph), [[tag(tf)] + row(ph, R[tf][ph]) for tf in order]))]
    out = [f"# Gold consolidation and trend length and kihon suchi: results {name}\n",
           "Written by `utilities/kihon-consolidation/study.py run`. Definitions, method and verdict rules: "
           "`investigations/consolidation-kihon/SPECS.md`. Discussion: `experiments/EXPERIMENTAL-NOTES.md` §97. "
           "`results/2026-12-22/` is the earlier version with another breakout rule (§96).\n",
           f"HistData XAUUSD spot bid (not the XM feed), {d1['first'][:10]} to {d1['last'][:10]} server time. "
           f"{R['D1']['sims']:,} mirrored series per timeframe, {d1['sims']:,} on M1. Seed {SEED}.\n",
           "**Lift** is gold's kihon contrast divided by the mirrored average: 1.00 means no more kihon lengths than chance. "
           "n counts lengths of 1 bar or more; direct reversals (length 0) are listed in table 7. Trend lengths cover every breakout attempt, failed ones included.\n",
           "\n## 1. Verdict\n"]
    out += both(lambda ph: ["n", "Within ±1 / 2-5 away", "Gold contrast", "Mirrored", "Lift", "p", "Holm p", "Lift before 2018", "Lift from 2018",
                            "Smallest detectable lift (p < 0.05 / hardest Holm step)", "Verdict"],
                lambda ph, x: [f"{x['main']['n']:,}", f"{x['main']['W']:,} / {x['main']['B']:,}", pc(x["main"]["gold"]), pc(x["main"]["null"]),
                               f3(x["main"]["lift"]), f4(x["main"]["p"]), f3(x["holm"]) if "holm" in x else "-", f3(x["halves"][0]["lift"]),
                               f3(x["halves"][1]["lift"]), f"{x['smallest'][0]:.2f} / {x['smallest'][1]:.2f}", f"**{x['verdict']}**" if "verdict" in x else "not judged"])
    out += ["Timeframes share one price history, so agreement between them is not independent proof.\n", "\n## 2. Halves and other settings\n"]
    out += both(lambda ph: ["Before 2018-01-01", "From 2018-01-01", "Settings 10/30/60", "Settings 7/22/44"],
                lambda ph, x: [lp(x["halves"][0]), lp(x["halves"][1]), lp(x["configs"]["10/30/60"]), lp(x["configs"]["7/22/44"])])
    out.append("\n## 3. Sensitivity\n")
    sens = ["confirmed at 17", "confirmed at 26", "no confirmation", "outside the range"]
    keys = dict(consolidation=sens + ["breakout bar counted", "from extreme"], trend=sens)
    out += both(lambda ph: [k.capitalize().replace("From extreme", "Counted from the previous trend's extreme") for k in keys[ph]],
                lambda ph, x: [lp(x["configs"][k]) for k in keys[ph]])
    out.append("\n## 4. Tolerance and raw share\n")
    out += both(lambda ph: ["Lift, exact number (±0)", "Lift, ±2", "Lengths of 8+", "Raw share within ±1, gold", "Mirrored", "p"],
                lambda ph, x: [f"{x['tol']['0']['lift']:.3f} (p {x['tol']['0']['p']:.3f})", f"{x['tol']['2']['lift']:.3f} (p {x['tol']['2']['p']:.3f})",
                               f"{x['raw']['n']:,}", pc(x["raw"]["gold"]), pc(x["raw"]["null"]), f3(x["raw"]["p"])])
    out += ["The raw share moves whenever gold's phases are simply longer or shorter than the mirrored ones, so it is not used for the verdict.\n",
            "\n## 5. Each number on its own\n",
            "Count within ±1 / count 2-5 bars away, lift, p, and q (Benjamini-Hochberg within the timeframe and phase; **bold** = q under 0.10). "
            "\"Few\" = fewer than 10 lengths expected, not tested.\n"]
    cell = lambda r: f"{r['within']:,} / {r['near']:,}: " + ("few" if r["p"] is None else ("**" if r["q"] < 0.1 else "") +
                                                            f"{r['lift']:.2f}, p {r['p']:.3f}, q {r['q']:.2f}" + ("**" if r["q"] < 0.1 else ""))
    for ph in PHASES:
        out += [f"**{ph.capitalize()} length**\n", table(["Number"] + [tag(tf) for tf in order], [[k] + [cell(R[tf][ph]["numbers"][j]) for tf in order] for j, k in enumerate(KIHON)])]
    out += ["\n## 6. Scan of every length from 2 to 110\n",
            "Each length against the lengths up to 5 bars away, compared with the mirrored series. The limit is the size of z that 95% of mirrored series "
            "never pass anywhere in the scan (lengths expected fewer than twice are left out), so about 1 row in 20 shows something by chance. Kihon = within ±1 of a kihon number. "
            "x = gold's local share divided by the mirrored one, n = gold's count at that length.\n"]

    def scan_row(ph, x):
        s = x["scan"]
        z = np.array(s["z"], float)             # None (not scanned) becomes NaN
        near = lambda L: min(abs(L - k) for k in KIHON) <= 1
        say = lambda i: f"{SCAN[i]} ({'kihon' if near(SCAN[i]) else 'not kihon'}, n {s['gold'][i]:,}, x{s['ratio'][i]:.2f}, z {z[i]:+.1f}, p {s['p'][i]:.3f})"
        top = [i for i in np.argsort(-np.nan_to_num(z, nan=-99)) if not np.isnan(z[i])][:3]
        return [f"{s['limit']:.2f}", ", ".join(say(i) for i in np.flatnonzero(np.abs(z) > s["limit"])) or "none", int(np.sum(~np.isnan(z))), ", ".join(say(i) for i in top)]
    out += both(lambda ph: ["Limit on z", "Lengths past the limit", "Lengths scanned", "Three largest excesses"], scan_row)
    q = lambda v: "-" if v[0] is None else f"{v[0]} ({v[1]})"
    out += ["\n## 7. What the phases look like\n", "Lengths in bars. Brackets: the mirrored series.\n",
            table(["TF", "Bars", "Consolidations", "Direct reversals", "Median", "75th", "90th", "Started inside: n, median",
                   "Started past: n, median", "Bull run: n, median", "Selloff: n, median", "Continuation: n, median", "Reversal: n, median"],
                  [[tag(tf), f"{R[tf]['bars']:,}", f"{x['consolidations']:,}", f"{x['direct']:,}, {pc(x['direct'] / x['consolidations'])} ({pc(x['direct_null'])})"] +
                   [q(x["consolidation"][k]) for k in ("q50", "q75", "q90")] +
                   [f"{x[k][0]:,} ({pc(x[k][0] / (x['consolidations'] - x['direct']))}), {x[k][1]:g}" for k in ("inside", "past", "bull", "sell", "cont", "turn")]
                   for tf in order for x in [R[tf]["desc"]]]),
            "Percentiles and medians are taken without the direct reversals. The first trend in the data has no consolidation before it.\n",
            table(["TF", "Attempts", "Mirrored attempts, average", "Confirmed", "Mirrored", "Trend, every attempt: median", "75th", "90th", "Confirmed trends: n", "median / 75th / 90th"],
                  [[tag(tf), f"{x['attempts']:,}", f"{x['attempts_null']:,.0f}", f"{x['confirmed']:,}, {pc(x['confirmed'] / x['attempts'])}", pc(x["confirmed_null"])] +
                   [q(x["trend"][k]) for k in ("q50", "q75", "q90")] + [f"{x['confirmed_trend'][0]:,}", " / ".join(f"{v:g}" for v in x["confirmed_trend"][1:])]
                   for tf in order for x in [R[tf]["desc"]]]),
            "\n## 8. Do breakouts at kihon times work better?\n",
            "Attempts (or confirmed breakouts) that come a kihon number of bars (±1) after the consolidation started, against those 2-5 bars away. The difference is averaged inside each "
            "number's neighbourhood; p (two-sided) comes from 5,000 shuffles of the kihon label there. \"Mirrored difference\" is the same number averaged over 200 mirrored series (100 on M1), "
            "with gold's rank around it as p: it shows what the Chikou's look-back does on its own. No spread, no trading rules.\n"]
    for k, title, unit, f in (("confirm", "Confirmation rate", 100, 1), ("move", "Follow-through: move from candle 9 over the next 26 bars, in ATR(14)", 1, 3)):
        ho = dict(zip(JUDGED, holm([R[tf]["timing"][k]["p"] for tf in JUDGED])))
        u = "%" if k == "confirm" else ""
        pts = " pts" if k == "confirm" else ""
        sign = "" if k == "confirm" else "+"
        out += [f"**{title}**\n",
                table(["TF", "n: kihon / near", "Kihon", "Near", "Difference", "p", "Holm p", "Mirrored difference", "p around it"],
                      [[tag(tf), f"{x['n_kihon']:,} / {x['n_near']:,}", f"{unit * x['kihon']:{sign}.{f}f}{u}", f"{unit * x['near']:{sign}.{f}f}{u}", f"{unit * x['diff']:+.{f}f}{pts}", f3(x["p"]),
                        f3(ho[tf]) if tf in ho else "-", f"{unit * x['null_diff']:+.{f}f}{pts}", f3(x["null_p"])] for tf in order for x in [R[tf]["timing"][k]]])]
    out += ["\n## 9. Ten consolidations and trends counted twice\n",
            "Picked at random and counted again from the M1 file by separate plain-Python code. Recount: consolidation / trend bars.\n",
            table(["TF", "Start", "Candle 1", "Bars", "Direction", "Trend ends", "Trend bars", "Failed attempts", "Recount", "Same"],
                  [[r["tf"], r["start"], r["breakout"], r["bars"], r["direction"], r["trend_end"], r["trend_bars"], r["failed_attempts"], r["recount"],
                    "yes" if r["match"] else "NO"] for r in rows]),
            "\n## Charts\n"] + [f"![{tf}](lengths-{tf}.png)\n" for tf in JUDGED]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("selftest").set_defaults(f=selftest)
    sub.add_parser("recount").set_defaults(f=show_recount)
    r = sub.add_parser("run")
    r.add_argument("--sims", type=int, default=1000, help="mirrored series per timeframe")
    r.add_argument("--sims-m1", type=int, default=500)
    r.add_argument("--out", default=os.path.join(HERE, "results", dt.date.today().isoformat() + "-confirmed"))
    r.add_argument("--dry", action="store_true", help="a mirrored series poses as gold, to try the code without seeing a gold result")
    r.set_defaults(f=run)
    a = ap.parse_args()
    sys.exit(a.f(a))


if __name__ == "__main__":
    main()
