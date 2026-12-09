"""S02 Pullback in an Uptrend.

Hard gates     G1 close > 200-day MA, and 50-day MA > 200-day MA
               G2 35 <= RSI14 <= 50
               G3 close 3-10 % below the 50-day MA
Exclusions     X1 distribution guard: a down day on >= 1.5x its 90-day average volume inside the pullback
               X2 trend-break guard: a close below the 200-day MA within the last 10 sessions
               X3 depth guard: more than 20 % below the 52-week high
               X4 existential news - not reproducible, not applied
Scorecard      SC1 pullback volume below the 90-day average (1), SC2 no close below the 100-day MA in the
               last 5 sessions (2), SC3 6-month relative strength vs the index > 1 (1), SC4 200-day MA above
               its level 20 sessions ago (1), SC5 turn signal: RSI above its value 3 sessions ago, or a close
               in the upper third of the day's range with volume above its 90-day average (1)
"The pullback" is never defined in the prompt. Reading A (default): the sessions after the 52-week high (the
anchor the depth guard uses). Reading B: the current unbroken run of closes below the 50-day MA.
Reading D: the sessions after the highest high of the last 50 sessions.
Entry          "as identified": next open.  "as written": only on a day with the turn signal.
Exit           +12 % / -8 % / 126 sessions; "as written": a close below the 200-day MA, or below the 100-day
               MA when that was the named support at the signal, sells at the next open.
"""
from __future__ import annotations

import numpy as np

from .. import indicators as ind
from .base import Context, Signals


def _since_true(x: np.ndarray) -> np.ndarray:
    """Sessions since x was last true (0 = today); a large number when never."""
    T, S = x.shape
    out = np.full((T, S), 10 ** 6, dtype=np.int32)
    cur = np.full(S, 10 ** 6, dtype=np.int64)
    for t in range(T):
        cur = np.where(x[t], 0, cur + 1)
        out[t] = np.minimum(cur, 10 ** 6)
    return out


def pullback_length(ctx: Context, reading: str = "A") -> np.ndarray:
    """Number of sessions in the pullback window ending at t (PB = t-len+1 .. t); NaN if undefined."""
    p, f = ctx.panel, ctx.feat

    def calc():
        if reading == "A":
            return ind.shift(ind.rolling_argmax_offset(p.high, 252), 1) + 1.0
        if reading == "D":
            return ind.shift(ind.rolling_argmax_offset(p.high, 50), 1) + 1.0
        if reading == "B":
            with np.errstate(invalid="ignore"):
                above = ~(p.close < f.sma(50))
            return _since_true(above).astype(np.float64)
        raise ValueError(reading)

    return f._get(f"pb_len_{reading}", calc)


def build(ctx: Context, reading: str = "A") -> Signals:
    p, f = ctx.panel, ctx.feat
    c = p.close
    rsi = f.rsi14
    T, S = p.shape
    sma50, sma100, sma200 = f.sma(50), f.sma(100), f.sma(200)
    with np.errstate(invalid="ignore", divide="ignore"):
        gap50 = c / sma50 - 1.0
        gate = (c > sma200) & (sma50 > sma200) & (rsi >= 35) & (rsi <= 50) & (gap50 >= -0.10) & (gap50 <= -0.03)
        heavy = p.volume >= 1.5 * f.avgvol90
        below200 = c < sma200
        below100 = c < sma100
    ln = pullback_length(ctx, reading)
    dh_since = _since_true(f.down & heavy)
    with np.errstate(invalid="ignore"):
        x1 = dh_since <= (ln - 1)                           # the last heavy down day lies inside PB
        x2 = f.any_last(below200, 10)
        x3 = (1.0 - c / f.hh252) > 0.20
    excl = {"X1_distribution": x1, "X2_trend_break": x2, "X3_depth": x3}

    vol0 = np.nan_to_num(p.volume, nan=0.0)
    cs = np.cumsum(vol0, axis=0)
    cn = np.cumsum(np.isfinite(p.volume), axis=0)
    t_idx = np.arange(T)[:, None]
    start = t_idx - np.nan_to_num(ln, nan=0.0).astype(np.int64)      # index of the peak day (excluded)
    ok = np.isfinite(ln) & (start >= 0)
    st = np.clip(start, 0, T - 1)
    cols = np.arange(S)[None, :]
    with np.errstate(invalid="ignore", divide="ignore"):
        pbvol = (cs - cs[st, cols]) / np.maximum(cn - cn[st, cols], 1)
        sc1 = (ok & (pbvol < f.avgvol90)).astype(np.int8)
        sc2 = np.where(~f.any_last(below100, 5) & np.isfinite(sma100), 2, 0).astype(np.int8)
        mk = ctx.mkt_close
        rs6 = (c / ind.shift(c, 126)) / (mk / np.r_[np.full(126, np.nan), mk[:-126]])[:, None]
        sc3 = (rs6 > 1.0).astype(np.int8)
        sc4 = (sma200 > ind.shift(sma200.astype(np.float64), 20)).astype(np.int8)
        hook = rsi > ind.shift(rsi.astype(np.float64), 3)
        rng = p.high - p.low
        rev = (rng > 0) & ((c - p.low) / rng >= 2.0 / 3.0) & (p.volume > f.avgvol90)
        turn = hook | rev
        sup100 = c >= sma100
    return Signals(key="S02", gate=gate, excl=excl,
                   score={"SC1_light_volume": sc1, "SC2_support_100dma": sc2, "SC3_rel_strength": sc3,
                          "SC4_ma200_rising": sc4, "SC5_turn": turn.astype(np.int8)},
                   extra={"turn": turn, "sup100": sup100, "below200": below200, "below100": below100,
                          "rs6": rs6.astype(np.float32), "pb_len": ln.astype(np.float32),
                          "dist100": (c / sma100 - 1.0).astype(np.float32)}, tp=0.12, sl=0.08)
