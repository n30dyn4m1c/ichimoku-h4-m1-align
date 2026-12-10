#!/usr/bin/env python3
"""Minute-by-minute simulator of the live VPS EA (ichimoku-h4-m1-vps-ea.mq5).

A Python port of the EA's trading logic, run on HistData M1 bid bars
(download.py) in the broker's server time, sized like XM's Micro GOLDm#
(1 lot = 1 oz, 0.1 lot minimum). It is a screening tool: many start dates,
risk plans and settings in seconds, where an MT5 real-tick run does one.
MT5 real ticks stay the reference (notes §69).

What is ported, as live (M5 tier off):
  - the bottom-up chain M1..tier TF aligned (price and chikou beyond tenkan,
    kijun and cloud), scanned H4 -> M15, the largest aligned tier opening;
  - the cloud-bias gate: future cloud of the tier TF and the TF below
    (M1 current + future for the M5 tier);
  - H4 bias, H1 stand-in on a flat H4 for M15/M30, D1 filter on the H4 tier;
  - supersede: a new bigger tier closes the smaller ones;
  - kumo-touch exit at the M1 open, break-even (1 ATR, 0.5 on H1/H4,
    + 15 points), chandelier (2 ATR spike lock, 0.5 on H1/H4, 1 ATR behind
    the forming tier bar's peak, 0.3 ATR minimum step), the 8 x ATR
    disaster stop as a broker stop;
  - the risk bands on equity with floating P/L against 2 x ATR, floored to
    the lot step, lifted to the minimum lot, capped to 80% of free margin.

Each M1 bar k: at its open the EA acts on everything closed before it
(exits, stop modifications, entries at the open price); then the bar's
range is checked against the broker-side stops. Ask = bid + --spread.

Not modelled: swaps, slippage, a varying spread, the rejection exit (off in
the live build), and the order in which a stop and a level touch happen
inside one minute.

Calibration against MT5 real ticks, $100 each year (notes §50, §69):
  2024: MT5 ruined 2024-08-02         sim ruined 2024-08-02
  2025: MT5 +$14,646, PF 2.03          sim +$14,658, PF 2.05
  2026: MT5 +$13,295, PF 1.52          sim +$1,396 (same tier edge at a fixed
        lot; the compounded path diverges in a June-August losing run)

Usage:
    python3 utilities/vps-sim/download.py                    # once: fetch the data
    python3 utilities/vps-sim/vpssim.py calibrate            # the MT5 check above
    python3 utilities/vps-sim/vpssim.py run --from 2025-01-01 --to 2026-01-01 --start-eq 100
    python3 utilities/vps-sim/vpssim.py roll --start-eq 100 --months 12
    python3 utilities/vps-sim/vpssim.py roll --start-eq 100 --risk-scale 0.5
    python3 utilities/vps-sim/vpssim.py roll --start-eq 100 --disaster 2      # §66 quarter stop
    python3 utilities/vps-sim/vpssim.py run --fixed-lot --from 2023-04-15     # edge without compounding
    python3 utilities/vps-sim/vpssim.py roll --start-eq 100 --fixes           # §73: the EA's default-on fixes
    python3 utilities/vps-sim/vpssim.py roll --start-eq 100 --one-pos         # §73: one review fix alone
    python3 utilities/vps-sim/vpssim.py roll --start-eq 100 --recommended --risk-scale 0.5   # §74
    python3 utilities/vps-sim/validate.py matrix                              # §74: the whole validation
    python3 utilities/vps-sim/keylevel_study.py all                           # §75: HTF key-level TP study
    python3 utilities/vps-sim/flatguard_study.py                              # §78: flat-level continuation guard
    python3 utilities/vps-sim/conservative_study.py                           # §80: H1+H4 fork, M1 gate vs M5 chain
    python3 utilities/vps-sim/forex_study.py                                  # §81: the live EA on EURUSD, GBPUSD, USDCHF
    python3 utilities/vps-sim/forex_study.py --set jpy                        # §82: EURJPY, GBPJPY

Porting another EA: keep load(), ichi(), build() and the run/roll harness,
and write that EA's entry and exit rules in place of sim(). Check the port
against one MT5 real-tick run before trusting it.
"""
import argparse
import os

import numpy as np
import pandas as pd
from numba import njit

HERE = os.path.dirname(os.path.abspath(__file__))
TFMIN = [1, 5, 15, 30, 60, 240]        # stack index 0..5: M1 M5 M15 M30 H1 H4 (D1 is index 6)
TIER = ["M5", "M15", "M30", "H1", "H4", "rM5", "rM15", "rM30", "rH1", "rH4"]   # r = reversal trade (§75)
KLTF = [15, 30, 60, 240, 1440, "W", "M"]   # key-level TFs (§75): index 0..6 = M15 M30 H1 H4 D1 W1 MN1
KLNAME = ["M15", "M30", "H1", "H4", "D1", "W1", "MN1"]
RISK_LIVE = np.array([[1.0, 1.0, 5.0, 10.0, 20.0],     # band 1 (< $7,000):  M5 M15 M30 H1 H4
                      [0.5, 0.5, 2.5, 5.0, 10.0],      # band 2 (< $13,000)
                      [0.1, 0.1, 0.2, 1.0, 2.0]])      # band 3
# Notes §74. DEFECTS: the defect fixes the simulator can see (#1 one position, #3 peak since entry).
# RECOMMENDED: those plus #2 stop-aware sizing, the open-risk cap, the drawdown risk cut, Friday flat
# and the daily/weekly loss limits (the EA inputs are listed in PROMOTION.md).
DEFECTS = dict(one_pos=True, peak_entry=True)
RECOMMENDED = dict(DEFECTS, cloud_size=True, max_open_risk=30.0, dd_at=25.0, dd_factor=0.5, fri_flat=22,
                   daily_loss=5.0, weekly_loss=10.0)
REASON = {0: "kumo touch", 1: "BE/trail stop", 2: "superseded", 3: "stop-out", 4: "disaster stop",
          5: "weekend flat", 6: "key-level TP", 7: "key-level TP, H4+D1 hold", 8: "reversal TP", 10: "reversal stop",
          11: "reversal kijun cross", 12: "key level, held to HTF close", 13: "flat-level tight stop"}


# ------------------------------------------------------------------ data and indicators
def load(pair="XAUUSD", server_tz="Europe/Athens"):
    """M1 bid bars indexed by naive server time (XM: EET/EEST, day opens at 00:00)."""
    df = pd.read_pickle(os.path.join(HERE, "data", f"{pair}.pkl"))
    ny = pd.DatetimeIndex(df.t).tz_localize("America/New_York", ambiguous="NaT", nonexistent="NaT")
    keep = ~ny.isna()
    df = df[keep]
    idx = ny[keep].tz_convert(server_tz).tz_localize(None)
    df = df.set_index(idx)[["o", "h", "l", "c"]]
    df = df[~df.index.duplicated()].sort_index()
    return df[df.index.dayofweek < 5]


def ichi(df):
    """Ichimoku 9/26/52 as MT5 draws it, ATR(14) as MT5's iATR (simple mean of true range),
    and the family's CheckAlign: price beyond tenkan, kijun and the cloud under it, and the
    chikou (this close) beyond the high/low, tenkan, kijun and cloud 26 bars back."""
    h, l, c = df.h, df.l, df.c
    mid = lambda n: (h.rolling(n).max() + l.rolling(n).min()) / 2
    t, k = mid(9), mid(26)
    fa, fb = (t + k) / 2, mid(52)                       # the future cloud printed now
    sa, sb = fa.shift(26), fb.shift(26)                 # the cloud under the bar
    tr = pd.concat([h - l, (h - c.shift()).abs(), (l - c.shift()).abs()], axis=1).max(axis=1)
    x = {n: v.values for n, v in dict(o=df.o, h=h, l=l, c=c, t=t, k=k).items()}
    x["ctop"], x["cbot"] = np.fmax(sa.values, sb.values), np.fmin(sa.values, sb.values)
    x["far"] = np.sign(np.nan_to_num((fa - fb).values))
    x["now"] = np.sign(np.nan_to_num((sa - sb).values))
    x["atr"] = tr.rolling(14).mean().values
    s = lambda a: pd.Series(a).shift(26).values
    hi26 = np.fmax.reduce([s(x["h"]), s(x["t"]), s(x["k"]), s(x["ctop"])])
    lo26 = np.fmin.reduce([s(x["l"]), s(x["t"]), s(x["k"]), s(x["cbot"])])
    up = (c.values > np.fmax.reduce([x["t"], x["k"], x["ctop"]])) & (c.values > hi26)
    dn = (c.values < np.fmin.reduce([x["t"], x["k"], x["cbot"]])) & (c.values < lo26)
    x["align"] = up.astype(np.int8) - dn.astype(np.int8)
    return x


