"""S03 Momentum Breakout.

Hard gates     G1 a breakout within the last 10 sessions: a close above the prior 52-week high (leg A), or a
                  close above the top of a base lasting 8 weeks or more and no deeper than 35 % (leg B)
               G2 volume on the breakout day >= 1.5x its 90-day average
               G3 the latest close is still above the breakout pivot
Exclusions     X1 RSI14 > 80
               X2 close more than 10 % above the pivot
               X3 late-stage base (4th or later base "since the trend began") - the prompt defines neither a
                  base count nor the start of a trend; computed as a tag with a stated proxy, not applied
               X4 existential news - not reproducible, not applied
Scorecard      SC1 60 <= RSI14 <= 75, SC2 breakout volume >= 2x, SC3 base depth <= 25 %, SC4 FY1 consensus EPS
               above its level 90 days ago (needs estimates), SC5 relative-strength line at a 52-week high with
               or before price, SC6 close within 5 % of the pivot (1 point each)
Reference breakout when several qualify inside the window: the earliest; leg B before leg A on that day.
A "base" (leg B) starts at a swing high (a high above the highs of the 40 sessions before it) and ends with
the first close above the highest high since that swing high.
Entry          "as identified": next open for every passer.  "as written": only inside the buy zone (close
               within 5 % above the pivot), one trade per breakout.
Exit           +15 % / -10 % / 126 sessions; "as written": a close under the pivot with volume above its 90-day
               average sells at the next open.
"""
from __future__ import annotations

import numpy as np
from numba import njit

from .. import indicators as ind
from .base import Context, Signals

WINDOW = 10
BASE_MIN = 40
MAX_DEPTH = 0.35


@njit(cache=True)
def _leg_b_column(high, low, close, base_min, max_depth):
    T = len(close)
    brk = np.zeros(T, dtype=np.bool_)
    piv = np.full(T, np.nan)
    blen = np.full(T, np.nan)
    depth = np.full(T, np.nan)
    count = np.zeros(T, dtype=np.int16)          # base count after day d under proxy P1
    st_idx = np.empty(T, dtype=np.int64)
    st_max = np.empty(T, dtype=np.float64)
    st_min = np.empty(T, dtype=np.float64)
    n = 0
    cnt = 0
    pk = np.nan
    last = -1
    for d in range(T):
        c = close[d]
        if not np.isfinite(c):
            continue
        hi, lw = high[d], low[d]
        # 1) breakout test against the state at the previous close
        start_d = -1
        if n > 0:
            a, b, pos = 0, n - 1, -1
            while a <= b:
                mid = (a + b) // 2
                if st_idx[mid] <= d - base_min:
                    pos = mid
                    a = mid + 1
                else:
                    b = mid - 1
            if pos >= 0:
                pv = st_max[pos]
                dp = 1.0 - st_min[pos] / pv
                piv[d] = pv
                blen[d] = d - st_idx[pos]
                depth[d] = dp
                if c > pv and dp <= max_depth:
                    brk[d] = True
                    start_d = st_idx[pos]
        # base count (tag): reset after a fall deeper than any admissible base
        if not np.isfinite(pk):
            pk = hi
        if hi > pk:
            pk = hi
        if lw < (1.0 - max_depth) * pk:
            cnt = 0
            pk = hi
            last = -1
        if brk[d] and (last < 0 or start_d > last):
            cnt += 1
            last = d
        count[d] = cnt
        # 2) a close above a base's high ends that base
        while n > 0 and c > st_max[n - 1]:
            n -= 1
        # 3) extend the open bases with today's bar
        for i in range(n):
            if hi > st_max[i]:
                st_max[i] = hi
            if lw < st_min[i]:
                st_min[i] = lw
        # 4) today is a swing high -> a new base may start here
        if d >= base_min:
            is_anchor = True
            for j in range(d - base_min, d):
                if not (high[j] < hi):
                    is_anchor = False
                    break
            if is_anchor:
                st_idx[n] = d
                st_max[n] = hi
                st_min[n] = lw
                n += 1
    return brk, piv, blen, depth, count


