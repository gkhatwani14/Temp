"""Summary statistics and clustered inference for trade tables."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .sim import ENDED, INVALID, STOP, TARGET, TIME

BLOCK_MONTHS = 6          # trades run up to six months, so whole half-year blocks of signal months are resampled
N_BOOT = 4000
MIN_DIFF_TRADES = 30      # a difference between two groups gets a range and a p only with at least this many
MIN_DIFF_MONTHS = 5       # trades and signal months in each group: below that the resampling is not meaningful


def trade_stats(ret: np.ndarray, reason: np.ndarray | None = None, hold: np.ndarray | None = None) -> dict:
    r = np.asarray(ret, dtype=np.float64)
    ok = np.isfinite(r)
    r = r[ok]
    n = len(r)
    if n == 0:
        return {"n": 0}
    out = {"n": n, "mean": r.mean(), "median": float(np.median(r)), "win": float((r > 0).mean()),
           "std": float(r.std(ddof=1)) if n > 1 else np.nan,
           "profit_factor": float(r[r > 0].sum() / -r[r < 0].sum()) if (r < 0).any() else np.inf}
    if reason is not None:
        rs = np.asarray(reason)[ok]
        tg, sp = rs == TARGET, rs == STOP
        out.update({"target": float(tg.mean()), "stop": float(sp.mean()),
                    "time": float((rs == TIME).mean()), "invalid": float((rs == INVALID).mean()),
                    "delisted": float((rs == ENDED).mean()),
                    # realised average result of the trades that ended at the target / at the stop / otherwise
                    "avg_target": float(r[tg].mean()) if tg.any() else np.nan,
                    "avg_stop": float(r[sp].mean()) if sp.any() else np.nan,
                    "avg_other": float(r[~tg & ~sp].mean()) if (~tg & ~sp).any() else np.nan})
    if hold is not None:
        out["hold"] = float(np.asarray(hold)[ok].mean())
    return out


def _month_sums(values: np.ndarray, month: np.ndarray, n_months: int, weights: np.ndarray | None = None):
    ok = np.isfinite(values)
    if weights is None:
        s = np.bincount(month[ok], weights=values[ok], minlength=n_months).astype(np.float64)
        c = np.bincount(month[ok], minlength=n_months).astype(np.float64)
        return s, c
    w = np.asarray(weights, dtype=np.float64)
    ok &= np.isfinite(w)
    s = np.bincount(month[ok], weights=(values * w)[ok], minlength=n_months).astype(np.float64)
    c = np.bincount(month[ok], weights=w[ok], minlength=n_months).astype(np.float64)
    return s, c


def _block_index(n_months: int, block: int, n_boot: int, rng: np.random.Generator) -> np.ndarray:
    nb = int(np.ceil(n_months / block))
    starts = rng.integers(0, n_months, size=(n_boot, nb))
    idx = (starts[:, :, None] + np.arange(block)[None, None, :]) % n_months
    return idx.reshape(n_boot, -1)[:, :n_months]


def boot_mean(values, month, n_months: int, block: int = BLOCK_MONTHS, n_boot: int = N_BOOT, seed: int = 11,
              weights=None) -> dict:
    """(Weighted) mean of `values` with a circular block bootstrap over calendar months of the signal date.

    All trades of a month move together and months are drawn in runs of `block`, so cross-sectional
    dependence and the overlap of holding periods are both respected. `p_le0` is the bootstrap share of
    resampled means at or below zero (one-sided); `se` is the standard deviation of the resampled means."""
    values = np.asarray(values, dtype=np.float64)
    month = np.asarray(month, dtype=np.int64)
    s, c = _month_sums(values, month, n_months, weights)
    n = float(c.sum())
    if n == 0:
        return {"n": 0, "mean": np.nan, "lo": np.nan, "hi": np.nan, "p_le0": np.nan, "months": 0, "se": np.nan}
    rng = np.random.default_rng(seed)
    idx = _block_index(n_months, block, n_boot, rng)
    bs, bc = s[idx].sum(axis=1), c[idx].sum(axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        m = np.where(bc > 0, bs / bc, np.nan)
    m = m[np.isfinite(m)]
    return {"n": int(np.isfinite(values).sum()), "mean": s.sum() / n, "lo": float(np.percentile(m, 2.5)), "hi": float(np.percentile(m, 97.5)),
            "p_le0": float((m <= 0).mean()), "months": int((c > 0).sum()), "se": float(m.std(ddof=1))}


def boot_diff(values_a, month_a, values_b, month_b, n_months: int, block: int = BLOCK_MONTHS, n_boot: int = N_BOOT,
              seed: int = 11) -> dict:
    """mean(A) - mean(B) under the same month resampling for both groups. With fewer than MIN_DIFF_TRADES
    trades or MIN_DIFF_MONTHS signal months in either group only the difference itself is returned."""
    sa, ca = _month_sums(np.asarray(values_a, dtype=np.float64), np.asarray(month_a, dtype=np.int64), n_months)
    sb, cb = _month_sums(np.asarray(values_b, dtype=np.float64), np.asarray(month_b, dtype=np.int64), n_months)
    if ca.sum() == 0 or cb.sum() == 0:
        return {"diff": np.nan, "lo": np.nan, "hi": np.nan, "p_le0": np.nan}
    if min(ca.sum(), cb.sum()) < MIN_DIFF_TRADES or min((ca > 0).sum(), (cb > 0).sum()) < MIN_DIFF_MONTHS:
        return {"diff": sa.sum() / ca.sum() - sb.sum() / cb.sum(), "lo": np.nan, "hi": np.nan, "p_le0": np.nan}
    rng = np.random.default_rng(seed)
    idx = _block_index(n_months, block, n_boot, rng)
    a = sa[idx].sum(axis=1) / np.maximum(ca[idx].sum(axis=1), 1)
    b = sb[idx].sum(axis=1) / np.maximum(cb[idx].sum(axis=1), 1)
    ok = (ca[idx].sum(axis=1) > 0) & (cb[idx].sum(axis=1) > 0)
    d = (a - b)[ok]
    return {"diff": sa.sum() / ca.sum() - sb.sum() / cb.sum(), "lo": float(np.percentile(d, 2.5)),
            "hi": float(np.percentile(d, 97.5)), "p_le0": float((d <= 0).mean())}


def month_index(dates: pd.DatetimeIndex) -> tuple[np.ndarray, int]:
    """Consecutive month number of every session and the number of months."""
    m = (dates.year - dates.year[0]) * 12 + (dates.month - dates.month[0])
    return np.asarray(m, dtype=np.int64), int(m.max()) + 1
