#!/usr/bin/env python3
"""Do Gold consolidations last a kihon suchi number of bars? (notes §96)

Counts the bars from the Chikou losing its clearance of the candle 26 bars back to the next
proper breakout (EA alignment plus a close outside the range), D1 down to M1, and compares
the lengths with mirrored gold series put through the same pipeline. Definitions, test method
and verdict rules: investigations/consolidation-kihon/SPECS.md, fixed before any gold result.

Usage (from the repo root):
    pip install -r utilities/vps-sim/requirements.txt matplotlib
    python3 utilities/vps-sim/download.py --from-year 2009 --out XAUUSD-long
    python3 utilities/kihon-consolidation/study.py selftest     # checks on the counter and on the test itself
    python3 utilities/kihon-consolidation/study.py recount      # 10 gold consolidations, counted twice
    python3 utilities/kihon-consolidation/study.py run          # everything, into results/<date>/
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
# histograms kept per series (each split in two halves by the start bar)
CFG = ["base", "10/30/60", "7/22/44", "align alone", "from extreme"]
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
def walk(h, l, c, al, s, need_range, ev):
    """Consolidations, one row each in ev: start bar, breakout bar (-1 = still open at the end),
    extreme bar of the trend before, trend direction before, breakout direction, 1 = closed past
    the candle (0 = inside). A direct reversal has start == breakout. Returns the row count."""
    n, m, d, t = len(c), 0, 0, 0
    while t < n and al[t] == 0:
        t += 1
    if t == n:
        return 0
    d, x = al[t], t                             # x: extreme bar of the running trend (its first occurrence)
    in_range, hi, lo = False, 0.0, 0.0
    for t in range(t + 1, n):
        if not in_range:
            if (d == 1 and h[t] > h[x]) or (d == -1 and l[t] < l[x]):
                x = t
            if (d == 1 and c[t] <= h[t - s]) or (d == -1 and c[t] >= l[t - s]):
                past = c[t] < l[t - s] if d == 1 else c[t] > h[t - s]
                ev[m, 0], ev[m, 1], ev[m, 2], ev[m, 3], ev[m, 4], ev[m, 5] = t, -1, x, d, 0, past
                m += 1
                if al[t] == -d:                 # direct reversal, length 0
                    d = -d
                    ev[m - 1, 1], ev[m - 1, 4] = t, d
                    x = t
                else:
                    in_range, hi, lo = True, h[t], l[t]
        else:
            if (al[t] == 1 and (not need_range or c[t] > hi)) or (al[t] == -1 and (not need_range or c[t] < lo)):
                d = al[t]
                ev[m - 1, 1], ev[m - 1, 4] = t, d
                in_range, x = False, t
            else:
                hi, lo = max(hi, h[t]), min(lo, l[t])
    return m


@njit(nogil=True, cache=True)
def tally(ev, m, col, split, out):
    """Length histogram by half. col 0 counts from the start bar, 2 from the trend's extreme.
    Direct reversals go to bin 0 in both; the open one at the end is dropped."""
    for i in range(m):
        if ev[i, 1] < 0:
            continue
        L = 0 if ev[i, 0] == ev[i, 1] else ev[i, 1] - ev[i, col]
        out[0 if ev[i, 0] < split else 1, min(L, out.shape[1] - 1)] += 1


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
        self.al = np.empty(n, np.int8)
        self.ev = np.empty((n, 6), np.int64)


def events(h, l, c, p=SETTINGS[0], need_range=True, w=None):
    w = w or Work(len(c))
    align(h, l, c, p, w.a, w.b, w.d, w.al)
    return w.ev[:walk(h, l, c, w.al, p[1], need_range, w.ev)]


def hists(h, l, c, split, w, full=True):
    """One series -> histograms [config, half, length]. full=False: the base configuration only."""
    out = np.zeros((len(CFG) if full else 1, 2, LMAX + 1), np.int32)
    for i, p in enumerate(SETTINGS if full else SETTINGS[:1]):
        align(h, l, c, p, w.a, w.b, w.d, w.al)
        m = walk(h, l, c, w.al, p[1], True, w.ev)
        tally(w.ev, m, 0, split, out[i])
        if i == 0 and full:
            tally(w.ev, m, 2, split, out[4])
            tally(w.ev, walk(h, l, c, w.al, p[1], False, w.ev), 0, split, out[3])
    return out


def mirrored(bars, key, sims, split=0, full=True, threads=THREADS):
    """Histograms [sim, config, half, length] of `sims` mirrored series. Series i depends only on (key, i)."""
    o, h, l, c = bars
    F, G = factors(o, h, l, c)
    p0 = (o[0], h[0], l[0], c[0])
    out = np.zeros((sims, len(CFG) if full else 1, 2, LMAX + 1), np.int32)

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
    return int(np.searchsorted(x, q * x[-1]) + 1)


# ------------------------------------------------------------------ separate recount, plain Python
def recount(o, h, l, c, b0, d, p=SETTINGS[0]):
    """From breakout bar b0 (trend direction d), find the next consolidation straight from the definitions,
    slicing the raw bars each time. Shares no code with align()/walk(). Returns (start, end, direction)."""
    tk, kj, sb = p

    def mid(t, n):
        return (max(h[t - n + 1:t + 1]) + min(l[t - n + 1:t + 1])) / 2

    def aligned(t):
        old = t - kj
        levels = [mid(t, tk), mid(t, kj), mid(old, tk), mid(old, kj)]
        for q in (old, old - kj):
            levels += [(mid(q, tk) + mid(q, kj)) / 2, mid(q, sb)]
        if all(c[t] > v for v in levels + [h[old]]):
            return 1
        return -1 if all(c[t] < v for v in levels + [l[old]]) else 0

    n, s = len(c), b0 + 1
    while s < n and (c[s] > h[s - kj] if d == 1 else c[s] < l[s - kj]):
        s += 1
    if s == n:
        return None
    if aligned(s) == -d:
        return s, s, -d
    for t in range(s + 1, n):
        side = aligned(t)
        if (side == 1 and c[t] > max(h[s:t])) or (side == -1 and c[t] < min(l[s:t])):
            return s, t, side
    return s, -1, 0


def ten_recounts():
    """2 consolidations each on D1, H4 and H1, 1 each on M30 to M1, picked at random and counted again from
    bars built here from the M1 file by floor division (not by resample())."""
    df = vpssim.load("XAUUSD-long")
    rng, rows = np.random.default_rng(SEED), []
    for tf in JUDGED:
        r = resample(df, tf)
        ev = events(*ohlc(r)[1:])
        ok = np.flatnonzero((ev[1:, 1] >= 0) & (ev[:-1, 1] > 200)) + 1
        for i in sorted(rng.choice(ok, 2 if tf in ("D1", "H4", "H1") else 1, replace=False)):
            b0, s, e, d = ev[i - 1, 1], ev[i, 0], ev[i, 1], ev[i, 4]
            t0, t1 = r.index[b0 - 150], r.index[e] + pd.Timedelta(minutes=RULE[tf])
            raw = df[(df.index >= t0) & (df.index < t1)]
            bars = {}
            for t, o, h, l, c in zip(raw.index, *(raw[k].tolist() for k in "ohlc")):
                m = t.hour * 60 + t.minute
                key = t.normalize() + pd.Timedelta(minutes=m - m % RULE[tf])
                q = bars.setdefault(key, [o, h, l, c])
                q[1], q[2], q[3] = max(q[1], h), min(q[2], l), c
            T = list(bars)
            got = recount(*map(list, zip(*bars.values())), T.index(r.index[b0]), ev[i - 1, 4])
            again = (T[got[0]], T[got[1]], got[1] - got[0], got[2]) if got and got[1] >= 0 else None
            first = (r.index[s], r.index[e], int(e - s), int(d))
            rows.append(dict(tf=tf, start=str(first[0]), end=str(first[1]), bars=first[2],
                             direction="bull run" if d == 1 else "selloff",
                             recount=again[2] if again else None, match=again == first))
    return rows


# ------------------------------------------------------------------ selftest
def check(ok, text):
    print(("PASS  " if ok else "FAIL  ") + text, flush=True)
    if not ok:
        check.failed += 1


check.failed = 0


def hand_made(length, tail="up", poke=None, spike=0.0):
    """120 bars rising 1 a bar, a 30-point drop on bar 120 (the start: the Chikou falls into the candle 26
    bars back), `length` bars in all at that level, then a jump out. `spike` is the start bar's upper wick;
    `poke` = a bar in the range whose close clears the Chikou and the lines but not that wick."""
    c = [1000.0 + i for i in range(120)]
    lvl = c[-1] - 25.2 if tail != "reversal" else c[-1] - 500
    c += [lvl] * max(length, 1)
    if tail == "up":
        c += [lvl + 100]
    elif tail == "down":
        c += [lvl - 300]
    c = np.array(c)
    h, l = c + 0.5, c - 0.5
    h[120] += spike
    if poke:
        c[120 + poke] = lvl + 3
        h[120 + poke] = lvl + 3.5
    return h, l, c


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
    print("\nCounter on hand-made series (the start is always bar 120)")
    flip = lambda x: (3000 - x[1], 3000 - x[0], 3000 - x[2])
    cases = [("short, 3 bars", dict(length=3), (120, 123, 1, 0)), ("long, 40 bars", dict(length=40), (120, 160, 1, 0)),
             ("long, breaks down after 60", dict(length=60, tail="down"), (120, 180, -1, 0)),
             ("direct reversal, length 0", dict(length=1, tail="reversal"), (120, 120, -1, 1)),
             ("false Chikou clearance on bar 110 of 150", dict(length=150, poke=110, spike=20), (120, 270, 1, 0)),
             ("still open at the end", dict(length=50, tail="none"), (120, -1, 0, 0))]
    for name, kw, (s, e, d, past) in cases:
        for side, x in ((1, hand_made(**kw)), (-1, flip(hand_made(**kw)))):
            ev = events(*x)
            check(ev.shape[0] == 1 and tuple(ev[0, [0, 1, 3, 4, 5]]) == (s, e, side, d * side, past),
                  f"{name}, {'up' if side == 1 else 'down'}trend before: {ev[:, [0, 1, 4]].tolist()}")
    x = hand_made(150, poke=110, spike=20)
    ev = events(*x, need_range=False)
    check(ev[0, 1] == 230, "the same false clearance does end it under 'align alone'")
    H = hists(*hand_made(50, tail="none"), 0, Work(170))
    check(H.sum() == 0, "a consolidation open at the end is dropped from the counts")
    H = hists(*hand_made(40), 0, Work(161))
    check(H[0].sum() == H[0, 1, 40] == 1 and H[4, 1, 41] == 1, "length 40 from the start bar, 41 from the trend's high")

    rng = np.random.default_rng([SEED, 1])
    o, h, l, c = random_bars(60_000, rng, cluster=0.15)
    df = pd.DataFrame(dict(o=o, h=h, l=l, c=c))
    w = Work(len(c))
    ev = events(h, l, c, w=w).copy()
    check(np.array_equal(w.al, vpssim.ichi(df)["align"]), "align equals vpssim.ichi() on 60,000 random bars")
    same = True
    for cut in rng.integers(500, 59_000, 40):
        part = events(h[:cut], l[:cut], c[:cut])
        full = ev[ev[:, 0] < cut].copy()
        full[full[:, 1] >= cut, 1] = -1
        full[full[:, 1] < 0, 4] = 0
        same &= np.array_equal(part, full)
    check(same, "no look-ahead: cutting the series at 40 places leaves every earlier event unchanged")
    L = [x.tolist() for x in (o, h, l, c)]
    k = np.flatnonzero(ev[:, 1] > 200)[:600]
    ok = [recount(*L, ev[i, 1], ev[i, 4]) == tuple(ev[i + 1, [0, 1, 4]]) for i in k]
    check(all(ok), f"plain-Python recount agrees on {sum(ok)} of {len(ok)} random-walk consolidations "
                   f"({np.sum(ev[k + 1, 0] == ev[k + 1, 1])} direct reversals)")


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
        w, out = Work(len(c)), []
        for p in SETTINGS[:2]:
            H = np.zeros((2, LMAX + 1), np.int64)
            ev = events(h, l, c, p, True, w)
            tally(ev, len(ev), 0, 0, H)
            out.append(H.sum(0))
        return np.array(out)
    with ThreadPoolExecutor(THREADS) as ex:
        H, H30 = sum(ex.map(job, range(parts)))
    haz = lambda x, n: 100 * x[n] / x[n:].sum()
    med, q90 = quantile(H, 0.5), quantile(H, 0.9)
    check(abs(med - 9) <= 1 and abs(q90 - 33) <= 2, f"median / 90th percentile {med} / {q90} (table 9 / 33), {H[1:].sum():,} consolidations")
    for x, n, want, s in ((H, 17, 5.4, "9/26/52"), (H, 26, 7.4, "9/26/52"), (H30, 26, 5.3, "10/30/60"), (H30, 30, 6.5, "10/30/60")):
        check(abs(haz(x, n) - want) < 0.5, f"settings {s}: chance of a breakout on bar {n} is {haz(x, n):.1f}% (table {want}%)")
    rng, N = np.random.default_rng([SEED, 5]), np.array(KIHON)
    tot = H[8:].sum()
    share = lambda ks: H[sorted({k + j for k in ks for j in (-1, 0, 1) if 8 <= k + j < LMAX})].sum() / tot
    kihon = share(N)
    sets = np.array([share(N + rng.integers(3, 6, len(N)) * rng.choice([-1, 1], len(N))) for _ in range(1000)])
    check(abs(kihon - 0.40) < 0.03 and abs(sets.mean() - 0.26) < 0.03 and np.mean(kihon > sets) > 0.99,
          f"within ±1 of a kihon number {kihon:.1%} (table 40%), shifted sets {sets.mean():.1%} (26%); "
          f"kihon beats {np.sum(kihon > sets)} of 1,000 sets on pure noise")


def test_false_alarms(series=400, mirrors=99, n=27_000):
    print(f"\nFalse alarms: {series} random series the size of H4, each tested against {mirrors} mirrored copies of itself")

    def job(i):
        b = random_bars(n, np.random.default_rng([SEED, 6, i]), cluster=0.15, drift=2e-5)
        w = Work(n)
        g = hists(*b[1:], 0, w, full=False)[0].sum(0)
        return lift_p(g, mirrored(b, (6, i), mirrors, full=False, threads=1)[:, 0].sum(1))
    with ThreadPoolExecutor(THREADS) as ex:
        r = list(ex.map(job, range(series)))
    p, lift = np.array([x["p"] for x in r]), np.array([x["lift"] for x in r])
    a = np.mean(p <= 0.05)
    check(0.02 <= a <= 0.085, f"{a:.1%} come out at p <= 0.05 (want about 5%); at p <= 0.5: {np.mean(p <= 0.5):.1%}; "
                              f"average lift {lift.mean():.3f}")


def test_planted(sims=200):
    print(f"\nPlanted pattern in {sims} mirrored gold series: smallest lift found 80% of the time")
    print("      TF    lengths per series   at p < 0.05   at p < 0.05/7 (hardest Holm step)")
    small = {}
    for tf, r in gold(JUDGED).items():
        H = mirrored(ohlc(r), (TFS.index(tf),), sims, full=False)[:, 0].sum(1)
        small[tf] = [smallest_lift(H, a, (7, TFS.index(tf))) for a in (0.05, ALPHA_STRICT)]
        print(f"      {tf:<4}{H[:, 1:].sum(1).mean():>15,.0f}{small[tf][0]:>18.3f}{small[tf][1]:>14.3f}", flush=True)
    a = [x[0] for x in small.values()]
    check(1.2 < a[0] < 1.8, "D1 needs a large lift (the trial said about 1.5)")
    check(1.1 < a[1] < 1.35, "H4 needs a moderate lift (trial 1.2 to 1.25)")
    check(max(a[2:]) < 1.15, "H1 and below find small lifts (trial under 1.12)")


def selftest(a):
    t = time.time()
    for f in (test_counter, test_mirror, test_random_walk, test_false_alarms, test_planted):
        f()
    print(f"\n{'ALL CHECKS PASSED' if not check.failed else f'{check.failed} CHECKS FAILED'} in {time.time() - t:.0f} s")
    return 1 if check.failed else 0


def show_recount(a):
    rows = ten_recounts()
    print(pd.DataFrame(rows).to_string(index=False))
    return 0 if all(r["match"] for r in rows) else 1


# ------------------------------------------------------------------ breakout follow-through (gold only)
@njit(nogil=True, cache=True)
def race(h, l, c, atr, b, d):
    """1 = price gains 1 ATR from the breakout close before losing 1 ATR, 0 = the reverse,
    -1 = one bar touched both, -2 = neither by the end of the data."""
    up, dn = c[b] + atr[b], c[b] - atr[b]
    for t in range(b + 1, len(c)):
        u, v = h[t] >= up, l[t] <= dn
        if u and v:
            return -1
        if u or v:
            return int(u == (d == 1))
    return -2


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


def follow_through(h, l, c, ev, reps=5000):
    """Breakouts after kihon lengths against those after lengths 2-5 bars from the same number."""
    atr = pd.Series(np.maximum(h, np.r_[np.nan, c[:-1]]) - np.minimum(l, np.r_[np.nan, c[:-1]])).rolling(14).mean().values
    nxt = np.r_[ev[1:, 0], -1]                  # the next loss of clearance ends the trend
    done = (ev[:, 1] >= 0) & (ev[:, 0] != ev[:, 1])
    L, b, d, nxt = (ev[:, 1] - ev[:, 0])[done], ev[done, 1], ev[done, 4], nxt[done]
    K = np.array(MAIN)
    near = np.argmin(np.abs(L[:, None] - K), axis=1)
    dist = np.abs(L - K[near])
    use = (dist <= 5) & (atr[b] > 0)
    L, b, d, nxt, near, lab = L[use], b[use], d[use], nxt[use], near[use], (dist <= 1)[use]
    if not lab.any() or lab.all():
        return None
    b26 = np.minimum(b + 26, len(c) - 1)
    won = np.array([race(h, l, c, atr, i, j) for i, j in zip(b, d)])
    avg = lambda x: float(x.mean()) if len(x) else np.nan
    mid = lambda x: float(np.median(x)) if len(x) else np.nan
    out = dict(both_in_one_bar=int(np.sum(won == -1)))
    for name, v, ok in (("move", d * (c[b26] - c[b]) / atr[b], b + 26 < len(c)), ("race", won.astype(float), won >= 0),
                        ("trend", (nxt - b).astype(float), nxt >= 0)):
        o = np.flatnonzero(ok)
        o = o[np.argsort(near[o], kind="stable")]
        x = shuffled(v[o], lab[o].astype(np.int64), np.searchsorted(near[o], np.arange(len(MAIN) + 1)), SEED, reps)
        k = lab[o]
        out[name] = dict(n_kihon=int(k.sum()), n_near=int((~k).sum()), kihon=avg(v[o][k]), near=avg(v[o][~k]),
                         diff=float(x[0]), p=float((1 + np.sum(np.abs(x[1:]) >= abs(x[0]) - 1e-12)) / (1 + reps)) if np.isfinite(x[0]) else np.nan)
        if name == "trend":
            out[name].update(med_kihon=mid(v[o][k]), med_near=mid(v[o][~k]))
    return out


def follow_null(bars, key, sims, real, threads=THREADS):
    """The same differences in mirrored series. The Chikou's 26-bar look-back can tie what happens after a
    breakout to the range's length on pure noise, which the label shuffle doesn't see. Adds to each measure in
    `real` the average mirrored difference and gold's two-sided rank around it."""
    F, G = factors(*bars)
    p0, n = [x[0] for x in bars], len(bars[3])
    got = [None] * sims

    def job(k):
        w = Work(n)
        for i in range(k, sims, threads):
            chain(p0, F, G, flips([SEED, *key, i], n), w.h, w.l, w.c)
            f = follow_through(w.h, w.l, w.c, events(w.h, w.l, w.c, w=w), reps=0)
            got[i] = [f[q]["diff"] if f else np.nan for q in ("move", "race", "trend")]
    with ThreadPoolExecutor(threads) as ex:
        list(ex.map(job, range(threads)))
    for q, x in zip(("move", "race", "trend"), np.array(got, float).T):
        x = x[np.isfinite(x)]
        m = x.mean() if len(x) else np.nan
        real[q].update(null_diff=float(m), null_n=len(x),
                       null_p=float((1 + np.sum(np.abs(x - m) >= abs(real[q]["diff"] - m))) / (1 + len(x))) if np.isfinite(real[q]["diff"]) else np.nan)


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


