"""Loaders for the raw downloaded files (primary = DoltHub `stocks`; cross-check = HF Yahoo-derived CSVs).

Every loader returns plain numpy/pandas objects aligned to one trading calendar. Nothing here adjusts
prices - see `master.py`.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

CAL_REFERENCE = ["AAPL", "XOM", "MSFT", "KO", "JNJ"]   # liquid names used to define the session calendar
PANEL_START = "2011-01-03"


def _read_yahoo_csv(path: Path) -> pd.DataFrame | None:
    try:
        y = pd.read_csv(path, usecols=["open", "high", "low", "close", "volume", "timestamp"])
    except Exception:
        return None
    if y.empty:
        return None
    y["date"] = pd.to_datetime(y["timestamp"], unit="s").dt.normalize()
    y = y.drop_duplicates("date", keep="last").set_index("date").sort_index()
    return y[["open", "high", "low", "close", "volume"]]


def yahoo_calendar(data_dir: Path) -> pd.DatetimeIndex:
    days: set = set()
    for s in CAL_REFERENCE:
        y = _read_yahoo_csv(data_dir / "hf_yahoo" / f"{s}.csv")
        if y is not None:
            days |= set(y.index)
    cal = pd.DatetimeIndex(sorted(days))
    return cal[cal >= PANEL_START]


def load_dolt_wide(data_dir: Path):
    """Primary source as wide float32 arrays [T, N]. Returns (dates, symbols, dict(open,high,low,close,volume))."""
    t = pq.read_table(data_dir / "dolt_stocks" / "ohlcv_full.parquet").to_pandas()
    t["date"] = pd.to_datetime(t["date"])
    # Session calendar = the cross-check source's calendar. The vendor feed also carries stale rows on
    # some market holidays, and its most recent sessions cannot be cross-checked - both are dropped.
    dates = yahoo_calendar(data_dir)
    # rows on non-session dates (stale holiday rows in the vendor feed) are dropped
    t = t[t["date"].isin(dates)]
    # rows without a positive close are unusable
    t = t[np.isfinite(t["close"]) & (t["close"] > 0)]
    sym_cat = pd.Categorical(t["act_symbol"])
    symbols = np.asarray(sym_cat.categories, dtype=object)
    di = dates.get_indexer(t["date"])
    si = sym_cat.codes
    out = {}
    for f in ["open", "high", "low", "close", "volume"]:
        a = np.full((len(dates), len(symbols)), np.nan, dtype=np.float32)
        a[di, si] = t[f].to_numpy(dtype=np.float32)
        out[f] = a
    for f in ["open", "high", "low"]:
        out[f][~(out[f] > 0)] = np.nan
    return dates, symbols, out


def load_yahoo_wide(data_dir: Path, dates: pd.DatetimeIndex, workers: int = 8):
    """Cross-check source as wide float32 arrays aligned to `dates`. Symbols use the primary source's
    convention (class shares `BRK.B`)."""
    files = sorted((data_dir / "hf_yahoo").glob("*.csv"))
    names = [f.stem.replace("-", ".") for f in files]

    def one(f):
        y = _read_yahoo_csv(f)
        if y is None:
            return None
        y = y.reindex(dates)
        return y.to_numpy(dtype=np.float32)

    with ThreadPoolExecutor(workers) as ex:
        arrs = list(ex.map(one, files))
    keep = [i for i, a in enumerate(arrs) if a is not None]
    out = {f: np.full((len(dates), len(keep)), np.nan, dtype=np.float32) for f in ["open", "high", "low", "close", "volume"]}
    for j, i in enumerate(keep):
        a = arrs[i]
        for k, f in enumerate(["open", "high", "low", "close", "volume"]):
            out[f][:, j] = a[:, k]
    bad = ~(out["close"] > 0)
    for f in out:
        out[f][bad] = np.nan
    for f in ["open", "high", "low"]:
        out[f][~(out[f] > 0)] = np.nan
    return np.asarray([names[i] for i in keep], dtype=object), out


def load_splits(data_dir: Path) -> pd.DataFrame:
    sp = pd.read_csv(data_dir / "dolt_stocks" / "split.csv", parse_dates=["ex_date"])
    sp["ratio"] = sp["to_factor"] / sp["for_factor"]
    sp = sp[np.isfinite(sp["ratio"]) & (sp["ratio"] > 0) & (sp["ratio"] != 1.0)]
    return sp[["act_symbol", "ex_date", "ratio"]].drop_duplicates()


def load_dividends(data_dir: Path, dates: pd.DatetimeIndex) -> pd.DataFrame:
    """Cash distributions per share (unadjusted), restricted to the panel period."""
    d = pd.read_csv(data_dir / "dolt_stocks" / "dividend.csv")
    d["ex_date"] = pd.to_datetime(d["ex_date"], errors="coerce")
    d = d[(d["ex_date"] >= dates[0]) & (d["ex_date"] <= dates[-1]) & np.isfinite(d["amount"]) & (d["amount"] > 0)]
    return d.groupby(["act_symbol", "ex_date"], as_index=False)["amount"].sum()


def load_symbol_master(data_dir: Path) -> pd.DataFrame:
    return pd.read_csv(data_dir / "dolt_stocks" / "symbol.csv", keep_default_na=False)


def load_vix(data_dir: Path) -> pd.Series:
    v = pd.read_csv(data_dir / "ref" / "vix_cboe.csv")
    v["DATE"] = pd.to_datetime(v["DATE"], format="%m/%d/%Y")
    return v.set_index("DATE")["CLOSE"].astype(float).sort_index()


def load_sp500_fred(data_dir: Path) -> pd.Series:
    s = pd.read_csv(data_dir / "ref" / "fred_sp500.csv")
    s.columns = ["date", "sp500"]
    s["date"] = pd.to_datetime(s["date"])
    s["sp500"] = pd.to_numeric(s["sp500"], errors="coerce")
    return s.dropna().set_index("date")["sp500"]
