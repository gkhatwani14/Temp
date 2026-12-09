"""Trade simulation.

Conventions (identical for every prompt and for the baseline):

* a signal is evaluated at the close of session t and the position is bought at the open of t+1;
* the bracket is fixed at entry: target = E*(1+tp), stop = E*(1-sl);
* on each later session, in this order: open at or below the stop -> sold at the open; open at or above
  the target -> sold at the open; low at or below the stop -> sold at the stop (also when the high of the
  same bar reaches the target: the stop is assumed to come first); high at or above the target -> sold at
  the target; the `horizon`-th session of the trade -> sold at its close;
* if the security stops trading while the position is open, it is sold at its last close;
* a round-trip cost is deducted from every trade.

`bracket_wide` evaluates the bracket for every stock and every possible signal day at once (used for the
universe baseline and for all default-exit results); `bracket_events` does the same for a list of events
and additionally supports delayed / limit entries and "invalidation" exits (a close below a level sells at
the next open).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .config import HORIZON_SESSIONS, ROUND_TRIP_COST
from .panel import Panel

STOP, TARGET, TIME, INVALID, ENDED = 1, 2, 3, 4, 5
TIE = 1e-12        # relative tolerance: a price equal to a level in decimal terms counts as a touch although E*(1+tp) is rounded in binary
REASONS = {0: "open", STOP: "stop", TARGET: "target", TIME: "time", INVALID: "invalidation", ENDED: "delisted"}


@dataclass
class WideResult:
    ret: np.ndarray        # float32 [T, S] net trade return for a signal at t (NaN: no entry possible / still open)
    reason: np.ndarray     # int8
    hold: np.ndarray       # int16 sessions held (1 = sold on the entry day)
    both: np.ndarray       # bool: stop and target inside the same bar (stop assumed first)
    gap: np.ndarray        # bool: exit filled at an opening gap beyond the level


def bracket_wide(p: Panel, tp: float, sl: float, horizon: int = HORIZON_SESSIONS,
                 cost: float = ROUND_TRIP_COST) -> WideResult:
    T, S = p.shape
    O, H, L, C = p.open, p.high, p.low, p.close
    ret = np.full((T, S), np.nan, dtype=np.float32)
    reason = np.zeros((T, S), dtype=np.int8)
    hold = np.zeros((T, S), dtype=np.int16)
    both = np.zeros((T, S), dtype=bool)
    gap = np.zeros((T, S), dtype=bool)
    n = T - 1                                           # signal rows 0 .. T-2 (entry bar t+1 exists)
    E = O[1:].copy()
    alive = p.real[1:] & np.isfinite(E) & (E > 0)
    E[~alive] = np.nan
    tgt = E * (1.0 + tp)
    stp = E * (1.0 - sl)
    tgt_at = tgt * (1.0 - TIE)                          # comparison levels (fills stay at tgt / stp)
    stp_at = stp * (1.0 + TIE)
    last_c = E.copy()
    for k in range(horizon):
        m = n - k                                       # signal rows whose k-th trade bar exists
        if m <= 0:
            break
        a = alive[:m]
        if not a.any():
            break
        o, h, l, c = O[1 + k:], H[1 + k:], L[1 + k:], C[1 + k:]
        e, tg, st = E[:m], tgt[:m], stp[:m]
        tg_at, st_at = tgt_at[:m], stp_at[:m]
        px = np.full((m, S), np.nan)
        rs = np.zeros((m, S), dtype=np.int8)
        ended = a & ~np.isfinite(c)
        px[ended] = last_c[:m][ended]
        rs[ended] = ENDED
        live = a & ~ended
        if k > 0:
            g_st = live & (o <= st_at)
            px[g_st] = o[g_st]
            rs[g_st] = STOP
            g_tg = live & ~g_st & (o >= tg_at)
            px[g_tg] = o[g_tg]
            rs[g_tg] = TARGET
            gap[:m][g_st | g_tg] = True
            live = live & ~g_st & ~g_tg
        hit_st = live & (l <= st_at)
        px[hit_st] = st[hit_st]
        rs[hit_st] = STOP
        both[:m][hit_st & (h >= tg_at)] = True
        hit_tg = live & ~hit_st & (h >= tg_at)
        px[hit_tg] = tg[hit_tg]
        rs[hit_tg] = TARGET
        live = live & ~hit_st & ~hit_tg
        if k == horizon - 1:
            px[live] = c[live]
            rs[live] = TIME
            live = np.zeros_like(live)
        done = rs > 0
        ret[:m][done] = (px[done] / e[done] - 1.0 - cost).astype(np.float32)
        reason[:m][done] = rs[done]
        hold[:m][done] = k + 1
        hold[:m][ended] = k                              # sold at the previous session's close
        alive[:m] = live
        lc = last_c[:m]
        np.copyto(lc, c, where=live)
    return WideResult(ret=ret, reason=reason, hold=hold, both=both, gap=gap)


def _close_carried(p: Panel) -> np.ndarray:
    """Close with the last value carried over missing rows (a position in a stock that stopped trading is
    valued at its last close, exactly as the bracket simulation sells it there)."""
    cc = getattr(p, "_close_carried", None)
    if cc is None:
        import pandas as pd
        cc = pd.DataFrame(p.close, copy=False).ffill().to_numpy()
        try:
            object.__setattr__(p, "_close_carried", cc)
        except Exception:                                   # pragma: no cover - a panel without attribute storage
            pass
    return cc


def forward_return(p: Panel, k: int) -> np.ndarray:
    """close[t+k] / open[t+1] - 1 for a signal at t (buy next open, hold through k sessions after the signal).
    If the stock stops trading inside the window the position is valued at its last close."""
    T, S = p.shape
    out = np.full((T, S), np.nan, dtype=np.float32)
    if k < 1 or k >= T:
        return out
    E = p.open[1:T - k + 1]
    ok = p.real[1:T - k + 1] & (E > 0)
    with np.errstate(invalid="ignore", divide="ignore"):
        r = _close_carried(p)[k:] / E - 1.0
    r = np.where(ok, r, np.nan)
    out[:T - k] = r.astype(np.float32)
    return out


@dataclass
class EventResult:
    ret: np.ndarray
    reason: np.ndarray
    hold: np.ndarray
    exit_idx: np.ndarray       # session on which the position was closed (-1 if never opened / still open)
    entry_idx: np.ndarray
    entry_px: np.ndarray
    both: np.ndarray
    mae: np.ndarray            # worst close-to-entry excursion while open (lows), as a return
    mfe: np.ndarray


def bracket_events(p: Panel, sec: np.ndarray, entry_idx: np.ndarray, tp, sl, horizon: int = HORIZON_SESSIONS,
                   cost: float = ROUND_TRIP_COST, entry_px: np.ndarray | None = None,
                   inv_level: np.ndarray | None = None, inv_wide: list[tuple[np.ndarray, np.ndarray]] | None = None,
                   inv_cond: np.ndarray | None = None, stop_first: bool = True, close_stop: bool = False) -> EventResult:
    """Bracket for explicit events.

    entry_idx   session of the entry (the fill is the open unless `entry_px` gives another price: a fill away
                from the open happened during the session, so only the stop is checked on that bar)
    tp, sl      scalars or per-event arrays
    inv_level   per-event price: a close below it sells at the next open (NaN = inactive)
    inv_cond    optional wide bool array [T, S]: the level rule only triggers on sessions where it is true
    inv_wide    list of (wide bool array [T, S], per-event bool): where the wide flag is true at the close
                of a session and the event's flag is set, sell at the next open
    stop_first  False = when stop and target fall in one bar, assume the target came first (sensitivity)
    close_stop  True = the stop triggers on a close at or below it and fills at the next open (sensitivity)
    """
    T, S = p.shape
    O, H, L, C = p.open, p.high, p.low, p.close
    n = len(sec)
    sec = np.asarray(sec, dtype=np.int64)
    e_idx = np.asarray(entry_idx, dtype=np.int64)
    tp = np.broadcast_to(np.asarray(tp, dtype=np.float64), (n,)).copy()
    sl = np.broadcast_to(np.asarray(sl, dtype=np.float64), (n,)).copy()
    inb = (e_idx >= 0) & (e_idx < T)
    ei = np.clip(e_idx, 0, T - 1)
    E = np.where(inb, O[ei, sec], np.nan) if entry_px is None else np.asarray(entry_px, dtype=np.float64).copy()
    alive = inb & np.isfinite(E) & (E > 0) & p.real[ei, sec]
    E = np.where(alive, E, np.nan)
    with np.errstate(invalid="ignore"):
        # a fill away from the open happened during the session: the high of that bar may predate it
        intraday_fill = np.zeros(n, dtype=bool) if entry_px is None else alive & (np.abs(E - O[ei, sec]) > TIE * np.abs(E))
    tgt, stp = E * (1 + tp), E * (1 - sl)
    tgt_at, stp_at = tgt * (1.0 - TIE), stp * (1.0 + TIE)
    ret = np.full(n, np.nan)
    reason = np.zeros(n, dtype=np.int8)
    hold = np.zeros(n, dtype=np.int16)
    exit_idx = np.full(n, -1, dtype=np.int64)
    both = np.zeros(n, dtype=bool)
    pending = np.zeros(n, dtype=bool)          # sell at the next open (invalidation or closing-basis stop)
    pend_reason = np.zeros(n, dtype=np.int8)
    last_c = E.copy()
    mae = np.zeros(n)
    mfe = np.zeros(n)
    lvl = None if inv_level is None else np.asarray(inv_level, dtype=np.float64)

    def close_out(mask, price, why, k):
        ret[mask] = price[mask] / E[mask] - 1.0 - cost
        reason[mask] = why if np.isscalar(why) else why[mask]
        hold[mask] = k + 1
        exit_idx[mask] = e_idx[mask] + k

    for k in range(horizon + 1):
        if not alive.any():
            break
        d = e_idx + k
        ins = d < T
        di = np.clip(d, 0, T - 1)
        o, h, l, c = O[di, sec], H[di, sec], L[di, sec], C[di, sec]
        out_of_panel = alive & ~ins                       # panel ended with the trade open: left open
        alive = alive & ins
        ended = alive & ~np.isfinite(c)
        if ended.any():
            ret[ended] = last_c[ended] / E[ended] - 1.0 - cost
            reason[ended] = ENDED
            hold[ended] = k
            exit_idx[ended] = d[ended] - 1
        live = alive & ~ended
        # scheduled sale at this open
        pe = live & pending
        if pe.any():
            close_out(pe, o, pend_reason, k)
            live = live & ~pe
        if k == horizon:                                   # only reached by sales scheduled on the last bar
            alive = live & False
            break
        first = (k == 0)
        if not close_stop:
            if not first:
                g_st = live & (o <= stp_at)
                close_out(g_st, o, STOP, k)
                live = live & ~g_st
                g_tg = live & (o >= tgt_at)
                close_out(g_tg, o, TARGET, k)
                live = live & ~g_tg
            hit_st = live & (l <= stp_at)
            hit_tg = live & (h >= tgt_at)
            if first:
                hit_tg = hit_tg & ~intraday_fill           # after an intraday fill only the stop is checked on that bar
            bt = hit_st & hit_tg
            both |= bt
            if stop_first:
                close_out(hit_st, stp, STOP, k)
                live = live & ~hit_st
                t_only = live & hit_tg
                close_out(t_only, tgt, TARGET, k)
                live = live & ~t_only
            else:
                close_out(hit_tg, tgt, TARGET, k)
                live = live & ~hit_tg
                s_only = live & hit_st
                close_out(s_only, stp, STOP, k)
                live = live & ~s_only
        else:
            if not first:
                g_tg = live & (o >= tgt_at)
                close_out(g_tg, o, TARGET, k)
                live = live & ~g_tg
            hit_tg = live & (h >= tgt_at)
            if first:
                hit_tg = hit_tg & ~intraday_fill
            close_out(hit_tg, tgt, TARGET, k)
            live = live & ~hit_tg
        with np.errstate(invalid="ignore"):
            mae = np.where(live, np.minimum(mae, l / E - 1.0), mae)
            mfe = np.where(live, np.maximum(mfe, h / E - 1.0), mfe)
        if k == horizon - 1:
            close_out(live, c, TIME, k)
            live = live & False
        else:
            sched = np.zeros(n, dtype=bool)
            why = np.zeros(n, dtype=np.int8)
            if close_stop:
                cs = live & (c <= stp_at)
                sched |= cs
                why[cs] = STOP
            if lvl is not None:
                iv = live & ~sched & (c < lvl)
                if inv_cond is not None:
                    iv = iv & inv_cond[di, sec]
                sched |= iv
                why[iv] = INVALID
            if inv_wide:
                for wide, flag in inv_wide:
                    iv = live & ~sched & flag & wide[di, sec]
                    sched |= iv
                    why[iv] = INVALID
            pending = sched
            pend_reason = why
        last_c = np.where(live, c, last_c)
        alive = live
    return EventResult(ret=ret, reason=reason, hold=hold, exit_idx=exit_idx, entry_idx=np.where(np.isfinite(E), e_idx, -1),
                       entry_px=E, both=both, mae=mae, mfe=mfe)


def deoverlap(sec: np.ndarray, t: np.ndarray, exit_idx: np.ndarray, valid: np.ndarray | None = None) -> np.ndarray:
    """One open position per stock: walking each stock's signals in time order, a signal is taken only if
    the previous taken trade was closed by the close of the signal day. Signals whose trade could not be
    opened are skipped. Returns a boolean mask over the events."""
    n = len(sec)
    order = np.lexsort((t, sec))
    take = np.zeros(n, dtype=bool)
    cur, free_from = -1, -1
    ok = np.ones(n, dtype=bool) if valid is None else valid
    for i in order:
        if sec[i] != cur:
            cur, free_from = sec[i], -1
        if not ok[i]:
            continue
        if t[i] >= free_from:
            take[i] = True
            free_from = exit_idx[i] if exit_idx[i] >= 0 else np.iinfo(np.int64).max
    return take