def build(df):
    """For each M1 bar k, the values of every TF's last bar closed by the open of k (MT5's
    shift 1), and the id of the TF bar containing k (for the chandelier's forming-bar peak)."""
    t = df.index.values
    n = len(df)
    A = np.zeros((7, n), np.int8)
    FAR, NOW = np.zeros((6, n), np.int8), np.zeros((6, n), np.int8)
    CT, CB, ATR = np.full((6, n), np.nan), np.full((6, n), np.nan), np.full((6, n), np.nan)
    BID = np.zeros((6, n), np.int64)
    for j, m in enumerate(TFMIN + [1440]):
        r = df if m == 1 else df.resample(f"{m}min", label="left", closed="left", origin="start_day").agg(
            {"o": "first", "h": "max", "l": "min", "c": "last"}).dropna()
        x = ichi(r)
        close_t = (r.index + pd.Timedelta(minutes=m)).values
        ix = np.searchsorted(close_t, t, side="right") - 1
        ok = ix >= 0
        g = lambda a, fill: np.where(ok, a[np.clip(ix, 0, None)], fill)
        A[j] = g(x["align"], 0)
        if j < 6:
            FAR[j], NOW[j] = g(x["far"].astype(np.int8), 0), g(x["now"].astype(np.int8), 0)
            CT[j], CB[j], ATR[j] = g(x["ctop"], np.nan), g(x["cbot"], np.nan), g(x["atr"], np.nan)
            BID[j] = np.searchsorted(r.index.values, t, side="right") - 1
    return A, FAR, NOW, CT, CB, ATR, BID


def keylevels(main, pair="XAUUSD"):
    """Notes §75. The tenkan, kijun, Span A and Span B of each key-level TF's last closed bar (MT5 shift 1;
    the spans are the cloud drawn under that bar), plus its close, ATR(14) and the id of the bar holding each
    M1 bar. Computed on data/<PAIR>-long.pkl when present (the monthly cloud needs 78 months of history),
    else on the main file, and mapped onto the simulator's M1 index. W1 bars start on Sunday, MN1 on the 1st."""
    path = os.path.join(HERE, "data", f"{pair}-long.pkl")
    src = load(pair + "-long") if os.path.exists(path) else load(pair)
    t = main.index.values
    n = len(t)
    KL = np.full((7, 4, n), np.nan); KLC = np.full((7, n), np.nan); KLA = np.full((7, n), np.nan)
    KLB = np.zeros((7, n), np.int64); KLE = np.zeros((7, n), np.int64)
    KRH = np.full((7, n), np.nan); KRL = np.full((7, n), np.nan)   # forming-bar high/low through bar k-1
    agg = {"o": "first", "h": "max", "l": "min", "c": "last"}
    for i, m in enumerate(KLTF):
        if m == "W":
            key = src.index.normalize() - pd.to_timedelta((src.index.dayofweek + 1) % 7, unit="D")
            r = src.groupby(key).agg(agg); close_t = (r.index + pd.Timedelta(days=7)).values
        elif m == "M":
            key = src.index.to_period("M").to_timestamp()
            r = src.groupby(key).agg(agg); close_t = (r.index + pd.offsets.MonthBegin(1)).values
        else:
            r = src.resample(f"{m}min", label="left", closed="left", origin="start_day").agg(agg).dropna()
            close_t = (r.index + pd.Timedelta(minutes=m)).values
        hh, ll, cc = r.h, r.l, r.c
        mid = lambda w: (hh.rolling(w).max() + ll.rolling(w).min()) / 2
        tk, kj = mid(9), mid(26)
        sa, sb = ((tk + kj) / 2).shift(26), mid(52).shift(26)
        tr = pd.concat([hh - ll, (hh - cc.shift()).abs(), (ll - cc.shift()).abs()], axis=1).max(axis=1)
        at = tr.rolling(14).mean()
        ix = np.searchsorted(close_t, t, side="right") - 1
        ok = ix >= 0
        jx = np.clip(ix, 0, None)
        for q, v in enumerate((tk, kj, sa, sb)):
            KL[i, q] = np.where(ok, v.values[jx], np.nan)
        KLC[i] = np.where(ok, cc.values[jx], np.nan)
        KLA[i] = np.where(ok, at.values[jx], np.nan)
        KLB[i] = np.searchsorted(r.index.values, t, side="right") - 1
        KLE[i] = close_t[np.clip(KLB[i], 0, None)].astype("datetime64[m]").astype(np.int64)   # bar end, minutes
        g = pd.Series(KLB[i])
        rh = pd.Series(main.h.values).groupby(g).cummax().values
        rl = pd.Series(main.l.values).groupby(g).cummin().values
        KRH[i, 1:], KRL[i, 1:] = rh[:-1], rl[:-1]        # at k: the bar holding k-1, from its open through k-1
    return KL, KLC, KLA, KLB, KLE, KRH, KRL


def flatarrays(main, KL, nbars=5, tol=0.05, pair="XAUUSD"):
    """Notes §78. FL[i, q, k]: key line q of TF i is flat, its last nbars closed values within tol x ATR(TF i)
    (ATR of the last closed bar); HC[j, k]: the close of the (j+1)-th last closed H4 bar (j = 0..2); M5K[k]:
    the M5 kijun of the last closed M5 bar."""
    path = os.path.join(HERE, "data", f"{pair}-long.pkl")
    src = load(pair + "-long") if os.path.exists(path) else load(pair)
    t = main.index.values
    n = len(t)
    FL = np.zeros((7, 4, n), np.bool_)
    HC = np.full((3, n), np.nan)
    agg = {"o": "first", "h": "max", "l": "min", "c": "last"}
    for i, m in enumerate(KLTF):
        if m == "W":
            key = src.index.normalize() - pd.to_timedelta((src.index.dayofweek + 1) % 7, unit="D")
            r = src.groupby(key).agg(agg); close_t = (r.index + pd.Timedelta(days=7)).values
        elif m == "M":
            key = src.index.to_period("M").to_timestamp()
            r = src.groupby(key).agg(agg); close_t = (r.index + pd.offsets.MonthBegin(1)).values
        else:
            r = src.resample(f"{m}min", label="left", closed="left", origin="start_day").agg(agg).dropna()
            close_t = (r.index + pd.Timedelta(minutes=m)).values
        hh, ll, cc = r.h, r.l, r.c
        mid = lambda w: (hh.rolling(w).max() + ll.rolling(w).min()) / 2
        tk, kj = mid(9), mid(26)
        sa, sb = ((tk + kj) / 2).shift(26), mid(52).shift(26)
        tr = pd.concat([hh - ll, (hh - cc.shift()).abs(), (ll - cc.shift()).abs()], axis=1).max(axis=1)
        at = tr.rolling(14).mean()
        ix = np.searchsorted(close_t, t, side="right") - 1
        ok = ix >= 0
        jx = np.clip(ix, 0, None)
        for q, v in enumerate((tk, kj, sa, sb)):
            flat = ((v.rolling(nbars).max() - v.rolling(nbars).min()) <= tol * at).values
            FL[i, q] = ok & flat[jx]
        if i == 3:
            for j in range(3):
                HC[j] = np.where(ix - j >= 0, cc.values[np.clip(ix - j, 0, None)], np.nan)
    r = main.resample("5min", label="left", closed="left", origin="start_day").agg(agg).dropna()
    kj5 = ((r.h.rolling(26).max() + r.l.rolling(26).min()) / 2).values
    ix = np.searchsorted((r.index + pd.Timedelta(minutes=5)).values, t, side="right") - 1
    M5K = np.where(ix >= 0, kj5[np.clip(ix, 0, None)], np.nan)
    return FL, HC, M5K


@njit(cache=True)
def kl_next(KL, k, i0, d, floor):
    """The nearest key line at or beyond the profit floor in the trade's direction (long: the lowest
    line >= floor; short: the highest <= floor), over the TFs i0..6. Returns (value, TF index) or (nan, -1)."""
    best = np.nan; bi = -1
    for i in range(i0, 7):
        for q in range(4):
            v = KL[i, q, k]
            if not (v > 0):
                continue
            if d == 1:
                if v >= floor and (bi < 0 or v < best):
                    best = v; bi = i
            elif v <= floor and (bi < 0 or v > best):
                best = v; bi = i
    return best, bi


@njit(cache=True)
def kl_near(KL, k, i0, px, tol, first, TN, touch, lo, hi, KRH, KRL, RU):
    """The key line over the TFs i0..6 closest to px, if within tol of px; with touch, a line inside the
    M1 bar's range lo..hi (widened by tol) instead. With first, only a line that has had at most one touch
    (TN <= 1) and never one already faded (RU). Returns (value, TF index, line index) or (nan, -1, -1)."""
    best = np.nan; bi = -1; bq = -1; bd = 1e300
    for i in range(i0, 7):
        for q in range(4):
            v = KL[i, q, k]
            if not (v > 0):
                continue
            if first and TN[i, q] > 1:
                continue
            if RU[i, q]:
                continue
            if touch == 2:                              # the line's own TF bar touched it
                if not (KRL[i, k] - tol <= v and KRH[i, k] + tol >= v):
                    continue
            elif touch == 1:
                if v < lo - tol or v > hi + tol:
                    continue
            elif abs(v - px) > tol:
                continue
            dd = abs(v - px)
            if dd < bd:
                best = v; bi = i; bq = q; bd = dd
    return best, bi, bq


