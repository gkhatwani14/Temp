"""S00 Deep-Oversold / Capitulation-Reversal (the prompt the user already trusts; used as the control).

Hard gate      RSI14 < 30
Exclusions     X1 "falling knife": RSI14 < 15
               X2 "fence": close more than 25 % below its 50-day MA, unless the systemic-panic switch is on
                  (index more than 10 % below its own 50-day MA); then the name stays and loses 2 points
               X3 existential news - not reproducible, not applied
Scorecard      RSI band (2/1/0), bullish RSI divergence (1), price stabilisation (1), capitulation-volume
               exhaustion (1), 13F accumulation (1, no data -> 0); panic-and-fence penalty -2 (floor 0)
Entry          "as identified": next open.  "as written": wait until 5 sessions pass without a new
               20-session closing low (looked for up to 20 sessions after the signal), then next open.
Exit           +12 % / -8 % / 126 sessions
"""
from __future__ import annotations

import numpy as np

from .. import indicators as ind
from .base import Context, Signals

STAB_WAIT = 20


def stabilised(ctx: Context) -> np.ndarray:
    """No new 20-session closing low on any of the 5 sessions ending at t."""
    f = ctx.feat
    return f._get("stab5", lambda: ~f.any_last(f.newlow20, 5) & np.isfinite(f.sma(20)))


def build(ctx: Context) -> Signals:
    p, f = ctx.panel, ctx.feat
    c = p.close
    rsi = f.rsi14
    T, S = p.shape
    gate = rsi < 30
    panic = ctx.regime["panic"].to_numpy()[:, None]
    with np.errstate(invalid="ignore"):
        fence = c < 0.75 * f.sma(50)
    excl = {"X1_rsi_lt15": rsi < 15, "X2_fence": fence & ~panic}

    sc1 = np.where((rsi >= 20) & (rsi <= 25), 2, np.where((rsi > 25) & (rsi < 30), 1, 0)).astype(np.int8)

    # SC2 bullish divergence inside the 20-session window: the price low comes after the RSI low,
    # at a lower close and a higher RSI
    off_p = ind.rolling_argmin_offset(c, 20)
    off_r = ind.rolling_argmin_offset(rsi.astype(np.float64), 20)
    min_c = ind.rolling_min(c, 20)
    min_r = ind.rolling_min(rsi.astype(np.float64), 20)
    c_at_r = ind.take_back(c, off_r)
    r_at_p = ind.take_back(rsi.astype(np.float64), off_p)
    with np.errstate(invalid="ignore"):
        sc2 = ((off_r > off_p) & (min_c < c_at_r) & (r_at_p > min_r)).astype(np.int8)
    del off_r, min_c, min_r, c_at_r, r_at_p, off_p

    sc3 = stabilised(ctx).astype(np.int8)

    # SC4 capitulation volume: the heaviest down day of the last 20 sessions traded >= 2x its 90-day
    # average, lies at least 5 sessions back, and down-day volume has contracted since
    vol = p.volume
    dv = np.where(f.down & np.isfinite(vol), vol, -1.0)  # -1 marks "not a down day" (volume is never negative)
    dv[~np.isfinite(c)] = np.nan                         # outside the security's life; a no-trade day stays -1
    off_d = ind.rolling_argmax_offset(dv, 20)
    vmax = ind.rolling_max(dv, 20)
    av_at_d = ind.take_back(f.avgvol90.astype(np.float64), off_d)
    with np.errstate(invalid="ignore"):
        c1 = (vmax > 0) & (vmax >= 2.0 * av_at_d)
        c2 = off_d >= 5
    o = np.nan_to_num(off_d, nan=0.0)
    k = np.zeros((T, S), dtype=np.int16)                 # down days after the flush day
    for j in range(18, -1, -1):
        k += (ind.shift(f.down.astype(np.float64), j) > 0) & (j < o)
    h = k // 2
    cnt = np.zeros((T, S), dtype=np.int16)
    first_sum = np.zeros((T, S))
    last_sum = np.zeros((T, S))
    for j in range(18, -1, -1):                          # chronological order
        is_dn = (ind.shift(f.down.astype(np.float64), j) > 0) & (j < o)
        cnt += is_dn
        v = np.nan_to_num(ind.shift(vol, j), nan=0.0)
        first_sum += np.where(is_dn & (cnt <= h), v, 0.0)
        last_sum += np.where(is_dn & (cnt > k - h), v, 0.0)
    c3 = (k <= 1) | (last_sum < first_sum)
    sc4 = (c1 & c2 & c3).astype(np.int8)

    pen = np.where(panic & fence, 2, 0).astype(np.int8)
    stab = stabilised(ctx)
    # first session c >= t (within STAB_WAIT) on which the stabilisation test holds -> entry next open
    wait = np.full((T, S), np.nan, dtype=np.float32)
    for j in range(STAB_WAIT, -1, -1):
        ahead = np.zeros((T, S), dtype=bool)
        if j == 0:
            ahead = stab
        else:
            ahead[:-j] = stab[j:]
        wait[ahead] = j
    return Signals(key="S00", gate=gate, excl=excl,
                   score={"SC1_rsi_band": sc1, "SC2_divergence": sc2, "SC3_stabilised": sc3, "SC4_capitulation_vol": sc4},
                   penalty=pen, extra={"stab_wait": wait, "fence": fence}, tp=0.12, sl=0.08)
