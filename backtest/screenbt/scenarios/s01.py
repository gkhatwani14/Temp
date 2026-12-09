"""S01 Early-Stage Recovery.

Hard gates     G1 RSI14 printed below 30 within the last 30 sessions
               G2 40 <= RSI14 <= 55
               G3 close above the 20-day MA
Exclusions     X1 chase guard: close > 10 % above the 20-day MA, or > 20 % above the 30-session low
               X2 relapse guard: a new 20-session closing low within the last 5 sessions
               X3 carry-over: 30-session RSI low below 15 and fewer than 10 sessions since that low
               X4 existential news - not reproducible, not applied
Scorecard      SC1 higher low confirmed (2), SC2 20-day MA rising vs 5 sessions ago (1), SC3 up-day volume
               above down-day volume over 10 sessions (1), SC4 MACD cross up within 10 sessions (1),
               SC5 insider / 13F buying (1, no data -> 0)
Entry          "as identified": next open.  "as written": buy on a pullback to the higher of the 20-day MA
               and the confirmed higher low (day-limit order on the session after each passing day).
Exit           +12 % / -8 % / 126 sessions; variant: a close below the confirmed higher low sells next open
"""
from __future__ import annotations

import numpy as np

from .. import indicators as ind
from .base import Context, Signals

PIVOT_K = 2


def higher_low(low: np.ndarray, k: int = PIVOT_K):
    """Latest confirmed pivot low (k bars each side) as known at each t: its level, its session index and
    whether any later low has undercut it."""
    T, S = low.shape
    left = np.minimum.reduce([ind.shift(low, j) for j in range(1, k + 1)])
    right = np.minimum.reduce([ind.shift(low, -j) for j in range(1, k + 1)])
    with np.errstate(invalid="ignore"):
        piv = (low < left) & (low < right)                 # pivot at p, knowable at p + k
    hl = np.full((T, S), np.nan)
    hl_idx = np.full((T, S), -1, dtype=np.int32)
    intact = np.zeros((T, S), dtype=bool)
    cur = np.full(S, np.nan)
    cur_idx = np.full(S, -1, dtype=np.int32)
    mn = np.full(S, np.inf)
    for t in range(T):
        lt = low[t]
        mn = np.where(np.isfinite(lt), np.minimum(mn, lt), mn)
        if t >= k:
            new = piv[t - k]
            if new.any():
                cur = np.where(new, low[t - k], cur)
                cur_idx = np.where(new, t - k, cur_idx)
                after = np.nanmin(low[t - k + 1:t + 1], axis=0)
                mn = np.where(new, after, mn)
        hl[t] = cur
        hl_idx[t] = cur_idx
        intact[t] = mn > cur
    return hl, hl_idx, intact


def build(ctx: Context, pivot_k: int = PIVOT_K) -> Signals:
    p, f = ctx.panel, ctx.feat
    c, lo = p.close, p.low
    rsi = f.rsi14
    rsi64 = rsi.astype(np.float64)
    T, S = p.shape
    sma20 = f.sma(20)
    rsimin30 = ind.rolling_min(rsi64, 30)
    with np.errstate(invalid="ignore"):
        gate = (rsimin30 < 30) & (rsi >= 40) & (rsi <= 55) & (c > sma20)
        low30 = ind.rolling_min(lo, 30)
        x1 = (c > 1.10 * sma20) | (c > 1.20 * low30)
        x2 = f.any_last(f.newlow20, 5)
        off_r = ind.rolling_argmin_offset(rsi64, 30)
        x3 = (rsimin30 < 15) & (off_r < 10)
    excl = {"X1_chase": x1, "X2_relapse": x2, "X3_carryover": x3}

    # SC1: a confirmed, still intact pivot low after the 30-session (capitulation) low
    off_c = ind.rolling_argmin_offset(lo, 30)
    hl, hl_idx, intact = higher_low(lo, pivot_k)
    t_idx = np.arange(T)[:, None]
    with np.errstate(invalid="ignore"):
        c_idx = t_idx - off_c
        has_hl = (hl_idx > c_idx) & (hl > low30) & intact
    sc1 = np.where(has_hl, 2, 0).astype(np.int8)
    hl_level = np.where(has_hl, hl, np.nan)                 # double precision: compared with closes for equality-sensitive exits

    with np.errstate(invalid="ignore"):
        sc2 = (sma20 > ind.shift(sma20.astype(np.float64), 5)).astype(np.int8)
    vol = p.volume
    upv = ind.rolling_sum(np.where(f.up, vol, 0.0), 10, 10)
    upn = ind.rolling_sum(f.up.astype(np.float64), 10, 10)
    dnv = ind.rolling_sum(np.where(f.down, vol, 0.0), 10, 10)
    dnn = ind.rolling_sum(f.down.astype(np.float64), 10, 10)
    with np.errstate(invalid="ignore", divide="ignore"):
        sc3 = ((upn > 0) & ((dnn == 0) | (upv / upn > dnv / np.maximum(dnn, 1)))).astype(np.int8)
    hist = ind.macd_hist(c)
    with np.errstate(invalid="ignore"):
        xup = (hist > 0) & (ind.shift(hist, 1) <= 0)
    sc4 = f.any_last(xup, 10).astype(np.int8)
    return Signals(key="S01", gate=gate, excl=excl,
                   score={"SC1_higher_low": sc1, "SC2_ma20_rising": sc2, "SC3_updown_volume": sc3, "SC4_macd_cross": sc4},
                   extra={"hl_level": hl_level, "sma20": sma20, "rsimin30": rsimin30.astype(np.float32)}, tp=0.12, sl=0.08)