@njit(cache=True)
def kl_conf(KL, KLA, k, px, tol):
    """An H4 line and a D1, W1 or MN1 line both within tol x ATR(H4) of px."""
    t = tol * KLA[3, k]
    h4 = False; d1 = False
    for q in range(4):
        if abs(KL[3, q, k] - px) <= t:
            h4 = True
        for i in range(4, 7):
            if abs(KL[i, q, k] - px) <= t:
                d1 = True
    return h4 and d1


# ------------------------------------------------------------------ the EA
@njit(cache=True)
def sim(o, h, l, c, A, FAR, NOW, CT, CB, ATR, BID, DAY, TOD, DOW, TMIN, SPR, k0, k1, start_eq, risk, lev,
        disaster_mult, m5tier, contract0, lotmin, lotstep,
        one_pos, cloud_size, peak_entry, arm_peak, realign, minlot_gate, daily_loss,
        weekly_loss, max_open_risk, fri_stop, fri_flat, q_from, q_to, streak_n, pause_min,
        dd_at, dd_factor, exit_max_spread, max_spread,
        kl, KL, KLC, KLA, KLB, KLE, KRH, KRL, late_min, kl_min_i, kl_floor, kl_conf_tol, re_mode, re_scope, breach_lvltf, breach_buf,
        rev, rev_tol, rev_stop, rev_risk, rev_min_rr, rev_min_lv, rev_max_lv, rev_first, rev_touch, rev_once,
        rev_newline, fl_on, FL, HC, M5K, fl_zone, fl_nc, fl_brk, fl_stop, fl_cap, fl_buf,
        min_lv, chain_base, margin_skip, point, CONV, td_top, no_h1s, no_d1, cloud_mode, d1_all, gate_on, GATE):
    # Symbol (notes §81), 0.01 / False = XM Micro GOLDm# as before:
    #   point        the symbol's point (BE cover 15 points, the §78 kijun buffer)
    #   CONV         USD per unit of the quote currency at each minute's open: profit, loss, the sizing
    #                distance and the margin (lots x contract x price, in the quote) are converted with it.
    #                1 when USD is the quote (XAUUSD, EURUSD, GBPUSD); 1 / o[k] when USD is the base
    #                (USDCHF: the margin is then lots x contract / leverage); 1 / USDJPY for a JPY cross.
    # §80 conservative fork, all 0 / False = the live build:
    #   min_lv       lowest tier that may open a trend or reversal trade (3 = H1: H1 and H4 only)
    #   chain_base   first stack TF the chain must align from (0 = M1 as live, 1 = M5: no M1 gate);
    #                also used by the re_mode 1/3 lock release
    #   margin_skip  skip an entry when not even the minimum lot fits 80% of free margin (the live
    #                build sends the minimum lot regardless)
    # Paper ablations (research-paper R4), all 0 / False = the live build:
    #   td_top       top-down alignment: every tier needs the whole stack chain_base..td_top aligned
    #                (5 = M1..H4), not just chain_base..tier TF; the bias gate is then met by H4 itself
    #   no_h1s       no H1 stand-in: a flat H4 blocks every tier
    #   no_d1        no D1 filter on the H4 tier
    #   cloud_mode   cloud-twist gate: 0 live (future cloud of the tier TF and the TF below), 1 off,
    #                2 tier TF only, 3 current + future cloud on the tier TF and the TF below
    #   d1_all       every tier needs D1 aligned too (price and chikou clear on D1), not only the H4 tier
    # §86 HTF loss-pattern filters (gate_on): GATE[lv, k] is a bit mask built in Python from any HTF context
    # (htf_loss_study.py); bit 1 blocks a trend buy of tier lv at minute k, bit 2 a trend sell. The tier is
    # skipped and smaller tiers may still open, as the §78 guard does. Reversals are not gated.
    # §78 flat-level guard (fl_on): a trend entry within fl_zone x ATR(H4) of a flat key line (FL, TFs
    # max(kl_min_i, H4)..MN1) needs the last fl_nc closed H4 bars all beyond it, one by fl_brk x ATR(H4);
    # a continuation that passes gets a tight stop (fl_stop 1: the M5 kijun -/+ fl_buf, inside fl_cap x
    # ATR(H4), else that cap; 2: the cap) instead of the disaster stop.
    # Review-fix switches (notes §73), all False / 0 = the live build:
    #   one_pos     #1  a running tier blocks itself and every smaller tier
    #   cloud_size  #2  size on max(2 ATR, distance to the tier cloud), capped at the disaster stop
    #   peak_entry  #3  chandelier peak from M1 bars since entry, not the forming tier bar
    #   arm_peak    #4  the chandelier arms on the peak reached, not the bid at the minute open
    #   realign     #5  after a broker-side stop the tier must lose alignment before re-entering
    #   minlot_gate #10 skip (walk down) a tier whose minimum lot would risk more than this % (0 = off)
    #   daily_loss  #12 no entries for the rest of the day once equity is this % below its start (0 = off)
    # Revamp safety switches (notes §74), all 0 / -1 = the live build:
    #   weekly_loss      no entries for the rest of the week (Monday start) after this % loss
    #   max_open_risk    cap the lots so the loss at every hard stop on the symbol, the new trade's
    #                    disaster stop included, stays within this % of equity; skip a tier that cannot fit
    #   fri_stop         no new entries on Friday from this server hour
    #   fri_flat         close everything on Friday at this server hour, and no entries after it
    #   q_from, q_to     quiet window in minutes of the server day (may wrap midnight): no entries inside
    #   streak_n, pause_min   every loss that makes the run of losing trades >= streak_n pauses entries
    #   dd_at, dd_factor      risk x dd_factor while equity is dd_at % or more below its high-water mark
    #   exit_max_spread  the kumo-touch exit waits while the spread is above this (§73 #6)
    #   max_spread       the live entry gate InpMaxSpreadPoints (0.60); inert at the default 0.30 spread
    # Higher-timeframe key levels (notes §75), all off = the live build:
    #   kl           take profit at the nearest key line (tenkan, kijun, Span A, Span B) of a TF above the
    #                tier, M30..MN1, that lies at least kl_floor x ATR(tier) beyond the entry; a broker TP,
    #                refreshed each minute; a line that jumps onto the price closes the trade at market
    #   late_min     > 0: a touch inside the last late_min minutes of the line's own TF bar does not take
    #                profit; the trade is held and closed at market when that bar closes (reason 12)
    #   kl_min_i     lowest key-level TF index (0 M15 .. 6 MN1); a tier never targets its own TF or below
    #   kl_conf_tol  > 0: an exit at a level with an H4 line AND a D1/W1/MN1 line within this x ATR(H4)
    #                blocks every new trend entry until the next H4 bar opens
    #   re_mode      after a key-level TP, a same-direction re-entry waits for: 0 nothing, 1 the TP tier's
    #                chain to break and re-form, 2 a close beyond the level, 3 whichever comes first
    #   re_scope     0 the lock covers the TP tier and smaller, 1 every tier
    #   breach_lvltf the close in re_mode 2/3 is on the level's TF (else the tier's TF), beyond the level
    #                by breach_buf x ATR of that TF
    #   rev          an entry signal (every gate passed) whose price sits within rev_tol x ATR(tier) of a key
    #                line of a TF above the tier opens the opposite trade instead: stop rev_stop x ATR(tier)
    #                beyond the line, TP at the tier's kijun, lots as the trend trade's (x rev_risk); skipped when the
    #                reward/risk is below rev_min_rr. Tiers rev_min_lv..rev_max_lv. Every tier that signals in
    #                the same minute opens its own reversal (one per tier), no trend trade opens that minute,
    #                and every open reversal takes profit at the kijun of the LOWEST tier with one open.
    #   rev_first    reversals only on a line's first touch. A touch is an M1 bar within 0.1 x ATR(H4) of the
    #                line; it ends once price is 0.5 x ATR(H4) away, and the next one is a second touch. A
    #                line whose value moves 0.5 x ATR(H4) from its first-touch value counts as a new line.
    #   rev_touch    0: price within rev_tol x ATR(tier) of the line. 1: the last closed M1 bar's range (widened
    #                by rev_tol x ATR(tier)) reaches it. 2: the line's OWN TF bar (H4 line: the H4 candle, from
    #                its open through the last closed M1 bar) reaches it. With 2 a first touch is the first TF bar
    #                to touch the line; it ends once a whole TF bar closes without touching, and a line whose value
    #                moves 0.5 x ATR(its TF) from the first-touch value is a new line
    #   rev_once     a line that has been faded is never faded again, however often it is touched, until its
    #                value moves rev_newline x ATR(its TF) from the faded value (a new line); the same rule
    #                resets the first-touch count. Every tier that fades in the same minute still opens.
    NL = 5
    st = np.zeros(NL, np.int64); lots = np.zeros(NL); ent = np.zeros(NL); sl = np.zeros(NL)
    pkH = np.zeros(NL); pkL = np.zeros(NL); be = np.zeros(NL, np.bool_); topen = np.zeros(NL, np.int64)
    bal = start_eq
    trades = []            # (level, dir, k_open, k_close, lots, pnl, reason, equity at entry)
    eqc = np.zeros(k1 - k0)
    runH = np.zeros((6,)); runL = np.zeros((6,)); lastbid = -np.ones(6, np.int64)
    ruined = -1
    pt = point
    contract = contract0
    needR = np.zeros(NL, np.int64); dsl = np.zeros(NL)
    tgt = np.zeros(NL, np.bool_); tsl = np.zeros(NL)       # §78 tight stop on a continuation
    day = -1; day_eq = start_eq
    week = -1; week_eq = start_eq; hwm = start_eq; streak = 0; pause_until = -1
    tpv = np.zeros(NL); kfl = np.zeros(NL)                 # §75 key-level TP and its profit floor
    pend = -np.ones(NL, np.int64); pend_i = np.zeros(NL, np.int64); pend_L = np.zeros(NL)   # held to HTF close
    lock_d = 0; lock_lv = 0; lock_L = 0.0; lock_i = 0; lock_bar = 0; hold_bar = -1
    TN = np.zeros((7, 4), np.int64); TV = np.zeros((7, 4)); TIN = np.zeros((7, 4), np.bool_)   # touches
    TB = -np.ones((7, 4), np.int64); TBT = np.zeros((7, 4), np.bool_)    # rev_touch 2: current TF bar, touched
    RU = np.zeros((7, 4), np.bool_); RUV = np.zeros((7, 4))              # rev_once: line faded, at this value
    FI = -np.ones(NL, np.int64); FQ = -np.ones(NL, np.int64)              # lines faded this minute
    rst = np.zeros(NL, np.int64); rlots = np.zeros(NL); rent = np.zeros(NL); rsl = np.zeros(NL)
    rtp = np.zeros(NL); rko = np.zeros(NL, np.int64)       # §75 reversal trades, one slot per tier
    for k in range(k0, k1):
        contract = contract0 * CONV[k]
        spread = SPR[k]
        bid = o[k]; ask = o[k] + spread
        for j in range(6):                              # forming-bar extremes up to k-1
            if BID[j, k] != lastbid[j]:
                lastbid[j] = BID[j, k]; runH[j] = bid; runL[j] = bid
            else:
                runH[j] = max(runH[j], h[k - 1], bid); runL[j] = min(runL[j], l[k - 1], bid)
        if rev and rev_once:                              # §75 a faded line becomes new once its value moves
            for i in range(7):
                for q in range(4):
                    if RU[i, q] and KLA[i, k] > 0 and abs(KL[i, q, k] - RUV[i, q]) > rev_newline * KLA[i, k]:
                        RU[i, q] = False; TN[i, q] = 0; TIN[i, q] = False
        if rev and rev_first and rev_touch == 2:          # §75 touch count per line, by the line's own TF bar
            for i in range(7):
                b = KLB[i, k - 1]
                for q in range(4):
                    v = KL[i, q, k]
                    if not (v > 0) or not (KLA[i, k] > 0):
                        continue
                    rd = (rev_newline if rev_once else 0.5) * KLA[i, k]
                    if TN[i, q] > 0 and not RU[i, q] and abs(v - TV[i, q]) > rd:
                        TN[i, q] = 0; TIN[i, q] = False   # the line moved: a new line
                    if b != TB[i, q]:
                        if TB[i, q] >= 0 and not TBT[i, q]:
                            TIN[i, q] = False             # a whole TF bar closed without touching
                        TB[i, q] = b; TBT[i, q] = False
                    if KRL[i, k] <= v and KRH[i, k] >= v:
                        TBT[i, q] = True
                        if not TIN[i, q]:
                            TN[i, q] += 1; TIN[i, q] = True
                            if TN[i, q] == 1:
                                TV[i, q] = v
        elif rev and rev_first and KLA[3, k] > 0:         # §75 touch count per line, from bar k-1
            a4 = KLA[3, k]
            for i in range(7):
                for q in range(4):
                    v = KL[i, q, k]
                    if not (v > 0):
                        continue
                    rd = rev_newline * KLA[i, k] if rev_once else 0.5 * a4
                    if TN[i, q] > 0 and not RU[i, q] and abs(v - TV[i, q]) > rd:
                        TN[i, q] = 0; TIN[i, q] = False   # the line moved: a new line
                    tt = 0.0 if rev_touch == 1 else 0.1 * a4
                    near = l[k - 1] <= v + tt and h[k - 1] >= v - tt
                    if near and not TIN[i, q]:
                        TN[i, q] += 1; TIN[i, q] = True
                        if TN[i, q] == 1:
                            TV[i, q] = v
                    elif TIN[i, q] and abs(bid - v) > 0.5 * a4:
                        TIN[i, q] = False
        # ---- §75 reversal trades: weekend flat; the lowest open tier's kijun is every reversal's TP,
        #      and a kijun at or past the price closes them at market
        rlo = -1
        for lv in range(NL):
            if rst[lv] != 0:
                rlo = lv
                break
        kj = KL[rlo - 1, 1, k] if rlo >= 1 else np.nan
        for lv in range(NL):
            if rst[lv] == 0:
                continue
            px = bid if rst[lv] == 1 else ask
            why = -1
            if fri_flat >= 0 and DOW[k] == 4 and TOD[k] >= fri_flat * 60:
                why = 5
            elif kj > 0:
                if (px - kj) * rst[lv] >= 0:
                    why = 11
                else:
                    rtp[lv] = kj
            if why >= 0:
                pnl = (px - rent[lv]) * rst[lv] * rlots[lv] * contract
                bal += pnl
                trades.append((5 + lv, rst[lv], rko[lv], k, rlots[lv], pnl, why, 0.0))
                rst[lv] = 0
        # ---- exits and protection at the open of k
        for lv in range(NL):
            if st[lv] == 0:
                continue
            tf = lv + 1
            d = st[lv]
            if fri_flat >= 0 and DOW[k] == 4 and TOD[k] >= fri_flat * 60:
                px = bid if d == 1 else ask
                pnl = (px - ent[lv]) * d * lots[lv] * contract
                bal += pnl
                trades.append((lv, d, topen[lv], k, lots[lv], pnl, 5, 0.0))
                st[lv] = 0
                if pnl < 0:
                    streak += 1
                    if streak_n > 0 and streak >= streak_n:
                        pause_until = TMIN[k] + pause_min
                else:
                    streak = 0
                continue
            touch = (d == 1 and bid <= CT[tf, k]) or (d == -1 and ask >= CB[tf, k])
            if touch and not (exit_max_spread > 0 and spread > exit_max_spread):
                px = bid if d == 1 else ask
                pnl = (px - ent[lv]) * d * lots[lv] * contract
                bal += pnl
                trades.append((lv, d, topen[lv], k, lots[lv], pnl, 0, 0.0))
                st[lv] = 0
                if pnl < 0:
                    streak += 1
                    if streak_n > 0 and streak >= streak_n:
                        pause_until = TMIN[k] + pause_min
                else:
                    streak = 0
                continue
            if kl:                                      # §75: key line at or past the price -> exit at market
                px = bid if d == 1 else ask
                go = False; why = 6
                if pend[lv] >= 0:                       # held for the line's TF bar to close
                    L = pend_L[lv]; li = pend_i[lv]
                    if KLB[li, k] != pend[lv]:
                        go = True; why = 12
                    tpv[lv] = 0.0
                else:
                    L, li = kl_next(KL, k, max(tf - 1, kl_min_i), d, kfl[lv])
                    if li >= 0:
                        late = late_min > 0 and KLE[li, k] - TMIN[k] <= late_min
                        touched = (px - L) * d >= 0
                        if late and not touched and k - 1 >= topen[lv]:
                            touched = (d == 1 and h[k - 1] >= L) or (d == -1 and l[k - 1] + SPR[k - 1] <= L)
                        if touched and late:
                            pend[lv] = KLB[li, k]; pend_i[lv] = li; pend_L[lv] = L
                            tpv[lv] = 0.0
                        elif touched:
                            go = True
                        else:
                            tpv[lv] = 0.0 if late else L
                    else:
                        tpv[lv] = 0.0
                if go:
                    pnl = (px - ent[lv]) * d * lots[lv] * contract
                    bal += pnl
                    conf = kl_conf_tol > 0 and kl_conf(KL, KLA, k, px, kl_conf_tol)
                    trades.append((lv, d, topen[lv], k, lots[lv], pnl, 7 if (conf and why == 6) else why, 0.0))
                    st[lv] = 0
                    if pnl < 0:
                        streak += 1
                    else:
                        streak = 0
                    if conf:
                        hold_bar = KLB[3, k]
                    if re_mode > 0:
                        lock_d = d; lock_lv = lv; lock_L = L
                        lock_i = li if breach_lvltf else max(0, tf - 2)
                        lock_bar = KLB[lock_i, k]
                    continue
            a = ATR[tf, k]
            if not (a > 0):
                continue
            if peak_entry:
                if k - 1 >= topen[lv]:                  # bar k-1 lies wholly after the entry
                    pkH[lv] = max(pkH[lv], h[k - 1]); pkL[lv] = min(pkL[lv], l[k - 1])
                pkH[lv] = max(pkH[lv], bid); pkL[lv] = min(pkL[lv], bid)
            elif d == 1:
                pkH[lv] = max(pkH[lv], runH[tf])
            else:
                pkL[lv] = min(pkL[lv], runL[tf])
            beA = 0.5 if lv >= 3 else 1.0
            if not be[lv]:
                if (d == 1 and bid >= ent[lv] + beA * a) or (d == -1 and ask <= ent[lv] - beA * a):
                    nsl = ent[lv] + d * 15 * pt
                    if (d == 1 and nsl > sl[lv] + pt and nsl < bid) or (d == -1 and nsl < sl[lv] - pt and nsl > ask):
                        sl[lv] = nsl; be[lv] = True
            armA = 0.5 if lv >= 3 else 2.0
            if arm_peak:
                armed = (d == 1 and pkH[lv] >= ent[lv] + armA * a) or (d == -1 and pkL[lv] <= ent[lv] - armA * a)
            else:
                armed = (d == 1 and bid >= ent[lv] + armA * a) or (d == -1 and ask <= ent[lv] - armA * a)
            if armed:
                nsl = pkH[lv] - a if d == 1 else pkL[lv] + a
                if d == 1 and nsl > sl[lv] + pt and nsl < bid and nsl - sl[lv] >= 0.3 * a:
                    sl[lv] = nsl
                if d == -1 and nsl < sl[lv] - pt and nsl > ask and sl[lv] - nsl >= 0.3 * a:
                    sl[lv] = nsl
        # ---- equity and the broker's stop-out (margin level 20%)
        fl = 0.0; used = 0.0
        for lv in range(NL):
            if st[lv] != 0:
                px = bid if st[lv] == 1 else ask
                fl += (px - ent[lv]) * st[lv] * lots[lv] * contract
                used += lots[lv] * contract * bid / lev
        for lv in range(NL):
            if rst[lv] != 0:
                fl += ((bid if rst[lv] == 1 else ask) - rent[lv]) * rst[lv] * rlots[lv] * contract
                used += rlots[lv] * contract * bid / lev
        eq = bal + fl
        if ruined < 0 and (eq <= 0 or (used > 0 and eq / used < 0.2)):
            ruined = k
            for lv in range(NL):
                if st[lv] != 0:
                    px = bid if st[lv] == 1 else ask
                    pnl = (px - ent[lv]) * st[lv] * lots[lv] * contract
                    bal += pnl
                    trades.append((lv, st[lv], topen[lv], k, lots[lv], pnl, 3, 0.0))
                    st[lv] = 0
            for lv in range(NL):
                if rst[lv] != 0:
                    pnl = ((bid if rst[lv] == 1 else ask) - rent[lv]) * rst[lv] * rlots[lv] * contract
                    bal += pnl
                    trades.append((5 + lv, rst[lv], rko[lv], k, rlots[lv], pnl, 3, 0.0))
                    rst[lv] = 0
            eqc[k - k0:] = bal
            break
        # ---- entries: largest aligned tier, H4 down
        top = -1; tdir = 0; tlots = 0.0; tcont = False
        if DAY[k] != day:
            day = DAY[k]; day_eq = eq
        wk = (DAY[k] + 3) // 7                         # weeks starting on Monday
        if wk != week:
            week = wk; week_eq = eq
        if eq > hwm:
            hwm = eq
        blocked = daily_loss > 0 and eq <= day_eq * (1.0 - daily_loss / 100.0)
        if weekly_loss > 0 and eq <= week_eq * (1.0 - weekly_loss / 100.0):
            blocked = True
        if DOW[k] == 4 and ((fri_stop >= 0 and TOD[k] >= fri_stop * 60) or (fri_flat >= 0 and TOD[k] >= fri_flat * 60)):
            blocked = True
        if q_from != q_to:
            if q_from < q_to:
                if TOD[k] >= q_from and TOD[k] < q_to:
                    blocked = True
            elif TOD[k] >= q_from or TOD[k] < q_to:
                blocked = True
        if streak_n > 0 and TMIN[k] < pause_until:
            blocked = True
        if max_spread > 0 and spread > max_spread:
            blocked = True
        rscale = dd_factor if (dd_at > 0 and eq <= hwm * (1.0 - dd_at / 100.0)) else 1.0
        hold = False
        if kl:                                          # §75 H4+D1 hold and the re-entry lock
            if hold_bar >= 0:
                if KLB[3, k] == hold_bar:
                    hold = True
                else:
                    hold_bar = -1
            if lock_d != 0:
                rel = False
                if re_mode == 1 or re_mode == 3:
                    for j in range(chain_base, lock_lv + 2):
                        if A[j, k] != lock_d:
                            rel = True; break
                if (re_mode == 2 or re_mode == 3) and KLB[lock_i, k] - 1 >= lock_bar and \
                        (KLC[lock_i, k] - lock_L) * lock_d > breach_buf * KLA[lock_i, k]:
                    rel = True
                if rel:
                    lock_d = 0
        rfired = False
        for lv in range(NL - 1, -1, -1):
            if blocked:
                break
            if st[lv] != 0:
                if one_pos:
                    break
                continue
            if lv == 0 and not m5tier:
                continue
            if lv < min_lv:                             # §80: the tier may not open
                continue
            tf = lv + 1
            d = np.int64(A[chain_base, k])
            okc = d != 0
            jtop = td_top if td_top > tf else tf
            if okc:
                for j in range(chain_base + 1, jtop + 1):
                    if A[j, k] != d:
                        okc = False; break
            if needR[lv] != 0:
                if okc and d == needR[lv]:
                    continue
                needR[lv] = 0
            if not okc:
                continue
            if cloud_mode != 1:
                if FAR[tf, k] != d:
                    continue
                if cloud_mode == 3 and NOW[tf, k] != d:
                    continue
                if lv == 0:
                    if not (NOW[0, k] == d and FAR[0, k] == d):
                        continue
                elif cloud_mode != 2:
                    if FAR[tf - 1, k] != d:
                        continue
                    if cloud_mode == 3 and NOW[tf - 1, k] != d:
                        continue
            h4 = A[5, k]
            if h4 != d:
                if lv > 2 or h4 != 0 or no_h1s:
                    continue
                if not (A[4, k] == d and FAR[4, k] == d):
                    continue
            if lv == 4 and A[6, k] != d and not no_d1:
                continue
            if d1_all and A[6, k] != d:
                continue
            if kl and rev and rst[lv] == 0 and lv >= rev_min_lv and lv <= rev_max_lv and ATR[tf, k] > 0 and eq > 0:
                ra = ATR[tf, k]
                pxa = ask if d == 1 else bid                # where the trend trade would have filled
                L, li, lq = kl_near(KL, k, max(tf - 1, kl_min_i), pxa, rev_tol * ra, rev_first, TN, rev_touch,
                                    l[k - 1], h[k - 1], KRH, KRL, RU)
                kj = KL[tf - 2, 1, k]
                if li >= 0 and kj > 0:
                    r = -d
                    rp = ask if r == 1 else bid
                    rs = (min(L, bid) - rev_stop * ra) if r == 1 else (max(L, ask) + rev_stop * ra)
                    sd = (rp - rs) * r
                    gain = (kj - rp) * r
                    mfit = np.floor(((eq - used) * 0.8 / (contract * rp / lev)) / lotstep + 1e-9) * lotstep
                    if sd > 0 and gain > 0 and gain >= rev_min_rr * sd and not (margin_skip and mfit < lotmin - 1e-9):
                        rt = 2 if eq >= 13000 else (1 if eq >= 7000 else 0)
                        # the same lot the trend trade would get: the tier's % against 2 x ATR (user, 2026-11-27)
                        lt = eq * risk[rt, lv] * rev_risk * rscale / 100.0 / (2.0 * ra * contract)
                        lt = max(lotmin, np.floor(lt / lotstep + 1e-9) * lotstep)
                        m1lot = contract * rp / lev
                        maxl = max(lotmin, np.floor(((eq - used) * 0.8 / m1lot) / lotstep + 1e-9) * lotstep)
                        if lt > maxl:
                            lt = maxl
                        rst[lv] = r; rlots[lv] = lt; rent[lv] = rp; rsl[lv] = rs; rtp[lv] = kj; rko[lv] = k
                        used += lt * contract * rp / lev
                        trades.append((5 + lv, r, k, -1, lt, 0.0, 9, eq))
                        FI[lv] = li; FQ[lv] = lq
                        rfired = True
                        continue                        # the smaller tiers may fade too; no trend trade
            if rfired:
                continue
            if kl:
                if hold:
                    break
                if lock_d == d and (re_scope == 1 or lv <= lock_lv):
                    continue
            if gate_on and (GATE[lv, k] & (1 if d == 1 else 2)) != 0:   # §86 HTF filter
                continue
            fcont = False
            if fl_on and KLA[3, k] > 0:                 # §78 flat-level guard
                a4 = KLA[3, k]
                fpx = ask if d == 1 else bid
                fblock = False
                for i in range(max(kl_min_i, 3), 7):
                    for q in range(4):
                        v = KL[i, q, k]
                        if not (v > 0) or not FL[i, q, k] or abs(fpx - v) > fl_zone * a4:
                            continue
                        allb = True; dec = False
                        for j in range(fl_nc):
                            cj = HC[j, k]
                            if not (cj > 0) or (cj - v) * d <= 0:
                                allb = False; break
                            if (cj - v) * d >= fl_brk * a4:
                                dec = True
                        if allb and dec:
                            fcont = True
                        else:
                            fblock = True
                if fblock:
                    continue
            a = ATR[tf, k]
            if not (a > 0 and eq > 0):
                top = lv; tdir = d; tlots = -1.0      # as before: picked, supersedes, opens nothing
                break
            dist = a * 2.0
            if cloud_size:
                cdist = (ask - CT[tf, k]) if d == 1 else (CB[tf, k] - bid)
                if cdist > dist:
                    dist = cdist
                dist = max(a * 2.0, min(dist, a * disaster_mult))
            rt = 2 if eq >= 13000 else (1 if eq >= 7000 else 0)
            lt = eq * risk[rt, lv] * rscale / 100.0 / (dist * contract)
            lt = np.floor(lt / lotstep + 1e-9) * lotstep
            if minlot_gate > 0 and risk[rt, lv] > 0 and lt < lotmin and lotmin * dist * contract / eq * 100.0 > minlot_gate:
                continue
            lt = max(lotmin, lt)
            if max_open_risk > 0:
                held = 0.0                              # loss at the stops of the tiers that stay open
                for j in range(lv + 1, NL):
                    if st[j] != 0:
                        pxj = bid if st[j] == 1 else ask
                        held += max(0.0, (pxj - sl[j]) * st[j]) * lots[j] * contract
                room = eq * max_open_risk / 100.0 - held
                maxl = np.floor(room / (a * disaster_mult * contract) / lotstep + 1e-9) * lotstep
                if maxl < lotmin:
                    continue
                if lt > maxl:
                    lt = maxl
            top = lv; tdir = d; tlots = lt; tcont = fcont
            break
        if rfired:
            if rev_once:                                # the faded lines are used up
                for lv in range(NL):
                    if FI[lv] >= 0:
                        RU[FI[lv], FQ[lv]] = True; RUV[FI[lv], FQ[lv]] = KL[FI[lv], FQ[lv], k]
                        FI[lv] = -1; FQ[lv] = -1
            rlo = -1
            for lv in range(NL):
                if rst[lv] != 0:
                    rlo = lv
                    break
            kj = KL[rlo - 1, 1, k]
            if kj > 0:
                for lv in range(NL):
                    if rst[lv] != 0:
                        rtp[lv] = kj
        if top >= 0:
            for lv in range(top):
                if st[lv] != 0:
                    px = bid if st[lv] == 1 else ask
                    pnl = (px - ent[lv]) * st[lv] * lots[lv] * contract
                    bal += pnl
                    trades.append((lv, st[lv], topen[lv], k, lots[lv], pnl, 2, 0.0))
                    st[lv] = 0
                    if pnl < 0:
                        streak += 1
                        if streak_n > 0 and streak >= streak_n:
                            pause_until = TMIN[k] + pause_min
                    else:
                        streak = 0
            fl = 0.0; used = 0.0
            for lv in range(NL):
                if st[lv] != 0:
                    px = bid if st[lv] == 1 else ask
                    fl += (px - ent[lv]) * st[lv] * lots[lv] * contract
                    used += lots[lv] * contract * bid / lev
            eq = bal + fl
            if margin_skip and tlots > 0 and eq > 0:    # §80: not even the minimum lot fits -> skip
                pr0 = ask if tdir == 1 else bid
                if np.floor(((eq - used) * 0.8 / (contract * pr0 / lev)) / lotstep + 1e-9) * lotstep < lotmin - 1e-9:
                    tlots = -1.0
            a = ATR[top + 1, k]
            if a > 0 and eq > 0 and tlots > 0:
                lt = tlots
                price = ask if tdir == 1 else bid
                m1lot = contract * price / lev
                maxl = np.floor(((eq - used) * 0.8 / m1lot) / lotstep + 1e-9) * lotstep
                maxl = max(lotmin, maxl)
                if lt > maxl:
                    lt = maxl
                st[top] = tdir; lots[top] = lt; ent[top] = price; topen[top] = k
                sl[top] = price - tdir * disaster_mult * a; dsl[top] = sl[top]
                tgt[top] = False
                if tcont and fl_stop > 0 and KLA[3, k] > 0:   # §78 tight stop
                    cap = fl_cap * KLA[3, k]
                    ts = price - tdir * cap
                    if fl_stop == 1 and M5K[k] > 0:
                        kk = M5K[k] - tdir * fl_buf * pt
                        dd = (price - kk) * tdir
                        if dd > 0 and dd < cap:
                            ts = kk
                    sl[top] = ts; tsl[top] = ts; tgt[top] = True
                tpv[top] = 0.0; kfl[top] = price + tdir * kl_floor * a; pend[top] = -1
                pkH[top] = price; pkL[top] = price; be[top] = False
                trades.append((top, tdir, k, -1, lt, 0.0, 9, eq))
        # ---- broker stops inside bar k
        for lv in range(NL):
            if st[lv] == 0:
                continue
            d = st[lv]
            why = 1 if (be[lv] or sl[lv] != dsl[lv]) else 4
            if tgt[lv] and not be[lv] and sl[lv] == tsl[lv]:
                why = 13
            if d == 1:
                if o[k] <= sl[lv] and not (topen[lv] == k):
                    px = o[k]
                elif l[k] <= sl[lv]:
                    px = sl[lv]
                elif kl and tpv[lv] > 0 and h[k] >= tpv[lv]:
                    px = tpv[lv]; why = 6
                else:
                    continue
            else:
                if o[k] + spread >= sl[lv] and not (topen[lv] == k):
                    px = o[k] + spread
                elif h[k] + spread >= sl[lv]:
                    px = sl[lv]
                elif kl and tpv[lv] > 0 and l[k] + spread <= tpv[lv]:
                    px = tpv[lv]; why = 6
                else:
                    continue
            pnl = (px - ent[lv]) * d * lots[lv] * contract
            bal += pnl
            if why == 6:
                L, li = kl_next(KL, k, max(lv - 0, kl_min_i), d, kfl[lv])   # the line the TP sat on
                if kl_conf_tol > 0 and kl_conf(KL, KLA, k, px, kl_conf_tol):
                    why = 7; hold_bar = KLB[3, k]
                if re_mode > 0:
                    lock_d = d; lock_lv = lv; lock_L = px
                    lock_i = li if (breach_lvltf and li >= 0) else max(0, lv - 1)
                    lock_bar = KLB[lock_i, k]
                tpv[lv] = 0.0
            trades.append((lv, d, topen[lv], k, lots[lv], pnl, why, 0.0))
            st[lv] = 0
            if pnl < 0:
                streak += 1
                if streak_n > 0 and streak >= streak_n:
                    pause_until = TMIN[k] + pause_min
            else:
                streak = 0
            if realign and why != 6 and why != 7:
                needR[lv] = d
        for lv in range(NL):                            # §75 reversals: broker stop first, then the TP
            if rst[lv] == 0 or rko[lv] == k:
                continue
            px = -1.0; why = 10
            if rst[lv] == 1:
                if o[k] <= rsl[lv]:
                    px = o[k]
                elif l[k] <= rsl[lv]:
                    px = rsl[lv]
                elif h[k] >= rtp[lv]:
                    px = rtp[lv]; why = 8
            else:
                if o[k] + spread >= rsl[lv]:
                    px = o[k] + spread
                elif h[k] + spread >= rsl[lv]:
                    px = rsl[lv]
                elif l[k] + spread <= rtp[lv]:
                    px = rtp[lv]; why = 8
            if px > 0:
                pnl = (px - rent[lv]) * rst[lv] * rlots[lv] * contract
                bal += pnl
                trades.append((5 + lv, rst[lv], rko[lv], k, rlots[lv], pnl, why, 0.0))
                rst[lv] = 0
        fl = 0.0
        for lv in range(NL):
            if rst[lv] != 0:
                fl += ((c[k] if rst[lv] == 1 else c[k] + spread) - rent[lv]) * rst[lv] * rlots[lv] * contract
        for lv in range(NL):
            if st[lv] != 0:
                px = c[k] if st[lv] == 1 else c[k] + spread
                fl += (px - ent[lv]) * st[lv] * lots[lv] * contract
        eqc[k - k0] = bal + fl
    return trades, eqc, ruined, bal


