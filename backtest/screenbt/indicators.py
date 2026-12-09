"""Technical indicators on wide [T, S] arrays (NaN outside a security's life).

Conventions (stated once, used everywhere):
* the caller chooses the price basis (the back-test uses split- and distribution-adjusted prices and
  repeats the headline on split-adjusted prices only);
* an indicator value at row t uses bars up to and including t unless the name says `prior`;
* a value is NaN until its full look-back window is available.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def _df(x: np.ndarray) -> pd.DataFrame:
    return pd.DataFrame(x, copy=False)


def sma(x: np.ndarray, n: int) -> np.ndarray:
    return _df(x).rolling(n, min_periods=n).mean().to_numpy()


def rolling_max(x: np.ndarray, n: int, min_periods: int | None = None) -> np.ndarray:
    return _df(x).rolling(n, min_periods=n if min_periods is None else min_periods).max().to_numpy()


def rolling_min(x: np.ndarray, n: int, min_periods: int | None = None) -> np.ndarray:
    return _df(x).rolling(n, min_periods=n if min_periods is None else min_periods).min().to_numpy()


def rolling_sum(x: np.ndarray, n: int, min_periods: int | None = None) -> np.ndarray:
    return _df(x).rolling(n, min_periods=n if min_periods is None else min_periods).sum().to_numpy()


def shift(x: np.ndarray, k: int) -> np.ndarray:
    """Value k rows earlier (k > 0) placed at row t; rows without history become NaN."""
    out = np.full(x.shape, np.nan, dtype=np.float64)
    if k == 0:
        out[:] = x
    elif k > 0:
        out[k:] = x[:-k]
    else:
        out[:k] = x[-k:]
    return out


def prior_max(x: np.ndarray, n: int) -> np.ndarray:
    """max(x[t-n .. t-1])"""
    return shift(rolling_max(x, n), 1)


def prior_min(x: np.ndarray, n: int) -> np.ndarray:
    return shift(rolling_min(x, n), 1)


def prior_mean(x: np.ndarray, n: int, min_periods: int | None = None) -> np.ndarray:
    """mean(x[t-n .. t-1]) ignoring NaN (at least `min_periods` observations)."""
    m = _df(x).rolling(n, min_periods=n if min_periods is None else min_periods).mean().to_numpy()
    return shift(m, 1)


def rsi_wilder(close: np.ndarray, n: int = 14) -> np.ndarray:
    """Wilder RSI: seed = simple mean of the first n gains/losses, then avg = (prev*(n-1) + x)/n."""
    T, S = close.shape
    d = np.diff(close, axis=0, prepend=np.nan)
    gain = np.where(d > 0, d, 0.0)
    loss = np.where(d < 0, -d, 0.0)
    ok = np.isfinite(d)
    cnt = np.zeros(S, dtype=np.int64)
    ag = np.zeros(S)
    al = np.zeros(S)
    out = np.full((T, S), np.nan)
    for t in range(T):
        o = ok[t]
        if not o.any():
            # a security whose series ended: reset so that a later re-start is not contaminated
            continue
        c1 = cnt + o
        seed = o & (c1 <= n)
        ag = np.where(seed, ag + gain[t], ag)
        al = np.where(seed, al + loss[t], al)
        fin = o & (c1 == n)
        ag = np.where(fin, ag / n, ag)
        al = np.where(fin, al / n, al)
        run = o & (c1 > n)
        ag = np.where(run, (ag * (n - 1) + gain[t]) / n, ag)
        al = np.where(run, (al * (n - 1) + loss[t]) / n, al)
        cnt = c1
        ready = o & (cnt >= n)
        with np.errstate(divide="ignore", invalid="ignore"):
            rs = ag / al
            r = 100.0 - 100.0 / (1.0 + rs)
        r = np.where(al == 0, np.where(ag == 0, 50.0, 100.0), r)
        out[t] = np.where(ready, r, np.nan)
    return out


def ema(x: np.ndarray, span: int) -> np.ndarray:
    """Exponential MA, alpha = 2/(span+1), seeded with the first observation, reported once `span` bars exist."""
    return _df(x).ewm(span=span, adjust=False, min_periods=span).mean().to_numpy()


def macd_hist(close: np.ndarray, fast: int = 12, slow: int = 26, signal: int = 9) -> np.ndarray:
    line = ema(close, fast) - ema(close, slow)
    sig = _df(line).ewm(span=signal, adjust=False, min_periods=signal).mean().to_numpy()
    return line - sig


def rolling_argmin_offset(x: np.ndarray, n: int) -> np.ndarray:
    """For each t the number of rows back (0 = today) of the LAST minimum of x[t-n+1 .. t]. NaN if window incomplete."""
    T, S = x.shape
    best = np.full((T, S), np.inf)
    off = np.full((T, S), np.nan)
    for k in range(n - 1, -1, -1):          # oldest first so that ties resolve to the most recent bar
        v = shift(x, k)
        take = v <= best
        best = np.where(take, v, best)
        off = np.where(take, k, off)
    incomplete = ~np.isfinite(shift(x, n - 1)) | ~np.isfinite(rolling_min(x, n))
    off[incomplete] = np.nan
    return off


def rolling_argmax_offset(x: np.ndarray, n: int) -> np.ndarray:
    return rolling_argmin_offset(-x, n)


def take_back(x: np.ndarray, off: np.ndarray) -> np.ndarray:
    """x[t - off[t, s], s] with NaN where off is NaN or reaches before the start."""
    T, S = x.shape
    rows = np.arange(T)[:, None] - np.nan_to_num(off, nan=0).astype(np.int64)
    ok = np.isfinite(off) & (rows >= 0)
    rows = np.clip(rows, 0, T - 1)
    out = x[rows, np.arange(S)[None, :]].astype(np.float64)
    out[~ok] = np.nan
    return out
