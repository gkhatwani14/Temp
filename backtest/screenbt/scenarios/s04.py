"""S04 Earnings-Surprise Drift.

Hard gates     G1 latest quarterly report within the last 10 sessions
               G2 EPS surprise > +5 % vs consensus AND guidance raised. Company guidance is not available
                  historically; the prompt's own substitute is used for every stock: FY1 consensus EPS raised
                  by >= 3 % since the report (on each signal day, the latest snapshot dated on or after the
                  reaction day that is already visible, against the last one before the announcement, so the
                  gate can only pass once a post-report snapshot exists)
               G3 report-day gap >= +3 % (open vs prior close)
               G4 gap held: every close since the report above the pre-report close and the report-day low
Exclusions     X1 low-quality beat (one-offs) - not reproducible, not applied
               X2 exhausted reaction: close more than 20 % above the pre-report close
               X3 existential news - not reproducible, not applied
Scorecard      revenue beat (1), >= 3 analysts raised FY1 (no data -> 0), Zacks Rank 1 (1), report-day volume
               >= 2x the 90-day average (1), second consecutive EPS beat (1), the reported quarter's operating
               margin above the same quarter a year earlier (1)
Entry          "as identified": next open after a passing day.  "as written": after a 2-3 day consolidation
               above the report-day low, i.e. not before the second session after the reaction day.
Exit           +12 % / -8 % / 126 sessions; "as written": a close below the report-day low or the pre-report
               close sells at the next open.
The earnings calendar starts in 2020-01, so this scenario is tested from 2020 on.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .base import Context, Signals

WINDOW = 10
MIN_SURPRISE = 0.05
MIN_FY1_RAISE = 0.03
MIN_GAP = 0.03
MAX_RUN = 0.20


def build(ctx: Context, min_surprise: float = MIN_SURPRISE, min_fy1: float = MIN_FY1_RAISE, min_gap: float = MIN_GAP,
          revision_hindsight: bool = False) -> Signals:
    """revision_hindsight=True (sensitivity only): the FY1-revision test uses the latest consensus snapshot visible
    by the ninth session after the reaction day and treats it as known from the reaction day on. It stands in for a
    user who reads the raised guidance in the release itself, and it is an upper bound because it borrows up to
    nine sessions of the analysts' reaction. By default the test uses, on each signal day, the latest snapshot
    dated on or after the reaction day that is already visible, so a stock that fails on the first post-report
    snapshot can pass on a later one within the window."""
    p, f = ctx.panel, ctx.feat
    T, S = p.shape
    ev = ctx.events
    if ev is None:
        raise ValueError("S04 needs the earnings-event table")
    ev = ev[(ev["sec"] >= 0) & (ev["r_idx"] >= 1) & (ev["r_idx"] < T)].sort_values(["sec", "r_idx"])
    sec = ev["sec"].to_numpy(dtype=np.int64)
    r = ev["r_idx"].to_numpy(dtype=np.int64)
    known = ev["known_idx"].to_numpy(dtype=np.int64)
    pre_close = p.close[r - 1, sec]
    r_open, r_low, r_vol = p.open[r, sec], p.low[r, sec], p.volume[r, sec]
    with np.errstate(invalid="ignore", divide="ignore"):
        gap = r_open / pre_close - 1.0
        vol_x = r_vol / f.avgvol90[r, sec]
    floor = np.maximum(pre_close, r_low)                    # a close below either level rejects the beat
    surprise = ev["surprise"].to_numpy(dtype=np.float64)
    # second consecutive beat: the quarter before, from the surprise history; where that has no such quarter,
    # the previous announcement in the calendar
    prev_gap = ev["prev_gap_days"].to_numpy(dtype=np.float64)
    prev_cal = (ev["prev_surprise_abs"].to_numpy(dtype=np.float64) > 0) & (prev_gap < 135)
    if "prev_q_surprise_abs" in ev:
        prev_q = ev["prev_q_surprise_abs"].to_numpy(dtype=np.float64)
        prev_ok = np.where(np.isfinite(prev_q), prev_q > 0, prev_cal)
    else:
        prev_ok = prev_cal

    def blank(dtype=np.float32, fill=np.nan):
        return np.full((T, S), fill, dtype=dtype)

    w = {k: blank() for k in ("k", "surprise", "gap", "fy1rev", "vol_x", "rev_beat", "opm_up", "second_beat", "r_idx", "event_id")}
    w["floor"], w["pre_close"] = blank(np.float64), blank(np.float64)     # price levels compared with closes
    held_w = np.zeros((T, S), dtype=bool)
    known_w = np.zeros((T, S), dtype=bool)
    run_min = np.full(len(ev), np.inf)
    alive = np.ones(len(ev), dtype=bool)
    for k in range(WINDOW):
        t = r + k
        ok = t < T
        tt = np.minimum(t, T - 1)
        c = p.close[tt, sec]
        alive &= ok & np.isfinite(c)
        run_min = np.where(alive, np.minimum(run_min, c), run_min)
        m = alive
        ti, si = tt[m], sec[m]
        w["k"][ti, si] = k
        w["surprise"][ti, si] = surprise[m]
        w["gap"][ti, si] = gap[m]
        w["fy1rev"][ti, si] = ev[f"fy1rev_{WINDOW - 1 if revision_hindsight else k}"].to_numpy(dtype=np.float64)[m]
        w["floor"][ti, si] = floor[m]
        w["pre_close"][ti, si] = pre_close[m]
        w["vol_x"][ti, si] = vol_x[m]
        w["rev_beat"][ti, si] = ev["rev_beat"].to_numpy(dtype=np.float64)[m]
        w["opm_up"][ti, si] = ev["opm_up"].to_numpy(dtype=np.float64)[m]
        w["second_beat"][ti, si] = prev_ok[m].astype(np.float64)
        w["r_idx"][ti, si] = r[m]
        w["event_id"][ti, si] = ev["event_id"].to_numpy(dtype=np.float64)[m]
        held_w[ti, si] = run_min[m] > floor[m]
        known_w[ti, si] = (tt[m] >= known[m]) | revision_hindsight
    with np.errstate(invalid="ignore"):
        in_win = np.isfinite(w["k"]) & known_w
        g_surprise = w["surprise"] > min_surprise
        g_fy1 = w["fy1rev"] >= min_fy1
        g_gap = w["gap"] >= min_gap
        gate = in_win & g_surprise & g_fy1 & g_gap & held_w
        x2 = p.close > (1.0 + MAX_RUN) * w["pre_close"]
        score = {"SC1_revenue_beat": (w["rev_beat"] > 0).astype(np.int8),
                 "SC4_report_volume_2x": (w["vol_x"] >= 2.0).astype(np.int8),
                 "SC5_second_beat": (w["second_beat"] > 0).astype(np.int8),
                 "SC6_op_margin_up": (w["opm_up"] > 0).astype(np.int8)}
        if ctx.fund is not None and "zrank" in ctx.fund:
            score["SC3_zacks_rank1"] = (np.asarray(ctx.fund["zrank"]) == 1).astype(np.int8)
    return Signals(key="S04", gate=gate, excl={"X2_exhausted": x2}, score=score,
                   extra={"k": w["k"], "surprise": w["surprise"], "gap": w["gap"], "fy1rev": w["fy1rev"], "floor": w["floor"],
                          "r_idx": w["r_idx"], "event_id": w["event_id"], "in_window": in_win, "g_surprise": g_surprise,
                          "g_fy1": g_fy1, "g_gap": g_gap, "g_held": held_w, "vol_x": w["vol_x"]}, tp=0.12, sl=0.08)