# ------------------------------------------------------------------ harness
class Sim:
    # Every switch and its "off" value. hhmm() turns 2330 into minutes of the day.
    OFF = dict(one_pos=False, cloud_size=False, peak_entry=False, arm_peak=False, realign=False, minlot_gate=0.0,
               daily_loss=0.0, weekly_loss=0.0, max_open_risk=0.0, fri_stop=-1, fri_flat=-1, q_from=0, q_to=0,
               streak_n=0, pause_min=0, dd_at=0.0, dd_factor=1.0, exit_max_spread=0.0, max_spread=0.60,
               roll_spread=0.0,
               kl=False, late_min=0, kl_min_i=0, kl_floor=1.0, kl_conf_tol=0.0, re_mode=0, re_scope=1,
               breach_lvltf=False, breach_buf=0.0, rev=False, rev_tol=0.25, rev_stop=1.0, rev_risk=1.0,
               rev_min_rr=0.0, rev_min_lv=1, rev_max_lv=3, rev_first=False, rev_touch=0, rev_once=False, rev_newline=1.0,
               fl=False, fl_bars=9, fl_tol=0.05, fl_zone=1.0, fl_nc=2, fl_brk=0.3, fl_stop=1, fl_cap=0.5, fl_buf=20,
               min_lv=0, chain_base=0, margin_skip=False, point=0.01, usd_base=False,
               conv_pair="", td_top=0, no_h1s=False, no_d1=False, cloud_mode=0, d1_all=False, gate=None)

    def __init__(self, pair="XAUUSD", spread=0.30, risk=RISK_LIVE, lev=1000.0, disaster=8.0, m5=False,
                 contract=1.0, lotmin=0.1, lotstep=0.01, **switches):
        self.df = load(pair)
        self.pair = pair
        self.P = build(self.df)
        ix = self.df.index
        self.day = (ix.values.astype("datetime64[D]").astype(np.int64))
        self.tod = (ix.hour * 60 + ix.minute).values.astype(np.int64)
        self.dow = ix.dayofweek.values.astype(np.int64)
        self.tmin = ix.values.astype("datetime64[m]").astype(np.int64)
        self.o, self.h, self.l, self.c = (self.df[x].values for x in "ohlc")
        bad = set(switches) - set(self.OFF)
        if bad:
            raise TypeError(f"unknown switch: {sorted(bad)}")
        self.cfg = dict(spread=spread, risk=np.asarray(risk, float), lev=lev, disaster=disaster, m5=m5,
                        contract=contract, lotmin=lotmin, lotstep=lotstep, **{**self.OFF, **switches})

    def spread_series(self, spread, roll_spread):
        """Constant spread, or (--roll-spread) a stress model: that spread from 23:55 to 01:15 server
        time, the daily break and the minutes either side of it. Made up, not XM's history."""
        spr = np.full(len(self.o), float(spread))
        if roll_spread > 0:
            spr[(self.tod >= 23 * 60 + 55) | (self.tod < 75)] = roll_spread
        return spr

    def klarrays(self, on):
        """§75 key-level arrays, built on first use; tiny placeholders while the switch is off."""
        if not on:
            return (np.zeros((7, 4, 1)), np.zeros((7, 1)), np.zeros((7, 1)), np.zeros((7, 1), np.int64),
                    np.zeros((7, 1), np.int64), np.zeros((7, 1)), np.zeros((7, 1)))
        if not hasattr(self, "_kl"):
            self._kl = keylevels(self.df, self.pair)
        return self._kl

    def flarrays(self, cf):
        """§78 flat-line arrays (built per flat-bar count / tolerance); placeholders while the switch is off."""
        if not cf["fl"]:
            return np.zeros((7, 4, 1), np.bool_), np.zeros((3, 1)), np.zeros(1)
        key = (int(cf["fl_bars"]), float(cf["fl_tol"]))
        if not hasattr(self, "_fl"):
            self._fl = {}
        if key not in self._fl:
            self._fl[key] = flatarrays(self.df, None, key[0], key[1], self.pair)
        return self._fl[key]

    def conv(self, cf):
        """USD per quote unit at each minute's open (§81/§82): usd_base -> 1 / own price; conv_pair (e.g.
        "USDJPY" for EURJPY) -> 1 / that pair's open, carried forward over its missing minutes."""
        if cf["usd_base"]:
            return 1.0 / self.o
        if cf["conv_pair"]:
            key = cf["conv_pair"]
            if getattr(self, "_conv_key", None) != key:
                q = load(key).o.reindex(self.df.index).ffill().bfill().values
                if key.startswith("USD"):
                    q = 1.0 / q
                self._conv, self._conv_key = q, key
            return self._conv
        return np.ones(len(self.o))

    def run(self, start, end, start_eq=100.0, **over):
        cf = {**self.cfg, **over}
        bad = set(over) - set(self.cfg)
        if bad:
            raise TypeError(f"unknown switch: {sorted(bad)}")
        t = self.df.index
        k0 = max(1, int(np.searchsorted(t, pd.Timestamp(start))))
        k1 = int(np.searchsorted(t, pd.Timestamp(end)))
        tr, eqc, ruined, bal = sim(self.o, self.h, self.l, self.c, *self.P, self.day, self.tod, self.dow, self.tmin,
                                   self.spread_series(cf["spread"], cf["roll_spread"]), k0, k1, float(start_eq),
                                   np.asarray(cf["risk"], float), cf["lev"], cf["disaster"], cf["m5"], cf["contract"],
                                   cf["lotmin"], cf["lotstep"], cf["one_pos"], cf["cloud_size"], cf["peak_entry"],
                                   cf["arm_peak"], cf["realign"], float(cf["minlot_gate"]), float(cf["daily_loss"]),
                                   float(cf["weekly_loss"]), float(cf["max_open_risk"]), int(cf["fri_stop"]),
                                   int(cf["fri_flat"]), int(cf["q_from"]), int(cf["q_to"]), int(cf["streak_n"]),
                                   int(cf["pause_min"]), float(cf["dd_at"]), float(cf["dd_factor"]),
                                   float(cf["exit_max_spread"]), float(cf["max_spread"]),
                                   bool(cf["kl"]), *self.klarrays(cf["kl"]), int(cf["late_min"]), int(cf["kl_min_i"]),
                                   float(cf["kl_floor"]), float(cf["kl_conf_tol"]), int(cf["re_mode"]),
                                   int(cf["re_scope"]), bool(cf["breach_lvltf"]), float(cf["breach_buf"]),
                                   bool(cf["rev"]), float(cf["rev_tol"]), float(cf["rev_stop"]), float(cf["rev_risk"]),
                                   float(cf["rev_min_rr"]), int(cf["rev_min_lv"]), int(cf["rev_max_lv"]),
                                   bool(cf["rev_first"]), int(cf["rev_touch"]),
                                   bool(cf["rev_once"]), float(cf["rev_newline"]),
                                   bool(cf["fl"]), *self.flarrays(cf), float(cf["fl_zone"]), int(cf["fl_nc"]),
                                   float(cf["fl_brk"]), int(cf["fl_stop"]), float(cf["fl_cap"]), float(cf["fl_buf"]),
                                   int(cf["min_lv"]), int(cf["chain_base"]), bool(cf["margin_skip"]),
                                   float(cf["point"]), self.conv(cf), int(cf["td_top"]), bool(cf["no_h1s"]),
                                   bool(cf["no_d1"]), int(cf["cloud_mode"]), bool(cf["d1_all"]),
                                   cf["gate"] is not None,
                                   np.zeros((5, 1), np.int8) if cf["gate"] is None else np.asarray(cf["gate"], np.int8))
        ent_eq = {(r[0], r[2]): r[7] for r in tr if r[6] == 9}
        T = pd.DataFrame([r[:7] for r in tr if r[6] != 9], columns=["lvl", "d", "ko", "kc", "lots", "pnl", "why"])
        T["tier"] = T.lvl.map(lambda v: TIER[v]); T["reason"] = T.why.map(REASON)
        T["open"] = t[T.ko.values]; T["close"] = t[T.kc.values]
        T["eq_in"] = [ent_eq.get((a, b), np.nan) for a, b in zip(T.lvl, T.ko)]
        m = (ruined - k0 + 1) if ruined >= 0 else len(eqc)
        eq = pd.Series(eqc[:m], index=t[k0:k0 + m])
        return T, eq, (t[ruined] if ruined >= 0 else None)