def describe(ev, Hg, Hm):
    done = ev[ev[:, 1] >= 0]
    rev = done[:, 0] == done[:, 1]
    L = done[:, 1] - done[:, 0]
    out = dict(events=int(len(done)), direct=int(rev.sum()), still_open=int(len(ev) - len(done)))
    out["direct_null"] = float(Hm[:, 0].sum() / Hm.sum())
    for q in (50, 75, 90):
        out[f"q{q}"], out[f"q{q}_null"] = quantile(Hg, q / 100), quantile(Hm.sum(0), q / 100)
    x = done[~rev]
    for name, k in (("inside", x[:, 5] == 0), ("past", x[:, 5] == 1), ("bull", x[:, 4] == 1), ("sell", x[:, 4] == -1),
                    ("cont", x[:, 4] == x[:, 3]), ("turn", x[:, 4] != x[:, 3])):
        out[name] = [int(k.sum()), float(np.median(L[~rev][k])) if k.any() else np.nan]
    return out


def study_tf(tf, r, sims):
    """Everything for one timeframe; returns the results and the histograms for the chart."""
    t0 = time.time()
    o, h, l, c = ohlc(r)
    split = int(np.searchsorted(r.index.values, SPLIT))
    G = hists(h, l, c, split, Work(len(c)))
    M = mirrored((o, h, l, c), (TFS.index(tf),), sims, split)
    ev = events(h, l, c).copy()
    g, m = G.sum(1), M.sum(2)                   # both halves together: [config, length], [sim, config, length]
    s = scan(g[0], m[:, 0])
    N = lambda H: int(H[1:].sum())
    test = lambda Hg, Hm: dict(n=N(Hg), **lift_p(Hg, Hm))
    w, b = counts(g[0])
    R = dict(bars=len(c), first=str(r.index[0]), last=str(r.index[-1]), sims=sims, desc=describe(ev, g[0], m[:, 0]),
             main=dict(test(g[0], m[:, 0]), W=int(w.sum()), B=int(b.sum())),
             halves=[test(G[0, k], M[:, 0, k]) for k in (0, 1)],
             tol={str(k): lift_p(g[0], m[:, 0], tol=k) for k in (0, 2)},
             raw=dict(n=int(g[0][8:].sum()), **lift_p(g[0], m[:, 0], stat=raw_share)),
             configs={CFG[i]: test(g[i], m[:, i]) for i in range(1, len(CFG))},
             numbers=per_number(g[0], m[:, 0]),
             numbers_alt={CFG[i]: per_number(g[i], m[:, i]) for i in (1, 2)},
             smallest=[smallest_lift(m[:, 0], a, (7, TFS.index(tf))) for a in (0.05, ALPHA_STRICT)],
             scan=dict(limit=s["limit"], expected=[float(x) for x in m[:, 0, SCAN].mean(0)],
                       **{k: [None if np.isnan(x) else float(x) for x in s[k]] for k in ("z", "ratio", "p")}),
             follow=follow_through(h, l, c, ev))
    follow_null((o, h, l, c), (TFS.index(tf),), min(sims, 100 if tf == "M1" else 200), R["follow"])
    # breakout bar included: every length is one bar longer, direct reversals stay out
    plus = lambda H: np.concatenate([H[..., :1], np.zeros_like(H[..., :1]), H[..., 1:-2], H[..., -2:].sum(-1, keepdims=True)], -1)
    R["configs"]["breakout bar counted"] = test(plus(g[0]), plus(m[:, 0]))
    pct = lambda H: 100 * H / np.maximum(H[..., 1:].sum(-1, keepdims=True), 1)
    mp = pct(m[:, 0])
    band = np.vstack([pct(g[0]), mp.mean(0), np.quantile(mp, 0.025, axis=0), np.quantile(mp, 0.975, axis=0)])
    print(f"{tf}: {R['main']['n']:,} consolidations, {sims:,} mirrored series, {time.time() - t0:.0f} s", flush=True)
    return R, band