def leg_b(high, low, close, base_min: int = BASE_MIN, max_depth: float = MAX_DEPTH):
    T, S = close.shape
    brk = np.zeros((T, S), dtype=bool)
    piv = np.full((T, S), np.nan)
    blen = np.full((T, S), np.nan)
    depth = np.full((T, S), np.nan)
    count = np.zeros((T, S), dtype=np.int16)
    for s in range(S):
        b, pv, bl, dp, ct = _leg_b_column(np.ascontiguousarray(high[:, s]), np.ascontiguousarray(low[:, s]),
                                          np.ascontiguousarray(close[:, s]), base_min, max_depth)
        brk[:, s], piv[:, s], blen[:, s], depth[:, s], count[:, s] = b, pv, bl, dp, ct
    return brk, piv, blen, depth, count


def _since_true(x: np.ndarray) -> np.ndarray:
    T, S = x.shape
    out = np.full((T, S), 10 ** 6, dtype=np.int32)
    cur = np.full(S, 10 ** 6, dtype=np.int64)
    for t in range(T):
        cur = np.where(x[t], 0, cur + 1)
        out[t] = np.minimum(cur, 10 ** 6)
    return out


def build(ctx: Context, leg_b_mode: str = "base", reference: str = "earliest", vol_mult: float = 1.5) -> Signals:
    """leg_b_mode: 'base' (default, swing-high base), 'window' (close above the highest high of the prior 40
    sessions, depth measured over those sessions), 'none' (52-week-high leg only).
    reference: 'earliest' or 'latest' qualifying breakout day inside the window."""
    p, f = ctx.panel, ctx.feat
    c, hi, lo, vol = p.close, p.high, p.low, p.volume
    rsi = f.rsi14
    T, S = p.shape
    hh252 = f.hh252
    with np.errstate(invalid="ignore", divide="ignore"):
        vr = (vol / f.avgvol90).astype(np.float32)
        # ---- leg A: close above the prior 52-week (intraday) high
        brk_a = c > hh252
        len_a = ind.shift(ind.rolling_argmax_offset(hi, 252), 1) + 1.0          # sessions since the high day
    cmin = np.nan_to_num(lo, nan=np.inf)
    # lowest low from the day of the 52-week high to d-1: computed only where needed (breakout days)
    depth_a = np.full((T, S), np.nan, dtype=np.float32)
    rows, cols_ = np.nonzero(brk_a & np.isfinite(len_a))
    ln = len_a[rows, cols_].astype(np.int64)
    for L in np.unique(ln):
        sel = ln == L
        r, cc = rows[sel], cols_[sel]
        # min low over r-L .. r-1
        m = np.full(len(r), np.inf)
        for j in range(1, int(L) + 1):
            m = np.minimum(m, cmin[r - j, cc])
        depth_a[r, cc] = (1.0 - m / hh252[r, cc]).astype(np.float32)
    # ---- leg B
    if leg_b_mode == "base":
        brk_b, piv_b, len_b, depth_b, bcount = leg_b(hi, lo, c)
    elif leg_b_mode == "window":
        piv_b = ind.prior_max(hi, BASE_MIN)
        low_b = ind.prior_min(lo, BASE_MIN)
        with np.errstate(invalid="ignore", divide="ignore"):
            depth_b = 1.0 - low_b / piv_b
            brk_b = (c > piv_b) & (depth_b <= MAX_DEPTH)
        len_b = np.full((T, S), float(BASE_MIN))
        bcount = np.zeros((T, S), dtype=np.int16)
    else:
        brk_b = np.zeros((T, S), dtype=bool)
        piv_b = np.full((T, S), np.nan)
        len_b = np.full((T, S), np.nan)
        depth_b = np.full((T, S), np.nan)
        bcount = np.zeros((T, S), dtype=np.int16)

    any_brk = brk_a | brk_b
    since_brk = _since_true(any_brk)
    prev_gap = ind.shift(since_brk.astype(np.float64), 1) + 1.0                 # sessions back to the previous breakout day
    mk = ctx.mkt_close[:, None]
    with np.errstate(invalid="ignore", divide="ignore"):
        rs = c / mk
        rsnh = rs > ind.prior_max(rs, 252)
    since_rsnh = _since_true(rsnh).astype(np.float64)

    # ---- reference breakout inside the window
    ref = {k: np.full((T, S), np.nan, dtype=np.float32) for k in ("off", "len", "depth", "vr", "leg", "gap", "rsnh_since", "bcount", "is_nh")}
    ref["pivot"] = np.full((T, S), np.nan)                 # double precision: a close equal to the pivot is not below it
    order = range(0, WINDOW) if reference == "earliest" else range(WINDOW - 1, -1, -1)   # later writes win
    vol_ok = vr >= vol_mult
    for j in order:
        for leg, (brk, piv, ln_, dp) in (("A", (brk_a, hh252, len_a, depth_a)), ("B", (brk_b, piv_b, len_b, depth_b))):
            ev = ind.shift((brk & vol_ok).astype(np.float64), j) > 0
            pv = ind.shift(np.asarray(piv, dtype=np.float64), j)
            with np.errstate(invalid="ignore"):
                q = ev & (c > pv)
            if not q.any():
                continue
            ref["off"][q] = j
            ref["pivot"][q] = pv[q]
            ref["len"][q] = ind.shift(np.asarray(ln_, dtype=np.float64), j)[q]
            ref["depth"][q] = ind.shift(np.asarray(dp, dtype=np.float64), j)[q]
            ref["vr"][q] = ind.shift(vr.astype(np.float64), j)[q]
            ref["leg"][q] = 0.0 if leg == "A" else 1.0
            ref["gap"][q] = ind.shift(prev_gap, j)[q]
            ref["rsnh_since"][q] = ind.shift(since_rsnh, j)[q]
            ref["bcount"][q] = ind.shift(bcount.astype(np.float64), j)[q]
            ref["is_nh"][q] = ind.shift(brk_a.astype(np.float64), j)[q]       # the reference day closed at a new 52-week high
    gate = np.isfinite(ref["off"])
    with np.errstate(invalid="ignore", divide="ignore"):
        ext = (c / ref["pivot"] - 1.0).astype(np.float32)
        excl = {"X1_rsi_gt80": rsi > 80, "X2_extended": ext > 0.10}
        sc1 = ((rsi >= 60) & (rsi <= 75)).astype(np.int8)
        sc2 = (ref["vr"] >= 2.0).astype(np.int8)
        sc3 = (ref["depth"] <= 0.25).astype(np.int8)
        sc5 = (ref["rsnh_since"] <= ref["len"] - 1).astype(np.int8)
        sc6 = (ext <= 0.05).astype(np.int8)
        fail_day = vol > f.avgvol90                        # volume condition of the exit rule
    score = {"SC1_rsi_60_75": sc1, "SC2_volume_2x": sc2, "SC3_tight_base": sc3, "SC5_rs_new_high": sc5, "SC6_buy_zone": sc6}
    if ctx.fund is not None and "rev13w" in ctx.fund:
        with np.errstate(invalid="ignore"):
            score["SC4_est_revision"] = (np.asarray(ctx.fund["rev13w"]) > 0).astype(np.int8)
    t_idx = np.arange(T, dtype=np.float32)[:, None]
    return Signals(key="S03", gate=gate, excl=excl, score=score,
                   extra={"pivot": ref["pivot"], "ext": ext, "brk_idx": t_idx - ref["off"], "base_len": ref["len"],
                          "base_depth": ref["depth"], "leg_b": ref["leg"], "prev_brk_gap": ref["gap"],
                          "base_count": ref["bcount"], "late_stage": ref["bcount"] >= 4, "buy_zone": ext <= 0.05,
                          "vol_above_avg": fail_day, "vr": ref["vr"], "ref_new_high": ref["is_nh"] > 0}, tp=0.15, sl=0.10)