def pf(x):
    gp, gl = x[x > 0].sum(), -x[x < 0].sum()
    return gp / gl if gl else np.inf


def summary(T, eq, ruined, start_eq, label):
    dd = ((eq.cummax() - eq) / eq.cummax()).max() * 100
    print(f"{label}: net ${eq.iloc[-1] - start_eq:+,.0f} (end ${eq.iloc[-1]:,.0f}), PF {pf(T.pnl):.2f}, "
          f"{len(T)} trades, win {(T.pnl > 0).mean() * 100:.0f}%, max equity DD {dd:.1f}%"
          + (f", RUINED {ruined:%Y-%m-%d}" if ruined is not None else ""))
    for tier, g in T.groupby("tier"):
        print(f"    {tier:4s} n={len(g):4d} net ${g.pnl.sum():+10,.0f}  PF {pf(g.pnl):5.2f}  "
              + " ".join(f"{r}:{(g.reason == r).sum()}" for r in REASON.values() if (g.reason == r).any()))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["calibrate", "run", "roll"])
    ap.add_argument("--pair", default="XAUUSD")
    ap.add_argument("--from", dest="start", default="2023-04-15", help="run/roll: first start (server time)")
    ap.add_argument("--to", dest="end", default=None, help="run: end; roll: last day of data used")
    ap.add_argument("--start-eq", type=float, default=100.0)
    ap.add_argument("--months", type=int, default=12, help="roll: months each start runs")
    ap.add_argument("--step-days", type=int, default=7, help="roll: days between starts")
    ap.add_argument("--risk-scale", type=float, default=1.0, help="multiply every live risk band")
    ap.add_argument("--fixed-lot", action="store_true", help="every trade at the minimum lot (edge, no compounding)")
    ap.add_argument("--disaster", type=float, default=8.0, help="disaster stop, x ATR (live 8)")
    ap.add_argument("--m5", action="store_true", help="re-enable the M5 tier (off since 2026-09-23)")
    ap.add_argument("--spread", type=float, default=0.30, help="constant spread in price")
    ap.add_argument("--leverage", type=float, default=1000.0)
    ap.add_argument("--contract", type=float, default=1.0, help="oz per lot (XM Micro GOLDm# = 1)")
    ap.add_argument("--lot-min", type=float, default=0.1)
    ap.add_argument("--point", type=float, default=0.01, help="symbol point (gold 0.01, 5-digit forex 0.00001)")
    ap.add_argument("--max-spread", type=float, default=0.60, help="entry spread gate in price (InpMaxSpreadPoints x point)")
    ap.add_argument("--conv-pair", default="", help="quote-to-USD pair for a cross, e.g. USDJPY for EURJPY")
    ap.add_argument("--usd-base", action="store_true", help="USD is the base currency (USDCHF): P/L converted from the quote")
    g = ap.add_argument_group("review fixes (notes §73; all off = the live build)")
    g.add_argument("--one-pos", action="store_true", help="#1 a running tier blocks itself and every smaller tier")
    g.add_argument("--cloud-size", action="store_true", help="#2 size on max(2 ATR, distance to the tier cloud)")
    g.add_argument("--peak-entry", action="store_true", help="#3 chandelier peak from bars since entry only")
    g.add_argument("--arm-peak", action="store_true", help="#4 chandelier arms on the peak reached")
    g.add_argument("--realign", action="store_true", help="#5 re-align before re-entering after a broker-side stop")
    g.add_argument("--minlot-gate", type=float, default=0.0, help="#10 skip a tier whose min lot risks more than this %%")
    g.add_argument("--daily-loss", type=float, default=0.0, help="#12 no entries for the day after this %% loss")
    g.add_argument("--fixes", action="store_true", help="the EA's default-on fixes together: #1 #3 #4")
    g = ap.add_argument_group("revamp safety switches (notes §74; all off = the live build)")
    g.add_argument("--weekly-loss", type=float, default=0.0, help="no entries for the week after this %% loss")
    g.add_argument("--max-open-risk", type=float, default=0.0,
                   help="cap lots so the loss at every hard stop on the symbol stays within this %% of equity")
    g.add_argument("--fri-stop", type=int, default=-1, help="no new entries on Friday from this server hour")
    g.add_argument("--fri-flat", type=int, default=-1, help="close everything on Friday at this server hour")
    g.add_argument("--quiet", default="", help="no entries inside this server-time window, e.g. 2330-0130")
    g.add_argument("--loss-streak", type=int, default=0, help="pause entries once this many trades in a row lost")
    g.add_argument("--pause-hours", type=float, default=24.0, help="length of the loss-streak pause")
    g.add_argument("--dd-at", type=float, default=0.0, help="cut risk while equity is this %% below its high")
    g.add_argument("--dd-factor", type=float, default=0.5, help="risk multiplier while in that drawdown")
    g.add_argument("--exit-max-spread", type=float, default=0.0, help="§73 #6: kumo exit waits above this spread")
    g.add_argument("--roll-spread", type=float, default=0.0,
                   help="stress model: this spread from 23:55 to 01:15 server time")
    g.add_argument("--recommended", action="store_true", help="the §74 recommended set (see RECOMMENDED)")
    a = ap.parse_args()
    if a.fixes:
        a.one_pos = a.peak_entry = a.arm_peak = True
    hhmm = lambda v: int(v) // 100 * 60 + int(v) % 100
    qf, qt = (hhmm(x) for x in a.quiet.split("-")) if a.quiet else (0, 0)
    fx = dict(one_pos=a.one_pos, cloud_size=a.cloud_size, peak_entry=a.peak_entry, arm_peak=a.arm_peak,
              realign=a.realign, minlot_gate=a.minlot_gate, daily_loss=a.daily_loss, weekly_loss=a.weekly_loss,
              max_open_risk=a.max_open_risk, fri_stop=a.fri_stop, fri_flat=a.fri_flat, q_from=qf, q_to=qt,
              streak_n=a.loss_streak, pause_min=int(a.pause_hours * 60) if a.loss_streak else 0, dd_at=a.dd_at,
              dd_factor=a.dd_factor, exit_max_spread=a.exit_max_spread, roll_spread=a.roll_spread,
              point=a.point, usd_base=a.usd_base, conv_pair=a.conv_pair, max_spread=a.max_spread)
    if a.recommended:
        fx.update(RECOMMENDED)

    risk = np.zeros_like(RISK_LIVE) if a.fixed_lot else RISK_LIVE * a.risk_scale
    s = Sim(a.pair, a.spread, risk, a.leverage, a.disaster, a.m5, a.contract, a.lot_min, **fx)
    last = s.df.index[-1]
    end = pd.Timestamp(a.end) if a.end else last

    if a.mode == "calibrate":
        ref = {2024: "MT5: ruined 2024-08-02", 2025: "MT5: +$14,646, PF 2.03", 2026: "MT5: +$13,295, PF 1.52 (to 09-19)"}
        for y, e in ((2024, "2025-01-01"), (2025, "2026-01-01"), (2026, "2026-09-20")):
            T, eq, ru = s.run(f"{y}-01-01", e, 100.0)
            summary(T, eq, ru, 100.0, f"{y} from $100   [{ref[y]}]")
    elif a.mode == "run":
        T, eq, ru = s.run(a.start, end, a.start_eq)
        if a.fixed_lot:
            per_oz = T.pnl / T.lots
            print(f"{a.start} .. {end:%Y-%m-%d} at the minimum lot: PF {pf(per_oz):.2f}, {len(T)} trades")
            for tier, g in T.groupby("tier"):
                print(f"    {tier:4s} n={len(g):4d} PF {pf(g.pnl / g.lots):5.2f}  ${(g.pnl / g.lots).sum():+,.0f} per oz")
        else:
            summary(T, eq, ru, a.start_eq, f"{a.start} .. {end:%Y-%m-%d} from ${a.start_eq:,.0f}")
            ye = eq.groupby(eq.index.year).last()
            print("    year-ends: " + " ".join(f"{y}:${v:,.0f}" for y, v in ye.items()))
    else:
        starts = pd.date_range(a.start, end - pd.DateOffset(months=a.months), freq=f"{a.step_days}D")
        ends, dds, ruins = [], [], 0
        for st in starts:
            T, eq, ru = s.run(st, st + pd.DateOffset(months=a.months), a.start_eq)
            ends.append(eq.iloc[-1]); dds.append(((eq.cummax() - eq) / eq.cummax()).max()); ruins += ru is not None
        ends, dds = np.array(ends), np.array(dds)
        print(f"{len(starts)} starts every {a.step_days} days, {starts[0]:%Y-%m-%d} .. {starts[-1]:%Y-%m-%d}, "
              f"{a.months} months each, from ${a.start_eq:,.0f} (starts overlap; not independent)")
        print(f"  ruined {ruins / len(starts) * 100:.0f}% | below start {np.mean(ends < a.start_eq) * 100:.0f}% | "
              f"end 10/25/50/75/90%: " + " / ".join(f"${np.percentile(ends, q):,.0f}" for q in (10, 25, 50, 75, 90))
              + f" | median max DD {np.median(dds) * 100:.0f}%")


if __name__ == "__main__":
    main()