def verdicts(R):
    adj = holm([R[tf]["main"]["p"] for tf in JUDGED])
    for tf, p in zip(JUDGED, adj):
        x = R[tf]
        x["holm"] = float(p)
        lift, both = x["main"]["lift"], all(h["lift"] > 1 for h in x["halves"])
        if p < 0.05 and lift >= 1.10 and both:
            x["verdict"] = "Pattern"
        elif x["smallest"][1] <= 1.25:
            x["verdict"] = "No practical pattern" if p < 0.05 and lift > 1 and lift < 1.10 else "No pattern"
        else:
            x["verdict"] = "Can't tell"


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
    for tf in JUDGED:
        x = R[tf]
        print(f"{tf:<4} n {x['main']['n']:>8,}  lift {x['main']['lift']:.3f}  p {x['main']['p']:.4f}  Holm {x['holm']:.3f}  {x['verdict']}")
    return 0 if all(r["match"] for r in rows) else 1


# ------------------------------------------------------------------ chart and report
def chart(tf, x, band, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ink, soft, grid, blue = "#191919", "#666666", "#e7e7e7", "#257de0"
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": "#c4c4c4", "text.color": ink,
                         "axes.labelcolor": soft, "xtick.color": soft, "ytick.color": soft})
    fig, ax = plt.subplots(2, 1, figsize=(11, 6.6), sharex=True, height_ratios=[3, 2], facecolor="#ffffff")
    n = np.arange(1, 111)
    g, mean, lo, hi = band[:, 1:111]
    shown = [k for k in KIHON if k <= 110]
    base = np.where(mean * x["main"]["n"] / 100 >= 2, mean, np.nan)     # no ratio where under 2 lengths are expected
    ratio = [v / base for v in (g, mean, lo, hi)]
    for i, y in enumerate(((g, mean, lo, hi), ratio)):
        ax[i].set_facecolor("#ffffff")
        for k in shown:
            ax[i].axvspan(k - 1.5, k + 1.5, color="#eda100", alpha=0.18, lw=0, label="kihon number ±1" if k == 9 else None)
        ax[i].fill_between(n, y[2], y[3], color="#8a8a8a", alpha=0.35, lw=0, label="mirrored gold, 95% band")
        ax[i].plot(n, y[1], color=soft, lw=1.5, ls="--", label="mirrored gold, average")
        ax[i].plot(n, y[0], color=blue, lw=2, label="gold")
        ax[i].grid(axis="y", color=grid, lw=0.8)
        ax[i].set_axisbelow(True)
        ax[i].spines[["top", "right"]].set_visible(False)
    log = tf not in ("D1", "H4")                # too many empty lengths there for a log axis
    if log:
        ax[0].set_yscale("log")
        ax[0].set_ylim(np.r_[g[g > 0], mean[mean > 0]].min() * 0.7, max(g.max(), mean.max()) * 1.5)
    else:
        ax[0].set_ylim(0, None)
    ax[0].yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}%"))
    ax[0].yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax[0].set_ylabel("share of consolidations" + (" (log)" if log else ""))
    for k in shown:
        ax[0].annotate(str(k), (k, 1.0), xycoords=("data", "axes fraction"), ha="center", va="bottom", fontsize=8, color=soft)
    ax[1].set_ylabel("gold / mirrored average")
    r = 1.1 * np.nanmax(np.abs(np.array(ratio) - 1))
    ax[1].set_ylim(max(0, 1 - r), 1 + r)
    ax[1].set_xlabel("length in bars (start bar up to, not including, the breakout bar)")
    ax[1].set_xticks(range(0, 111, 10))
    ax[1].set_xlim(0, 111)
    ax[0].legend(loc="upper right", frameon=False)
    m = x["main"]
    fig.suptitle(f"{tf} gold consolidations: {m['n']:,} lengths, kihon lift {m['lift']:.3f}, corrected p {x['holm']:.3f}: {x['verdict'].lower()}",
                 x=0.07, ha="left", fontsize=12, y=0.985)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def table(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]) + "\n"


