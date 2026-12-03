#!/usr/bin/env python3
"""Download Binance spot BTCUSDT M1 bars for the BTC VPS EA backtest (notes §79).

HistData carries no crypto, so the BTC study uses Binance's public archive
(data.binance.vision): one zip of 1-minute klines per month. Each month is
cached in data/raw/; all months are joined into data/<OUT>.pkl in the same
shape download.py writes (columns t, o, h, l, c), except that t is UTC.
vpssim.load() recognises a crypto pair (CRYPTO) and converts from UTC,
keeping the weekend bars.

BTCUSDT on Binance is not a broker's BTCUSD CFD: prices are within a few
dollars, but the CFD's spread, swaps and weekend quotes differ.

Usage:
    python3 utilities/vps-sim/download_binance.py                          # 2022-06 .. last month -> BTCUSD
    python3 utilities/vps-sim/download_binance.py --from 2017-09 --out BTCUSD-long   # MN1 cloud history (§75)
"""
import argparse
import io
import os
import zipfile

import pandas as pd
import requests

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
RAW = os.path.join(DATA, "raw")
URL = "https://data.binance.vision/data/spot/monthly/klines/{s}/1m/{s}-1m-{y}-{m:02d}.zip"


def month(session, sym, y, m):
    r = session.get(URL.format(s=sym, y=y, m=m), timeout=120)
    r.raise_for_status()
    z = zipfile.ZipFile(io.BytesIO(r.content))
    df = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=[0, 1, 2, 3, 4], names=["ts", "o", "h", "l", "c"])
    unit = "us" if df.ts.iloc[0] > 1e14 else "ms"            # Binance switched to microseconds in 2025
    df["t"] = pd.to_datetime(df.ts, unit=unit)
    return df[["t", "o", "h", "l", "c"]]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--symbol", default="BTCUSDT")
    ap.add_argument("--from", dest="start", default="2022-06")
    ap.add_argument("--to", dest="end", default=None, help="last month (default: last complete month)")
    ap.add_argument("--out", default="BTCUSD")
    a = ap.parse_args()
    os.makedirs(RAW, exist_ok=True)
    end = pd.Period(a.end, "M") if a.end else pd.Timestamp.utcnow().to_period("M") - 1
    s = requests.Session()
    files = []
    for p in pd.period_range(a.start, end, freq="M"):
        f = os.path.join(RAW, f"{a.symbol}_{p.year}_{p.month:02d}.pkl")
        if not os.path.exists(f):
            try:
                df = month(s, a.symbol, p.year, p.month)
                df.to_pickle(f)
                print(f"{a.symbol} {p}: {len(df):,} bars", flush=True)
            except Exception as e:
                print(f"{a.symbol} {p}: not available ({type(e).__name__})", flush=True)
                continue
        files.append(f)
    df = pd.concat([pd.read_pickle(f) for f in files]).drop_duplicates("t").sort_values("t").reset_index(drop=True)
    out = os.path.join(DATA, f"{a.out}.pkl")
    df.to_pickle(out)
    print(f"wrote {out}: {len(df):,} bars, {df.t.iloc[0]} .. {df.t.iloc[-1]} (UTC)")


if __name__ == "__main__":
    main()