def report(R, rows, date):
    f3, f4, pc = (lambda v: f"{v:.3f}"), (lambda v: f"{v:.4f}"), (lambda v: f"{100 * v:.1f}%")
    lp = lambda x: f"{x['lift']:.3f} (p {x['p']:.3f}, n {x['n']:,})"
    tag = lambda tf: tf if tf in JUDGED else f"{tf} (interest only)"
    order = JUDGED + ["W1", "MN"]
    d1 = R["M1"]
    out = [f"# Gold consolidation length and kihon suchi: results {date}\n",
           "Written by `utilities/kihon-consolidation/study.py run`. Definitions, method and verdict rules: "
           "`investigations/consolidation-kihon/SPECS.md`. Discussion: `experiments/EXPERIMENTAL-NOTES.md` §96.\n",
           f"HistData XAUUSD spot bid (not the XM feed), {d1['first'][:10]} to {d1['last'][:10]} server time. "
           f"{R['D1']['sims']:,} mirrored series per timeframe, {d1['sims']:,} on M1. Seed {SEED}.\n",
           "**Lift** is gold's kihon contrast divided by the mirrored average: 1.00 means no more kihon lengths than chance. "
           "n counts lengths of 1 bar or more; direct reversals (length 0) are listed in table 7.\n",
           "\n## 1. Verdict\n",
           table(["TF", "Bars", "n", "Within ±1 / 2-5 away", "Gold contrast", "Mirrored", "Lift", "p", "Holm p", "Lift before 2018", "Lift from 2018",
                  "Smallest detectable lift (p < 0.05 / hardest Holm step)", "Verdict"],
                 [[tag(tf), f"{x['bars']:,}", f"{x['main']['n']:,}", f"{x['main']['W']:,} / {x['main']['B']:,}", pc(x["main"]["gold"]),
                   pc(x["main"]["null"]), f3(x["main"]["lift"]), f4(x["main"]["p"]), f3(x["holm"]) if "holm" in x else "-",
                   f3(x["halves"][0]["lift"]), f3(x["halves"][1]["lift"]), f"{x['smallest'][0]:.2f} / {x['smallest'][1]:.2f}",
                   f"**{x['verdict']}**" if "verdict" in x else "not judged"] for tf in order for x in [R[tf]]]),
           "\nTimeframes share one price history, so agreement between them is not independent proof.\n",
           "\n## 2. Halves and other settings\n",
           table(["TF", "Before 2018-01-01", "From 2018-01-01", "Settings 10/30/60", "Settings 7/22/44"],
                 [[tag(tf), lp(x["halves"][0]), lp(x["halves"][1]), lp(x["configs"]["10/30/60"]), lp(x["configs"]["7/22/44"])] for tf in order for x in [R[tf]]]),
           "\n## 3. Sensitivity\n",
           table(["TF", "Breakout by alignment alone", "Breakout bar counted", "Counted from the previous trend's extreme"],
                 [[tag(tf)] + [lp(R[tf]["configs"][k]) for k in ("align alone", "breakout bar counted", "from extreme")] for tf in order]),
           "\n## 4. Tolerance and raw share\n",
           table(["TF", "Lift, exact number (±0)", "Lift, ±2", "Lengths of 8+", "Raw share within ±1, gold", "Mirrored", "p"],
                 [[tag(tf), f"{x['tol']['0']['lift']:.3f} (p {x['tol']['0']['p']:.3f})", f"{x['tol']['2']['lift']:.3f} (p {x['tol']['2']['p']:.3f})",
                   f"{x['raw']['n']:,}", pc(x["raw"]["gold"]), pc(x["raw"]["null"]), f3(x["raw"]["p"])] for tf in order for x in [R[tf]]]),
           "\nThe raw share moves whenever gold's ranges are simply longer or shorter than the mirrored ones, so it is not used for the verdict.\n",
           "\n## 5. Each number on its own\n",
           "Count within ±1 / count 2-5 bars away, lift, p, and q (Benjamini-Hochberg within the timeframe; **bold** = q under 0.10). "
           "\"Few\" = fewer than 10 lengths expected, not tested.\n"]
    cell = lambda r: f"{r['within']:,} / {r['near']:,}: " + ("few" if r["p"] is None else ("**" if r["q"] < 0.1 else "") +
                                                            f"{r['lift']:.2f}, p {r['p']:.3f}, q {r['q']:.2f}" + ("**" if r["q"] < 0.1 else ""))
    out += [table(["Number"] + [tag(tf) for tf in order], [[k] + [cell(R[tf]["numbers"][j]) for tf in order] for j, k in enumerate(KIHON)]),
            "\n## 6. Scan of every length from 2 to 110\n",
            "Each length against the lengths up to 5 bars away, compared with the mirrored series. The limit is the |z| that 95% of mirrored series "
            "never pass anywhere in the scan (lengths expected fewer than twice are left out), so about 1 timeframe in 20 shows something by chance. Kihon = within ±1 of a kihon number.\n"]
    srows = []
    for tf in order:
        s = R[tf]["scan"]
        z = np.array(s["z"], float)             # None (not scanned) becomes NaN
        near = lambda L: min(abs(L - k) for k in KIHON) <= 1
        say = lambda i: f"{SCAN[i]} ({'kihon' if near(SCAN[i]) else 'not kihon'}, x{s['ratio'][i]:.2f}, z {z[i]:+.1f}, p {s['p'][i]:.3f})"
        top = [i for i in np.argsort(-np.nan_to_num(z, nan=-99)) if not np.isnan(z[i])][:3]
        srows.append([tag(tf), f"{s['limit']:.2f}", ", ".join(say(i) for i in np.flatnonzero(np.abs(z) > s["limit"])) or "none", int(np.sum(~np.isnan(z))), ", ".join(say(i) for i in top)])
    out += [table(["TF", "Limit on |z|", "Lengths past the limit", "Lengths scanned", "Three largest excesses"], srows),
            "\n## 7. What the consolidations look like\n",
            table(["TF", "All", "Direct reversals (mirrored share)", "n", "Median (mirrored)", "75th (mirrored)", "90th (mirrored)", "Started inside: n, median",
                   "Started past: n, median", "Bull run: n, median", "Selloff: n, median", "Continuation: n, median", "Reversal: n, median"],
                  [[tag(tf), f"{x['events']:,}", f"{x['direct']:,}, {pc(x['direct'] / x['events'])} ({pc(x['direct_null'])})", f"{x['events'] - x['direct']:,}"] +
                   [f"{x[f'q{q}']} ({x[f'q{q}_null']})" for q in (50, 75, 90)] +
                   [f"{x[k][0]:,} ({pc(x[k][0] / (x['events'] - x['direct']))}), {x[k][1]:g}" for k in ("inside", "past", "bull", "sell", "cont", "turn")]
                   for tf in order for x in [R[tf]["desc"]]]),
            "\nLengths in bars; medians after the direct reversals are taken out.\n",
            "\n## 8. Breakout follow-through\n",
            "Breakouts after a kihon length (±1) against breakouts after lengths 2-5 bars away. The difference is averaged inside each number's "
            "neighbourhood; p (two-sided) comes from 5,000 shuffles of the kihon label there. \"Mirrored difference\" is the same number averaged over 200 mirrored series (100 on M1), with gold's rank around it "
            "as p: it shows what the Chikou's look-back does on its own. No spread, no trading rules.\n"]
    ho = dict(zip(JUDGED, holm([R[tf]["follow"]["move"]["p"] for tf in JUDGED])))
    frows = []
    nul = lambda q, k, nd: f"{k * q['null_diff']:+.{nd}f} (p {q['null_p']:.3f})"
    for tf in order:
        x = R[tf]["follow"]
        m, r, t = x["move"], x["race"], x["trend"]
        frows.append([tag(tf), f"{m['n_kihon']:,} / {m['n_near']:,}", f"{m['kihon']:+.3f} / {m['near']:+.3f}", f"{m['diff']:+.3f} (p {m['p']:.3f}" + (f", Holm {ho[tf]:.2f})" if tf in ho else ")"), nul(m, 1, 3), f"{pc(r['kihon'])} of {r['n_kihon']:,} / {pc(r['near'])} of {r['n_near']:,}", f"{100 * r['diff']:+.1f} pts (p {r['p']:.3f})", nul(r, 100, 1),
                      x["both_in_one_bar"], f"{t['kihon']:.1f} / {t['near']:.1f}", f"{t['med_kihon']:g} / {t['med_near']:g}", f"{t['diff']:+.2f} (p {t['p']:.3f})", nul(t, 1, 2)])
    out += [table(["TF", "n: kihon / near", "Move after 26 bars, ATR", "Difference", "Mirrored difference", "+1 ATR before -1 ATR", "Difference", "Mirrored difference",
                   "Left out (both in one bar)", "Trend length, mean bars", "Median", "Difference in means", "Mirrored difference"], frows),
            "\n## 9. Ten consolidations counted twice\n", "Picked at random and counted again from the M1 file by separate plain-Python code.\n",
            table(["TF", "Start", "Breakout bar", "Bars", "Direction", "Recount", "Same"],
                  [[r["tf"], r["start"][:16], r["end"][:16], r["bars"], r["direction"], r["recount"], "yes" if r["match"] else "NO"] for r in rows]),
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
    r.add_argument("--out", default=os.path.join(HERE, "results", dt.date.today().isoformat()))
    r.set_defaults(f=run)
    a = ap.parse_args()
    sys.exit(a.f(a))


if __name__ == "__main__":
    main()
