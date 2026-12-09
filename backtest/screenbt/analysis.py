"""Results tables from the event tables written by `screenbt.run`.

    python -m screenbt.analysis RUN_DIR OUT_DIR

Vocabulary used in every table

signal      a stock-day that is inside the strict universe, passes the scenario's hard gates and is not
            removed by an exclusion
trade       signals are walked in time order with at most one open position per stock ("de-overlapped"):
            a signal opens a trade only if the previous trade in that stock has been closed
arm         A = "as identified": bought at the next open, default bracket only
            B = "as written": the prompt's own entry discipline and invalidation exit
            (Be / Bx = only the entry rule / only the exit rule)
group       the market regime of the signal day: PRIMARY = the regime(s) the prompt names as its own
            (S04: any regime, inside earnings season). Sessions on which the vendor's close was a
            repaired intraday snapshot carry no signals.
baseline    for each signal day, the mean result of the *same* bracket applied to every stock of the strict
            universe bought at the same open ("what a random liquid large-cap bought that day did")
excess      trade return minus the baseline of its signal day
CI / p      circular block bootstrap over calendar months of the signal date (6-month blocks, 4,000 draws);
            p is the one-sided share of resampled means at or below zero
day_ / mo_  the same quantity with equal weight per signal day / per signal month instead of per trade
cap_        the excess with every signal month counting for at most 100 trades
mde         the smallest true excess whose 95 % range would have cleared zero with 80 % power (2.80 bootstrap
            standard errors)
breakeven   the target-hit rate at which this trade set would have returned zero, with its realised exit mix:
            target - mean / (average result of target exits - average result of stop exits)
sel_ / exit_  for an arm with an early ("invalidation") exit: the excess of the same entries under the plain
            bracket (selection), and the trade's result minus the result of the same entry under the plain
            bracket (what the exit rule added per trade)
"""
from __future__ import annotations

import sys
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

from . import stats as st
from .config import OUTCOME_CAP
from .market import PRIMARY, SEASON_ONLY, SECONDARY
from .sim import ENDED, STOP, TARGET

MAIN_START = "2018-03-01"            # rank / estimate snapshots and audited share counts from here on
EXT_START = "2014-01-02"             # extended window (no delisted names before 2018: survivor-biased)
S04_START = "2020-02-01"             # earnings calendar
CLEAN_START = "2019-10-01"           # names that were delisted later enter the universe from 2019-02-27 and are
                                     # fully represented from about here (see METHODOLOGY)
MDE_FACTOR = 1.960 + 0.842           # smallest true mean whose 95 % range clears zero with 80 % power, in standard errors
N_TOP1_DRAWS = 200                   # random same-day sets drawn for the best-1 % comparison of the forward table
COOL_DOWN = 5                        # sensitivity: sessions without a new position in a stock after a stop
MONTH_CAP = 100                      # capped weighting: a signal month counts for at most this many trades
RECENT_MONTHS = 18                   # "what a recent user has seen"
N_RANDOM = 20                        # random rankings averaged in the top-N emulation
TAIL = 148                           # last sessions of the panel cannot host a complete trade (1 + 126 + 21 waiting)
REGIMES = ("R1", "R2", "R3", "R4")
NAMES = {"S00": "Deep-Oversold (control)", "S01": "Early-Stage Recovery", "S02": "Pullback in an Uptrend",
         "S03": "Momentum Breakout", "S04": "Earnings-Surprise Drift"}
TAG = {"S00": "12_8", "S01": "12_8", "S02": "12_8", "S03": "15_10", "S04": "12_8"}
TP = {"12_8": 0.12, "15_10": 0.15}
PEG_CAP = {"S00": 1.5, "S01": 1.5, "S02": 1.75, "S03": 2.0, "S04": 2.0}
# ranking weights of each prompt (percent); "upside" (analyst targets) cannot be reproduced and is dropped
WEIGHTS = {"S00": {"tech": 25, "upside": 20, "quality": 20, "valuation": 15, "sentiment": 10, "catalyst": 10},
           "S01": {"tech": 20, "quality": 25, "upside": 20, "valuation": 15, "sentiment": 10, "catalyst": 10},
           "S02": {"tech": 20, "momentum": 15, "quality": 20, "upside": 15, "valuation": 10, "sentiment": 10, "catalyst": 10},
           "S03": {"tech": 25, "momentum": 15, "sentiment": 20, "quality": 15, "upside": 10, "valuation": 5, "catalyst": 10},
           "S04": {"event": 20, "sentiment": 20, "tech": 15, "quality": 15, "upside": 15, "valuation": 15}}


# ----------------------------------------------------------------------------------------------------
# arms
# ----------------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Arm:
    key: str
    label: str
    ret: str
    reason: str
    hold: str
    base: str
    exit: str | None = None          # column with the exit session (None: t + hold)
    entry: str | None = None         # column with the entry session (None: t + 1)
    signal: str = "pass"             # name of the signal rule (see `signal_mask`)
    once: str | None = None          # at most one trade per (stock, value of this column)
    tag: str = "12_8"                # bracket of the arm (selects the baseline's hit-rate columns)
    base_target: str | None = None   # column with the baseline's target-hit rate (None: universe at the entry open)
    plain: str | None = None         # early-exit arms: column with the same entry under the plain bracket ...
    plain_base: str | None = None    # ... and the baseline of that plain version

    @property
    def mixed(self) -> bool:
        """An early exit set against a baseline held under the plain bracket: `excess` then mixes the
        selection effect with the effect of the exit rule, and a hit-rate comparison is meaningless."""
        return self.plain is not None and self.base == self.plain_base


def default_arm(key: str, tag: str | None = None, signal: str = "pass", label: str = "as identified: next open, bracket only",
                name: str = "A") -> Arm:
    tag = tag or TAG[key]
    return Arm(name, label, f"ret_{tag}", f"reason_{tag}", f"hold_{tag}", f"base_{tag}", signal=signal, tag=tag)


def event_arm(key: str, col: str, name: str, label: str, signal: str = "pass", base: str | None = None,
              once: str | None = None, base_target: str | None = None, inv: bool = False,
              plain: str | None = None, plain_base: str | None = None) -> Arm:
    """`inv`: the arm has an invalidation exit on top of a next-open entry (its plain version is arm A)."""
    if inv and plain is None:
        plain, plain_base = f"ret_{TAG[key]}", f"base_{TAG[key]}"
    return Arm(name, label, f"ret_{col}", f"reason_{col}", f"hold_{col}", base or f"base_{TAG[key]}", exit=f"exit_{col}",
               entry=f"entry_{col}", signal=signal, once=once, tag=TAG[key], base_target=base_target, plain=plain,
               plain_base=plain_base)


def arms(key: str) -> list[Arm]:
    a = [default_arm(key)]
    if key == "S00":
        a.append(event_arm(key, "w", "B", "as written: wait for 5 sessions without a new 20-session closing low (grouped by the "
                           "regime of the signal day; the entry follows up to 21 sessions later)", base="base_w"))
    elif key == "S01":
        a += [event_arm(key, "x", "Bx", "next open + exit on a close below the higher low", inv=True),
              event_arm(key, "w", "Be", "day-limit entry at max(20-day MA, higher low), bracket only (baseline: the same order "
                        "in every stock above its 20-day MA)", base="base_w", base_target="base_w_target"),
              event_arm(key, "wx", "B", "as written: limit entry at max(20-day MA, higher low) + higher-low exit (baseline: the "
                        "same order and exit in every stock above its 20-day MA)", base="base_wx", base_target="base_wx_target",
                        plain="ret_w", plain_base="base_w")]
    elif key == "S02":
        a += [default_arm(key, signal="turn", label="entry only on a turn-signal day, bracket only", name="Be"),
              event_arm(key, "x", "Bx", "next open + exit on a close below the 200-day MA / named 100-day MA (baseline: the "
                        "same exit in every uptrend stock of the universe)", base="base_x", base_target="base_x_target", inv=True),
              event_arm(key, "x", "B", "as written: turn-signal entry + moving-average invalidation exit (baseline: the same "
                        "exit in every uptrend stock of the universe)", signal="turn", base="base_x",
                        base_target="base_x_target", inv=True)]
    elif key == "S03":
        a += [default_arm(key, signal="buy_zone", label="entry only inside the 5 % buy zone, bracket only", name="Be"),
              event_arm(key, "x", "Bx", "next open + exit on a close below the pivot on above-average volume", inv=True),
              event_arm(key, "x", "B", "as written: buy-zone entry + failed-breakout exit", signal="buy_zone", once="x_brk_idx",
                        inv=True),
              event_arm(key, "xnv", "Bnv", "buy-zone entry + exit on any close below the pivot", signal="buy_zone",
                        once="x_brk_idx", inv=True),
              default_arm(key, tag="12_8", label="next open with the family's default +12/-8 bracket", name="A12")]
    elif key == "S04":
        a += [default_arm(key, signal="consolidated", label="entry after a 2-session hold above the report-day low, bracket only",
                          name="Be"),
              event_arm(key, "x", "Bx", "next open + exit on a close below the gap floor", inv=True),
              event_arm(key, "x", "B", "as written: consolidation entry + gap-floor exit", signal="consolidated",
                        once="x_event_id", inv=True)]
    return a


def signal_mask(df: pd.DataFrame, key: str, rule: str) -> np.ndarray:
    m = df["pass"].to_numpy(dtype=bool)
    if key == "S04":
        m = m & df["gate_full"].to_numpy(dtype=bool)
    if rule == "pass":
        return m
    if rule == "turn":
        return m & df["x_turn"].to_numpy(dtype=bool)
    if rule == "buy_zone":
        return m & df["x_buy_zone"].to_numpy(dtype=bool)
    if rule == "consolidated":
        return m & (df["x_k"].to_numpy(dtype=np.float64) >= 2)
    raise KeyError(rule)


# ----------------------------------------------------------------------------------------------------
# data
# ----------------------------------------------------------------------------------------------------
class Data:
    def __init__(self, run_dir: Path):
        self.dir = Path(run_dir)
        self.base = pd.read_parquet(self.dir / "baseline_daily.parquet")
        self.dates = pd.DatetimeIndex(self.base["date"])
        self.T = len(self.base)
        self.month, self.n_months = st.month_index(self.dates)
        self.regime = self.base["regime"].to_numpy(dtype=object)
        self.t_main = int(np.searchsorted(self.dates.values, np.datetime64(MAIN_START)))
        self.t_ext = int(np.searchsorted(self.dates.values, np.datetime64(EXT_START)))
        self.t_s04 = int(np.searchsorted(self.dates.values, np.datetime64(S04_START)))
        self.t_end = self.T - TAIL
        self.t_clean = int(np.searchsorted(self.dates.values, np.datetime64(CLEAN_START)))
        self.year = self.dates.year.to_numpy()

        def flag(name):
            return self.base[name].to_numpy(dtype=bool) if name in self.base else np.zeros(self.T, dtype=bool)
        self.snapshot, self.above_vix25, self.flat = flag("snapshot"), flag("above_vix25"), flag("flat")
        self.regime_flat = self.base["regime_literal"].to_numpy(dtype=object) if "regime_literal" in self.base else self.regime
        last = self.dates[self.t_end - 1] - pd.DateOffset(months=RECENT_MONTHS)
        self.t_recent = int(np.searchsorted(self.dates.values, np.datetime64(last)))
        # earnings season of prompt S04: weeks 2-7 after a calendar quarter end
        qend = (self.dates - pd.offsets.QuarterEnd(1)).normalize()
        same = (self.dates + pd.offsets.QuarterEnd(0)).normalize() == self.dates.normalize()
        days = np.where(same, 0, (self.dates.normalize() - qend).days)
        self.season = (days >= 8) & (days <= 49)
        self._ev: dict[str, pd.DataFrame] = {}
        self.mkt_open = self.base["mkt_open"].to_numpy() if "mkt_open" in self.base else None
        self.mkt_close = self.base["mkt_close"].to_numpy() if "mkt_close" in self.base else None

    def universe_forward(self, k: int) -> tuple[np.ndarray, np.ndarray] | None:
        """Forward return of every strict-universe stock, session by session, as written by `screenbt.run`:
        (values, offsets), session t being values[offsets[t]:offsets[t + 1]]. None if the file is missing."""
        if not hasattr(self, "_ufwd"):
            f = self.dir / "universe_fwd.npz"
            self._ufwd = dict(np.load(f)) if f.exists() else None
        if self._ufwd is None or f"fwd{k}_val" not in self._ufwd:
            return None
        return self._ufwd[f"fwd{k}_val"], self._ufwd[f"fwd{k}_ptr"]

    def below200_within(self, n: int) -> np.ndarray:
        """True on session t if the index closes below its 200-day MA on at least one of the next n sessions
        (known only afterwards: used to describe results, never to select trades)."""
        below = ~self.base["above200"].to_numpy(dtype=bool)
        c = np.r_[0, np.cumsum(below)]
        t = np.arange(self.T)
        return (c[np.minimum(t + n, self.T - 1) + 1] - c[np.minimum(t + 1, self.T)]) > 0

    def events(self, name: str) -> pd.DataFrame:
        if name not in self._ev:
            df = pd.read_parquet(self.dir / f"events_{name}.parquet")
            df["season"] = self.season[df["t"].to_numpy()]
            self._ev[name] = df
        return self._ev[name]

    def window(self, key: str, which: str = "main") -> tuple[int, int]:
        if which == "ext":
            return self.t_ext, self.t_main
        lo = self.t_s04 if key.startswith("S04") else self.t_main
        return lo, self.t_end

    def group_days(self, key: str, group, which: str = "main") -> np.ndarray:
        """Boolean mask over sessions: inside the window and in the regime group."""
        lo, hi = self.window(key, which)
        m = np.zeros(self.T, dtype=bool)
        m[lo:hi] = True
        m &= ~self.snapshot
        season = self.season if key[:3] in SEASON_ONLY else np.ones(self.T, dtype=bool)
        if group in ("R1_LAST30", "POST_R1"):
            # an R1 session among the last 30 (POST_R1: but not today) - the weeks after a panic
            recent = self.base["r1_last30"].to_numpy(dtype=bool) & pd.notna(self.regime)
            return m & recent & ((self.regime != "R1") if group == "POST_R1" else True)
        if group == "PRIMARY":
            return m & regime_mask(self.regime, key, "PRIMARY") & season
        if group == "PRIMARY_FLAT_R3":                   # a flat 200-day slope overrides R1 / R2 (unstated precedence)
            return m & regime_mask(self.regime_flat, key, "PRIMARY") & season
        if group == "PRIMARY_NO_VIX25":                  # without every session above the 200-day MA with VIX > 25
            return m & regime_mask(self.regime, key, "PRIMARY") & season & ~self.above_vix25
        if group == "PRIMARY_NO_GAP":                    # ... without only those the table leaves unassigned (slope not flat)
            return m & regime_mask(self.regime, key, "PRIMARY") & season & ~(self.above_vix25 & ~self.flat)
        if group == "PRIMARY_CLEAN":                     # only the part of the window with delisted names represented
            return self.group_days(key, "PRIMARY", which) & (np.arange(self.T) >= self.t_clean)
        if group == "PRIMARY_RECENT":
            return self.group_days(key, "PRIMARY", which) & (np.arange(self.T) >= self.t_recent)
        if group == "ALL_RECENT":
            return self.group_days(key, "ALL", which) & (np.arange(self.T) >= self.t_recent)
        if group == "ELSEWHERE":
            return m & pd.notna(self.regime) & ~(regime_mask(self.regime, key, "PRIMARY") & season)
        return m & regime_mask(self.regime, key, group) & (self.season if group == "SEASON" else True) \
            & (~self.season if group == "OFFSEASON" else True)

    def episode_ids(self, key: str, group="PRIMARY", gap: int = 5) -> np.ndarray:
        """Number of the regime episode of every session of the group (-1 outside it); a new episode starts
        when more than `gap` sessions have passed since the previous session of the group."""
        days = np.flatnonzero(self.group_days(key, group))
        out = np.full(self.T, -1.0)
        if len(days):
            out[days] = np.r_[0, np.cumsum(np.diff(days) > gap)]
        return out


def regime_mask(regime: np.ndarray, key: str, group) -> np.ndarray:
    k = key[:3]
    r = pd.Series(regime)
    if group == "PRIMARY":
        return r.isin(PRIMARY[k]).to_numpy()
    if group == "SECONDARY":
        return r.isin(SECONDARY[k]).to_numpy()
    if group == "OFF":
        return (r.notna() & ~r.isin(PRIMARY[k] + SECONDARY[k])).to_numpy()
    if group in ("ALL", "SEASON", "OFFSEASON"):
        return r.notna().to_numpy()
    if isinstance(group, (tuple, list)):
        return r.isin(group).to_numpy()
    return (r == group).to_numpy()


@njit(cache=True)
def _deoverlap(sec, t, exit_idx, valid, order):
    n = len(sec)
    take = np.zeros(n, dtype=np.bool_)
    cur = -1
    free_from = -1
    for j in range(n):
        i = order[j]
        if sec[i] != cur:
            cur = sec[i]
            free_from = -1
        if not valid[i]:
            continue
        if t[i] >= free_from:
            take[i] = True
            free_from = exit_idx[i] if exit_idx[i] >= 0 else 2 ** 62
    return take


def exit_index(df: pd.DataFrame, arm: Arm) -> np.ndarray:
    if arm.exit:
        return df[arm.exit].to_numpy(dtype=np.int64)
    return df["t"].to_numpy(dtype=np.int64) + df[arm.hold].to_numpy(dtype=np.int64)


def entry_index(df: pd.DataFrame, arm: Arm) -> np.ndarray:
    if arm.entry:
        return df[arm.entry].to_numpy(dtype=np.int64)
    return df["t"].to_numpy(dtype=np.int64) + 1


def _walk_once(sec, t, exit_idx, valid, order, key, deoverlap: bool) -> np.ndarray:
    """Time-ordered walk per stock: a signal becomes a trade if the stock is flat (when `deoverlap`) and its
    key (breakout, earnings event, regime episode) has not produced a trade yet."""
    take = np.zeros(len(sec), dtype=bool)
    cur, free_from, used = -1, -1, set()
    for i in order:
        if sec[i] != cur:
            cur, free_from, used = sec[i], -1, set()
        if not valid[i] or key[i] in used or (deoverlap and t[i] < free_from):
            continue
        take[i] = True
        used.add(key[i])
        free_from = exit_idx[i] if exit_idx[i] >= 0 else 2 ** 62
    return take


def take_trades(df: pd.DataFrame, mask: np.ndarray, arm: Arm, deoverlap: bool = True,
                exit_idx: np.ndarray | None = None, cool: int = 0) -> pd.DataFrame:
    """Rows of `df` (restricted to `mask`) that become trades under `arm`. `exit_idx` overrides the session
    from which the stock may be bought again (one value per row of `df`); `cool` adds that many sessions
    without a new position after a trade that ended at its stop."""
    idx = np.flatnonzero(mask)
    if len(idx) == 0:
        return df.iloc[idx]
    sec = df["sec"].to_numpy(dtype=np.int64)[idx]
    t = df["t"].to_numpy(dtype=np.int64)[idx]
    valid = np.isfinite(df[arm.ret].to_numpy(dtype=np.float64)[idx])
    order = np.lexsort((t, sec))
    x = (exit_index(df, arm) if exit_idx is None else np.asarray(exit_idx, dtype=np.int64))[idx]
    if cool:
        x = np.where((x >= 0) & (df[arm.reason].to_numpy()[idx] == STOP), x + cool, x)
    if arm.once:
        k = df[arm.once].to_numpy(dtype=np.float64)[idx]
        take = _walk_once(sec.tolist(), t.tolist(), x.tolist(), valid.tolist(), order.tolist(), k.tolist(), deoverlap)
        return df.iloc[idx[take]]
    if not deoverlap:
        return df.iloc[idx[valid]]
    take = _deoverlap(sec, t, x, valid, order)
    return df.iloc[idx[take]]


# ----------------------------------------------------------------------------------------------------
# statistics of one trade set
# ----------------------------------------------------------------------------------------------------
def reentry_share(tr: pd.DataFrame, arm: Arm, within: int = 5) -> float:
    """Share of the trades whose signal came within `within` sessions of the same stock's previous exit."""
    if len(tr) < 2:
        return 0.0
    sec, t, x = tr["sec"].to_numpy(), tr["t"].to_numpy(dtype=np.int64), exit_index(tr, arm)
    o = np.lexsort((t, sec))
    gap = t[o][1:] - x[o][:-1]
    return float(((sec[o][1:] == sec[o][:-1]) & (gap >= 0) & (gap <= within)).sum() / len(tr))


def stats_row(D: Data, tr: pd.DataFrame, arm: Arm, n_signals: int | None = None, boot: bool = True,
              ret: np.ndarray | None = None, base: np.ndarray | None = None) -> dict:
    r = tr[arm.ret].to_numpy(dtype=np.float64) if ret is None else np.asarray(ret, dtype=np.float64)
    b = tr[arm.base].to_numpy(dtype=np.float64) if base is None else np.asarray(base, dtype=np.float64)
    t = tr["t"].to_numpy(dtype=np.int64)
    out: dict = {"n_signals": n_signals, "n_trades": int(np.isfinite(r).sum()), "n_days": int(len(np.unique(t))),
                 "n_stocks": int(tr["sec"].nunique()) if len(tr) else 0}
    if out["n_trades"] == 0:
        return out
    reason = tr[arm.reason].to_numpy()
    s = st.trade_stats(r, reason, tr[arm.hold].to_numpy())
    for k in ("mean", "median", "win", "target", "stop", "time", "invalid", "delisted", "hold", "profit_factor",
              "avg_target", "avg_stop", "avg_other"):
        out[k] = s.get(k, np.nan)
    span = out["avg_target"] - out["avg_stop"]
    out["breakeven"] = float(out["target"] - out["mean"] / span) if np.isfinite(span) and span > 0 else np.nan
    m = D.month[t]
    ex = r - b
    out["base"] = float(np.nanmean(b))
    out["excess"] = float(np.nanmean(ex))
    # concentration in time, and re-entries
    mc = np.bincount(m[np.isfinite(r)], minlength=D.n_months).astype(np.float64)
    out["n_months"] = int((mc > 0).sum())
    out["eff_months"] = float(mc.sum() ** 2 / (mc ** 2).sum())
    out["top3_month_share"] = float(np.sort(mc)[-3:].sum() / mc.sum())
    yr = D.year[t]
    yc = pd.Series(yr).value_counts()
    out["top_year"] = int(yc.index[0])
    out["top_year_trade_share"] = float(yc.iloc[0] / len(yr))
    out["top_year_day_share"] = float(len(np.unique(t[yr == out["top_year"]])) / out["n_days"])
    out["reentry5"] = reentry_share(tr, arm)
    # hit rate against the hit rate of the baseline (not for an early exit set against a plain-bracket baseline)
    hit = np.where(np.isfinite(r), (reason == TARGET).astype(np.float64), np.nan)
    he = np.full(len(tr), np.nan) if arm.mixed else hit_edge_values(D, tr, arm)
    out["base_target"] = float(np.nanmean(hit - he)) if not arm.mixed else np.nan
    out["hit_edge"] = float(np.nanmean(he)) if not arm.mixed else np.nan
    se = None if arm.mixed else stop_edge_values(D, tr, arm)
    if se is not None:
        out["stop_edge"] = float(np.nanmean(se))
        out["base_stop"] = float(out["stop"] - out["stop_edge"])
    # equal weight per signal day and per signal month; months capped at MONTH_CAP trades
    f = pd.DataFrame({"t": t, "m": m, "r": r, "b": b, "ex": ex, "hit": hit, "bt": hit - he})
    day = f.groupby("t")[["r", "b", "ex", "hit", "bt"]].mean()
    mon = f.groupby("m")[["r", "b", "ex", "hit", "bt"]].mean()
    for pre, g in (("day", day), ("mo", mon)):
        out[f"{pre}_mean"], out[f"{pre}_base"], out[f"{pre}_excess"] = (float(g[c].mean()) for c in ("r", "b", "ex"))
        out[f"{pre}_target"], out[f"{pre}_base_target"] = float(g["hit"].mean()), float(g["bt"].mean())
    w = np.minimum(1.0, MONTH_CAP / np.maximum(mc[m], 1.0))
    okx = np.isfinite(ex)
    out["cap_excess"] = float((ex[okx] * w[okx]).sum() / w[okx].sum()) if okx.any() else np.nan
    # the index over the same holding period
    mk = None
    if D.mkt_open is not None:
        e_i, x_i = entry_index(tr, arm), exit_index(tr, arm)
        ok = (e_i >= 0) & (x_i >= e_i) & (x_i < D.T)
        mk = np.full(len(tr), np.nan)
        mk[ok] = D.mkt_close[x_i[ok]] / D.mkt_open[e_i[ok]] - 1.0
        out["mkt_same_period"] = float(np.nanmean(mk))
        out["vs_mkt"] = float(np.nanmean(r - mk))
    # early-exit arms: selection (the same entries under the plain bracket) and the effect of the exit rule
    sel = xd = None
    if arm.plain is not None and ret is None and base is None and arm.plain in tr.columns:
        plain = tr[arm.plain].to_numpy(dtype=np.float64)
        sel, xd = plain - tr[arm.plain_base].to_numpy(dtype=np.float64), r - plain
        out["sel_excess"], out["exit_diff"] = float(np.nanmean(sel)), float(np.nanmean(xd))
    if boot:
        bm = st.boot_mean(r, m, D.n_months)
        out.update({"mean_lo": bm["lo"], "mean_hi": bm["hi"], "mean_p": bm["p_le0"]})
        bx = st.boot_mean(ex, m, D.n_months)
        out.update({"ex_lo": bx["lo"], "ex_hi": bx["hi"], "ex_p": bx["p_le0"], "ex_se": bx["se"], "mde": MDE_FACTOR * bx["se"]})
        bb = st.boot_mean(b, m, D.n_months)
        out.update({"base_lo": bb["lo"], "base_hi": bb["hi"]})
        day_m = D.month[day.index.to_numpy()]
        bd = st.boot_mean(day["ex"].to_numpy(), day_m, D.n_months)
        out.update({"day_lo": bd["lo"], "day_hi": bd["hi"], "day_p": bd["p_le0"]})
        bdm = st.boot_mean(day["r"].to_numpy(), day_m, D.n_months)
        out.update({"day_mean_lo": bdm["lo"], "day_mean_hi": bdm["hi"]})
        bc = st.boot_mean(ex, m, D.n_months, weights=w)
        out.update({"cap_lo": bc["lo"], "cap_hi": bc["hi"], "cap_p": bc["p_le0"]})
        if not arm.mixed:
            bh = st.boot_mean(he, m, D.n_months)
            out.update({"hit_lo": bh["lo"], "hit_hi": bh["hi"], "hit_p": bh["p_le0"]})
        if se is not None:
            bs_ = st.boot_mean(se, m, D.n_months)
            out.update({"stop_edge_lo": bs_["lo"], "stop_edge_hi": bs_["hi"]})
        if mk is not None:
            bk = st.boot_mean(r - mk, m, D.n_months)
            out.update({"vs_mkt_lo": bk["lo"], "vs_mkt_hi": bk["hi"], "vs_mkt_p": bk["p_le0"]})
        if sel is not None:
            bs, be = st.boot_mean(sel, m, D.n_months), st.boot_mean(xd, m, D.n_months)
            out.update({"sel_lo": bs["lo"], "sel_hi": bs["hi"], "sel_p": bs["p_le0"],
                        "exit_lo": be["lo"], "exit_hi": be["hi"], "exit_p": be["p_le0"]})
    return out


def hit_edge_values(D: Data, tr: pd.DataFrame, arm: Arm) -> np.ndarray:
    """1/0 target hit of each trade minus the target-hit rate of the universe bought at the same open."""
    r = tr[arm.ret].to_numpy(dtype=np.float64)
    e_i = entry_index(tr, arm)
    ok = np.isfinite(r) & (e_i >= 1)
    hit = (tr[arm.reason].to_numpy() == 2).astype(np.float64)
    if arm.base_target and arm.base_target in tr.columns:
        bt = np.where(ok, tr[arm.base_target].to_numpy(dtype=np.float64), np.nan)
    else:
        bt = np.where(ok, D.base[f"base_{arm.tag}_target"].to_numpy()[np.maximum(e_i - 1, 0)], np.nan)
    return hit - bt


def stop_edge_values(D: Data, tr: pd.DataFrame, arm: Arm) -> np.ndarray | None:
    """1/0 stopped out, minus the stop-out rate of the universe bought at the same open. The target edge alone
    does not say that the picks lost less often: a pick can reach its target more often because fewer of its
    trades run out of time. None where the baseline of the arm has no stop rate."""
    col = f"base_{arm.tag}_stop"
    if col not in D.base or (arm.base_target and arm.base_target in tr.columns):
        return None
    r = tr[arm.ret].to_numpy(dtype=np.float64)
    e_i = entry_index(tr, arm)
    ok = np.isfinite(r) & (e_i >= 1)
    stopped = (tr[arm.reason].to_numpy() == STOP).astype(np.float64)
    return stopped - np.where(ok, D.base[col].to_numpy()[np.maximum(e_i - 1, 0)], np.nan)


def in_days(df: pd.DataFrame, days: np.ndarray) -> np.ndarray:
    return days[df["t"].to_numpy()]


def universe_mask(df: pd.DataFrame, universe: str = "strict") -> np.ndarray:
    return df[universe].to_numpy(dtype=bool)


def signal_rows(D: Data, key: str, arm: Arm, group="PRIMARY", which: str = "main", table: str | None = None,
                universe: str = "strict", days: np.ndarray | None = None) -> tuple[pd.DataFrame, np.ndarray]:
    """The event table and the mask of its rows that are signals of `arm` in the group."""
    df = D.events(table or key)
    d = D.group_days(key, group, which)
    if days is not None:
        d = d & days
    return df, signal_mask(df, key, arm.signal) & universe_mask(df, universe) & in_days(df, d)


def primary_trades(D: Data, key: str, arm: Arm | None = None, group="PRIMARY", which: str = "main",
                   table: str | None = None, universe: str = "strict", deoverlap: bool = True, cool: int = 0,
                   days: np.ndarray | None = None):
    arm = arm or default_arm(key)
    df, sig = signal_rows(D, key, arm, group, which, table, universe, days)
    return take_trades(df, sig, arm, deoverlap=deoverlap, cool=cool), int(sig.sum())


# ----------------------------------------------------------------------------------------------------
# tables
# ----------------------------------------------------------------------------------------------------
def groups_for(key: str) -> list:
    g: list = ["PRIMARY"]
    if SECONDARY[key]:
        g.append("SECONDARY")
    g += ["OFF"] if len(PRIMARY[key]) < 4 else []
    g += ["ELSEWHERE"] + list(REGIMES) + ["ALL"]
    if key == "S04":
        g += ["SEASON", "OFFSEASON"]
    return g


def headline(D: Data, keys) -> pd.DataFrame:
    rows = []
    for key in keys:
        for arm in arms(key):
            for g in groups_for(key):
                df, sig = signal_rows(D, key, arm, g)
                tr = take_trades(df, sig, arm)
                # signals without an outcome: no tradable bar at the entry, or (limit / stabilised entries) no entry
                no_outcome = int((sig & ~np.isfinite(df[arm.ret].to_numpy(dtype=np.float64))).sum())
                rows.append({"scenario": key, "arm": arm.key, "arm_label": arm.label, "group": g,
                             "sessions": int(D.group_days(key, g).sum()), "like_for_like": not arm.mixed,
                             "n_no_outcome": no_outcome, **stats_row(D, tr, arm, int(sig.sum()))})
    return pd.DataFrame(rows)


def holm(p: np.ndarray) -> np.ndarray:
    """Holm's step-down adjustment of a family of p-values."""
    p = np.asarray(p, dtype=np.float64)
    order, m = np.argsort(p), len(p)
    adj, run = np.empty(m), 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (m - rank) * p[i]))
        adj[i] = run
    return adj


def primary_tests(D: Data, keys) -> pd.DataFrame:
    """The one pre-specified test per screen: arm A in the regime the prompt names as its own, mean excess over
    the date-matched universe above zero, one-sided. Holm's adjustment runs over the four new prompts (S00 is
    the control). The other columns are secondary statistics of the same trade set and are not adjusted."""
    rows = []
    for key in keys:
        arm = default_arm(key)
        tr, n = primary_trades(D, key, arm)
        s = stats_row(D, tr, arm, n)
        rows.append({"scenario": key, "role": "control" if key == "S00" else "tested", **{k: s.get(k) for k in (
            "n_signals", "n_trades", "n_months", "eff_months", "top3_month_share", "mean", "mean_lo", "mean_hi", "mean_p",
            "base", "excess", "ex_lo", "ex_hi", "ex_p", "ex_se", "mde", "day_excess", "day_lo", "day_hi", "day_p",
            "cap_excess", "cap_lo", "cap_hi", "cap_p", "target", "base_target", "hit_edge", "hit_lo", "hit_hi", "hit_p",
            "breakeven", "vs_mkt", "vs_mkt_lo", "vs_mkt_hi", "vs_mkt_p")}})
    df = pd.DataFrame(rows)
    new = (df["role"] == "tested").to_numpy()
    df["ex_p_holm"] = np.nan
    if new.any():
        df.loc[new, "ex_p_holm"] = holm(df.loc[new, "ex_p"].to_numpy())
    return df


def baseline_by_regime(D: Data) -> pd.DataFrame:
    rows = []
    b = D.base
    for key in ("S01", "S04"):                           # two windows: 2018-03+ and 2020-02+
        lo, hi = D.window(key)
        for g in list(REGIMES) + ["ALL"]:
            days = D.group_days(key, g)
            sub = b[days]
            row = {"window": f"{D.dates[lo].date()}..{D.dates[hi - 1].date()}", "group": g, "sessions": int(days.sum()),
                   "above_vix25": int((D.above_vix25 & days).sum()), "unassigned": int((D.above_vix25 & ~D.flat & days).sum()),
                   "flat_below": int((np.isin(D.regime.astype(str), ("R1", "R2")) & D.flat & days).sum())}
            for tag in ("12_8", "15_10"):
                v = sub[f"base_{tag}_strict"].to_numpy()
                bm = st.boot_mean(v, D.month[np.flatnonzero(days)], D.n_months)
                row.update({f"mean_{tag}": bm["mean"], f"lo_{tag}": bm["lo"], f"hi_{tag}": bm["hi"],
                            f"target_{tag}": float(sub[f"base_{tag}_target"].mean()),
                            f"win_{tag}": float(sub[f"base_{tag}_win"].mean())})
            for k in (21, 63, 126):
                row[f"fwd{k}"] = float(sub[f"base_fwd{k}"].mean())
                row[f"mkt_fwd{k}"] = float(sub[f"mkt_fwd{k}"].mean())
            rows.append(row)
    return pd.DataFrame(rows)


def regime_differences(D: Data, key: str = "S01", split: str = "2023-01-01") -> pd.DataFrame:
    """Is the universe's result in one regime distinguishable from another? Per-session values of the universe
    (equal weight per session), difference of the regime means under common month resampling, the same rates
    before and from `split`, and the share of the session-to-session variance that the regime label explains."""
    b = D.base
    lo, hi = D.window(key)
    late = np.asarray(D.dates >= pd.Timestamp(split))
    regs = {g: D.group_days(key, g) for g in REGIMES}
    every = D.group_days(key, "ALL")
    rows = []
    for col, name in (("base_12_8_target", "target rate, +12 % / -8 %"), ("base_12_8_strict", "mean per trade, +12 % / -8 %"),
                      ("base_15_10_target", "target rate, +15 % / -10 %"), ("base_fwd126", "126-session return")):
        v = b[col].to_numpy(dtype=np.float64)
        ok = every & np.isfinite(v)
        grand = v[ok].mean()
        between = sum(((v[regs[g] & ok].mean() - grand) ** 2) * (regs[g] & ok).sum() for g in REGIMES if (regs[g] & ok).any())
        r2 = float(between / ((v[ok] - grand) ** 2).sum())
        for a, c in (("R1", "R4"), ("R3", "R4"), ("R1", "R2"), ("R1", "R3"), ("R2", "R4"), ("R2", "R3")):
            da, dc = regs[a] & ok, regs[c] & ok
            bd = st.boot_diff(v[da], D.month[np.flatnonzero(da)], v[dc], D.month[np.flatnonzero(dc)], D.n_months)
            row = {"window": f"{D.dates[lo].date()}..{D.dates[hi - 1].date()}", "measure": name, "a": a, "b": c,
                   "a_value": float(v[da].mean()), "b_value": float(v[dc].mean()), "diff": bd["diff"], "diff_lo": bd["lo"],
                   "diff_hi": bd["hi"], "p_le0": bd["p_le0"], "r2_sessions": r2}
            for tag, part in (("early", ~late), ("late", late)):
                row[f"a_{tag}"] = float(v[da & part].mean()) if (da & part).any() else np.nan
                row[f"b_{tag}"] = float(v[dc & part].mean()) if (dc & part).any() else np.nan
                row[f"a_{tag}_sessions"], row[f"b_{tag}_sessions"] = int((da & part).sum()), int((dc & part).sum())
            rows.append(row)
    return pd.DataFrame(rows)


def regime_calendar(D: Data) -> pd.DataFrame:
    """Sessions per year in each regime, plus three counts that concern the wording of the regime table:
    `above_vix25` (index above its 200-day average with VIX above 25), `unassigned` (the same with a slope
    that is not flat: no row of the table covers it; counted as R3 here) and `flat_below` (index below a flat
    200-day average: R1 / R2 here, R3 under the alternative reading of the R3 row)."""
    lo, hi = D.t_ext, D.t_end
    df = pd.DataFrame({"year": D.year[lo:hi], "regime": D.regime[lo:hi]})
    out = df.groupby(["year", "regime"]).size().unstack(fill_value=0)
    out["sessions"] = df.groupby("year").size()
    extra = pd.DataFrame({"year": D.year[lo:hi], "above_vix25": D.above_vix25[lo:hi],
                          "unassigned": (D.above_vix25 & ~D.flat)[lo:hi],
                          "flat_below": (np.isin(D.regime.astype(str), ("R1", "R2")) & D.flat)[lo:hi]})
    out = out.join(extra.groupby("year").sum().astype(int))
    return out.reset_index()


def by_year(D: Data, keys) -> pd.DataFrame:
    rows = []
    for key in keys:
        arm = default_arm(key)
        tr, _ = primary_trades(D, key, arm)
        yr = D.year[tr["t"].to_numpy()]
        for y in np.unique(yr):
            sub = tr[yr == y]
            rows.append({"scenario": key, "year": int(y), **stats_row(D, sub, arm, boot=False)})
    return pd.DataFrame(rows)


def episodes_of(D: Data, key: str, group="PRIMARY", gap: int = 20) -> list[tuple[int, int]]:
    idx = np.flatnonzero(D.group_days(key, group))
    if len(idx) == 0:
        return []
    cut = np.flatnonzero(np.diff(idx) > gap)
    starts = np.r_[idx[0], idx[cut + 1]]
    ends = np.r_[idx[cut], idx[-1]]
    return list(zip(starts.tolist(), ends.tolist()))


def by_episode(D: Data, keys) -> pd.DataFrame:
    """Results per regime episode (primary-regime sessions closer than 20 sessions form one episode).
    Only meaningful where the primary regime is rare (R1)."""
    rows = []
    for key in keys:
        if len(PRIMARY[key]) != 1 or PRIMARY[key][0] != "R1":
            continue
        arm = default_arm(key)
        tr, _ = primary_trades(D, key, arm)
        t = tr["t"].to_numpy()
        for a, b in episodes_of(D, key):
            sub = tr[(t >= a) & (t <= b)]
            days = int(D.group_days(key, "PRIMARY")[a:b + 1].sum())
            rows.append({"scenario": key, "start": D.dates[a].date(), "end": D.dates[b].date(), "regime_sessions": days,
                         **stats_row(D, sub, arm, boot=False)})
    return pd.DataFrame(rows)


def excl_cols(df: pd.DataFrame) -> list[str]:
    return [c for c in df.columns if c[0] == "X" and c[1].isdigit() and c[2] == "_"]


def score_cols(df: pd.DataFrame) -> list[str]:
    return [c for c in df.columns if c.startswith("SC") and c[2].isdigit()]


def _diff(D: Data, a: pd.DataFrame, b: pd.DataFrame, arm: Arm) -> dict:
    xa = (a[arm.ret] - a[arm.base]).to_numpy(dtype=np.float64)
    xb = (b[arm.ret] - b[arm.base]).to_numpy(dtype=np.float64)
    if len(xa) == 0 or len(xb) == 0:
        return {"diff": np.nan, "lo": np.nan, "hi": np.nan, "p_le0": np.nan}
    return st.boot_diff(xa, D.month[a["t"].to_numpy()], xb, D.month[b["t"].to_numpy()], D.n_months)


def exclusions(D: Data, keys, group="PRIMARY") -> pd.DataFrame:
    """What each exclusion removes: trades in the stock-days that pass every gate and are removed by this
    exclusion alone, against the trades the screen keeps. `diff` = kept minus removed (excess return);
    positive means the exclusion removes worse trades."""
    rows = []
    for key in keys:
        arm = default_arm(key)
        df = D.events(key)
        days = in_days(df, D.group_days(key, group)) & universe_mask(df)
        gate = df["gate_full"].to_numpy(dtype=bool) if key == "S04" else np.ones(len(df), dtype=bool)
        kept = take_trades(df, df["pass"].to_numpy(dtype=bool) & gate & days, arm)
        ks = stats_row(D, kept, arm, boot=False)
        xs = excl_cols(df)
        for x in xs:
            fx = df[x].to_numpy(dtype=bool)
            others = np.zeros(len(df), dtype=bool)
            for o in xs:
                if o != x:
                    others |= df[o].to_numpy(dtype=bool)
            for label, m in (("removed by this rule alone", fx & ~others), ("flagged by this rule (any)", fx)):
                rem = take_trades(df, m & gate & days, arm)
                rs = stats_row(D, rem, arm, boot=False)
                d = _diff(D, kept, rem, arm)
                rows.append({"scenario": key, "group": group, "rule": x, "set": label,
                             "share_of_gate_passers": float((fx & gate & days).sum() / max((gate & days).sum(), 1)),
                             "share_alone": float((fx & ~others & gate & days).sum() / max((gate & days).sum(), 1)),
                             "kept_trades": ks["n_trades"], "kept_mean": ks.get("mean"), "kept_excess": ks.get("excess"),
                             "kept_target": ks.get("target"),
                             "removed_trades": rs["n_trades"], "removed_mean": rs.get("mean"), "removed_excess": rs.get("excess"),
                             "removed_target": rs.get("target"), "removed_stop": rs.get("stop"),
                             "diff": d["diff"], "diff_lo": d["lo"], "diff_hi": d["hi"], "p_le0": d["p_le0"]})
    return pd.DataFrame(rows)


def gates_s04(D: Data, group="PRIMARY") -> pd.DataFrame:
    """S04 only: stock-days inside the 10-session report window that fail exactly one hard gate."""
    key = "S04"
    arm = default_arm(key)
    df = D.events(key)
    days = in_days(df, D.group_days(key, group)) & universe_mask(df) & df["pass"].to_numpy(dtype=bool)
    g = {k: df[f"x_{k}"].to_numpy(dtype=bool) for k in ("g_surprise", "g_fy1", "g_gap", "g_held")}
    allg = g["g_surprise"] & g["g_fy1"] & g["g_gap"] & g["g_held"]
    kept = take_trades(df, allg & days, arm)
    ks = stats_row(D, kept, arm, boot=False)
    rows = []
    sets = {name: (~g[name]) & np.logical_and.reduce([g[o] for o in g if o != name]) for name in g}
    sets["no gate at all (any stock-day in a report window)"] = np.ones(len(df), dtype=bool)
    sets["surprise > 5 % only"] = g["g_surprise"]
    sets["surprise > 5 % and gap >= 3 % (no revision test, no hold test)"] = g["g_surprise"] & g["g_gap"]
    sets["surprise > 5 %, gap >= 3 %, gap held (no revision test)"] = g["g_surprise"] & g["g_gap"] & g["g_held"]
    sets["surprise <= 0 (misses)"] = df["x_surprise"].to_numpy(dtype=np.float64) <= 0
    trs = {}
    for name, m in sets.items():
        tr = take_trades(df, m & days, arm)
        trs[name] = tr
        s = stats_row(D, tr, arm)
        d = _diff(D, kept, tr, arm)
        rows.append({"scenario": key, "group": group, "set": ("fails only " + name) if name in g else name,
                     "kept_trades": ks["n_trades"], "kept_excess": ks.get("excess"), **{k: s.get(k) for k in
                     ("n_trades", "mean", "target", "stop", "base", "excess", "ex_lo", "ex_hi", "ex_p")},
                     "diff_kept_minus_set": d["diff"], "diff_lo": d["lo"], "diff_hi": d["hi"], "p_le0": d["p_le0"]})
    beat, miss = trs["surprise > 5 % only"], trs["surprise <= 0 (misses)"]
    d = _diff(D, beat, miss, arm)
    rows.append({"scenario": key, "group": group, "set": "difference in edge: beats above 5 % minus misses",
                 "kept_trades": ks["n_trades"], "kept_excess": ks.get("excess"), "n_trades": len(beat) + len(miss),
                 "excess": d["diff"], "ex_lo": d["lo"], "ex_hi": d["hi"], "ex_p": d["p_le0"]})
    return pd.DataFrame(rows)


def _slope(D: Data, x: np.ndarray, y: np.ndarray, month: np.ndarray) -> dict:
    """OLS slope of y on x with the month-block bootstrap (resampling the monthly sufficient statistics)."""
    ok = np.isfinite(x) & np.isfinite(y)
    x, y, month = x[ok], y[ok], month[ok]
    if len(x) < 10 or np.ptp(x) == 0:
        return {"slope": np.nan, "lo": np.nan, "hi": np.nan, "p_le0": np.nan}
    nm = D.n_months
    S = {k: np.bincount(month, weights=v, minlength=nm) for k, v in
         (("n", np.ones(len(x))), ("x", x), ("y", y), ("xx", x * x), ("xy", x * y))}

    def sl(n, sx, sy, sxx, sxy):
        den = n * sxx - sx * sx
        with np.errstate(invalid="ignore", divide="ignore"):
            return np.where(den > 0, (n * sxy - sx * sy) / den, np.nan)

    rng = np.random.default_rng(11)
    idx = st._block_index(nm, st.BLOCK_MONTHS, st.N_BOOT, rng)
    b = sl(*(S[k][idx].sum(axis=1) for k in ("n", "x", "y", "xx", "xy")))
    b = b[np.isfinite(b)]
    full = float(sl(*(S[k].sum() for k in ("n", "x", "y", "xx", "xy"))))
    return {"slope": full, "lo": float(np.percentile(b, 2.5)), "hi": float(np.percentile(b, 97.5)),
            "p_le0": float((b <= 0).mean())}


def scorecard(D: Data, keys, group="PRIMARY") -> tuple[pd.DataFrame, pd.DataFrame]:
    """Does the scenario scorecard separate better trades from worse ones?"""
    items, buckets = [], []
    for key in keys:
        arm = default_arm(key)
        tr, _ = primary_trades(D, key, arm, group)
        if len(tr) == 0:
            continue
        ex = (tr[arm.ret] - tr[arm.base]).to_numpy(dtype=np.float64)
        m = D.month[tr["t"].to_numpy()]
        for c in score_cols(tr):
            on = tr[c].to_numpy() > 0
            d = st.boot_diff(ex[on], m[on], ex[~on], m[~on], D.n_months) if on.any() and (~on).any() else \
                {"diff": np.nan, "lo": np.nan, "hi": np.nan, "p_le0": np.nan}
            items.append({"scenario": key, "group": group, "item": c, "max_points": int(tr[c].max()),
                          "share_awarded": float(on.mean()), "n_with": int(on.sum()), "n_without": int((~on).sum()),
                          "excess_with": float(ex[on].mean()) if on.any() else np.nan,
                          "excess_without": float(ex[~on].mean()) if (~on).any() else np.nan,
                          "target_with": float((tr[arm.reason].to_numpy()[on] == 2).mean()) if on.any() else np.nan,
                          "target_without": float((tr[arm.reason].to_numpy()[~on] == 2).mean()) if (~on).any() else np.nan,
                          "diff": d["diff"], "diff_lo": d["lo"], "diff_hi": d["hi"], "p_le0": d["p_le0"]})
        sc = tr["score"].to_numpy(dtype=np.float64)
        s = _slope(D, sc, ex, m)
        for v in np.unique(sc):
            sub = tr[sc == v]
            row = stats_row(D, sub, arm, boot=False)
            buckets.append({"scenario": key, "group": group, "score": int(v), "share": float((sc == v).mean()),
                            **{k: row.get(k) for k in ("n_trades", "mean", "target", "stop", "base", "excess")},
                            "slope_per_point": s["slope"], "slope_lo": s["lo"], "slope_hi": s["hi"], "slope_p_le0": s["p_le0"]})
    return pd.DataFrame(items), pd.DataFrame(buckets)


# ---- fundamentals overlay ---------------------------------------------------------------------------
def tier1_flags(df: pd.DataFrame, key: str) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """Modelled Tier-1 hard gates: name -> (passes, evaluable). Analyst targets (upside floor) and the
    average broker recommendation cannot be reproduced and are absent."""
    f = {c: df[c].to_numpy(dtype=np.float64) for c in ("fcf_pos", "altman_z", "financial", "lev_pass", "eps_cagr3",
                                                         "peg_proxy", "fy1", "fy2", "ev_pct", "ev_ma3_ratio", "ebitda_up",
                                                         "eps_best")}
    out: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    with np.errstate(invalid="ignore"):
        out["T1 positive FCF"] = (f["fcf_pos"] > 0, np.isfinite(f["fcf_pos"]))
        fin = f["financial"] == 1                      # no substitute solvency score exists: exempt, not dropped
        out["T1 Altman Z > 3 (financials exempt)"] = (fin | (f["altman_z"] > 3), fin | np.isfinite(f["altman_z"]))
        out["T1 leverage / coverage"] = (f["lev_pass"] > 0, np.isfinite(f["lev_pass"]))
        out["T1 3-yr EPS CAGR > 10 %"] = (f["eps_cagr3"] > 0.10, np.isfinite(f["eps_cagr3"]))
        out[f"T1 PEG proxy in (0, {PEG_CAP[key]}]"] = (f["peg_proxy"] <= PEG_CAP[key], np.isfinite(f["fy1"]) & np.isfinite(f["fy2"]))
        ev_known = np.isfinite(f["ev_pct"])
        a = (f["ev_ma3_ratio"] <= 1.0) & (f["ev_pct"] <= 0.5)
        b = f["ev_pct"] <= 0.25
        c = (f["ev_ma3_ratio"] <= 0.8) & (f["ebitda_up"] > 0)
        if key in ("S00", "S01"):
            out["T1 EV/EBITDA option A, B or C"] = (a | b | c, ev_known)
        elif key == "S02":
            out["T1 EV/EBITDA <= 5-yr median (or C), not above P90"] = (((f["ev_pct"] <= 0.5) | c) & (f["ev_pct"] <= 0.9), ev_known)
        elif key == "S03":
            # the prompt also admits a multiple above P90 when FY1 EBITDA growth exceeds 25 %; FY1 EBITDA
            # consensus is not in the data, so that exception is not applied (the funnel is not an upper bound here)
            out["T1 EV/EBITDA not above P90 (the exception for FY1 EBITDA growth above 25 % is not modelled)"] = (
                f["ev_pct"] <= 0.9, ev_known)
            out["T1 FY1 EPS growth > 10 %"] = ((f["fy1"] / f["eps_best"] - 1.0 > 0.10) & (f["eps_best"] > 0),
                                               np.isfinite(f["fy1"]) & np.isfinite(f["eps_best"]))
        elif key == "S04":
            out["T1 EV/EBITDA not above P75"] = (f["ev_pct"] <= 0.75, ev_known)
    return out


def tier1_pass(df: pd.DataFrame, key: str, unknown_passes: bool) -> np.ndarray:
    ok = np.ones(len(df), dtype=bool)
    for flag, known in tier1_flags(df, key).values():
        ok &= np.where(known, flag, unknown_passes)
    return ok


def tier2_flags(df: pd.DataFrame, key: str) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    f = {c: df[c].to_numpy(dtype=np.float64) for c in ("de_cr", "last_beat", "margin_up", "days_to_earn", "pe_ttm", "zrank",
                                                         "z_vgm", "rev13w", "sharpe3y", "ret3y")}
    pe_hi = 40 if key == "S03" else 25
    out = {}
    with np.errstate(invalid="ignore"):
        out["T2 D/E < 1 and current ratio > 1.2"] = (f["de_cr"] > 0, np.isfinite(f["de_cr"]))
        # S04 drops this item (the beat is already a hard gate) for free-cash-flow growth in the reported quarter,
        # which is not modelled; the row is kept and labelled so
        out["T2 last quarter EPS beat" if key != "S04" else
            "T2 last quarter EPS beat (not an S04 item: the prompt replaces it with free-cash-flow growth; not modelled)"] = (
            f["last_beat"] > 0, np.isfinite(f["last_beat"]))
        out["T2 margins above 3-yr average"] = (f["margin_up"] > 0, np.isfinite(f["margin_up"]))
        if key != "S04":
            out["T2 next earnings within 5 weeks"] = (f["days_to_earn"] <= 35, np.isfinite(f["days_to_earn"]))
        out[f"T2 P/E (TTM) 12-{pe_hi}"] = ((f["pe_ttm"] >= 12) & (f["pe_ttm"] <= pe_hi), np.isfinite(f["pe_ttm"]))
        out["T2 Zacks Rank 1 or 2"] = (f["zrank"] <= 2, np.isfinite(f["zrank"]))
        out["T2 VGM score A or B"] = (f["z_vgm"] <= 2, np.isfinite(f["z_vgm"]))
        out["T2 FY1 consensus revised up (13 weeks)"] = (f["rev13w"] > 0, np.isfinite(f["rev13w"]))
        out["T2 3-yr weekly Sharpe > 0.7"] = (f["sharpe3y"] > 0.7, np.isfinite(f["sharpe3y"]))
        out["T2 3-yr price return > 0"] = (f["ret3y"] > 0, np.isfinite(f["ret3y"]))
    return out


def fundamentals_overlay(D: Data, keys, group="PRIMARY") -> pd.DataFrame:
    """Among the technical-module trades: how many pass each modelled fundamental rule, and do the passers
    do better than the failers? (`diff` = pass minus fail, excess return.)"""
    rows = []
    for key in keys:
        arm = default_arm(key)
        tr, _ = primary_trades(D, key, arm, group)
        if len(tr) == 0:
            continue
        ex = (tr[arm.ret] - tr[arm.base]).to_numpy(dtype=np.float64)
        tgt = tr[arm.reason].to_numpy() == 2
        m = D.month[tr["t"].to_numpy()]
        flags = {**tier1_flags(tr, key), **tier2_flags(tr, key)}
        fin = tr["financial"].to_numpy(dtype=np.float64) == 1
        flags["(financial company: exempt from the Altman gate, no substitute solvency score)"] = (fin, np.ones(len(tr), dtype=bool))
        flags["T1 ALL modelled gates (unknown = fail)"] = (tier1_pass(tr, key, False), np.ones(len(tr), dtype=bool))
        flags["T1 ALL modelled gates (unknown = pass)"] = (tier1_pass(tr, key, True), np.ones(len(tr), dtype=bool))
        t2 = tier2_flags(tr, key)
        pts = np.zeros(len(tr))
        for fl, kn in t2.values():
            pts += np.where(kn, fl, False)
        flags["T2 at least half of the modelled scored items"] = (pts >= len(t2) / 2.0, np.ones(len(tr), dtype=bool))
        for name, (fl, kn) in flags.items():
            on, off = kn & fl, kn & ~fl
            d = st.boot_diff(ex[on], m[on], ex[off], m[off], D.n_months) if on.any() and off.any() else \
                {"diff": np.nan, "lo": np.nan, "hi": np.nan, "p_le0": np.nan}
            rows.append({"scenario": key, "group": group, "rule": name, "evaluable": float(kn.mean()),
                         "pass_rate": float(fl[kn].mean()) if kn.any() else np.nan, "n_pass": int(on.sum()), "n_fail": int(off.sum()),
                         "excess_pass": float(ex[on].mean()) if on.any() else np.nan,
                         "excess_fail": float(ex[off].mean()) if off.any() else np.nan,
                         "target_pass": float(tgt[on].mean()) if on.any() else np.nan,
                         "target_fail": float(tgt[off].mean()) if off.any() else np.nan,
                         "diff": d["diff"], "diff_lo": d["lo"], "diff_hi": d["hi"], "p_le0": d["p_le0"]})
    return pd.DataFrame(rows)


def tier1_trades(D: Data, keys, group="PRIMARY") -> pd.DataFrame:
    """Headline numbers when the modelled Tier-1 gates are applied on top of the technical module."""
    rows = []
    for key in keys:
        for arm in arms(key):
            if arm.key not in ("A", "B"):
                continue
            df = D.events(key)
            for label, unk in (("technical + modelled Tier 1 (unknown = fail)", False),
                               ("technical + modelled Tier 1 (unknown = pass)", True)):
                sig = signal_mask(df, key, arm.signal) & universe_mask(df) & in_days(df, D.group_days(key, group)) \
                    & tier1_pass(df, key, unk)
                tr = take_trades(df, sig, arm)
                rows.append({"scenario": key, "arm": arm.key, "group": group, "set": label, **stats_row(D, tr, arm, int(sig.sum()))})
    return pd.DataFrame(rows)


def funnel(D: Data, keys) -> pd.DataFrame:
    """How many names the screen offers on a session (strict universe)."""
    rows = []
    for key in keys:
        df = D.events(key)
        sig = signal_mask(df, key, "pass") & universe_mask(df)
        t = df["t"].to_numpy()
        sets = {"technical module": sig,
                "+ modelled Tier 1 (unknown = pass)": sig & tier1_pass(df, key, True),
                "+ modelled Tier 1 (unknown = fail)": sig & tier1_pass(df, key, False)}
        gate = df["gate_full"].to_numpy(dtype=bool) if key == "S04" else np.ones(len(df), dtype=bool)
        sets = {"hard gates only (before exclusions)": gate & universe_mask(df), **sets}
        for g in groups_for(key):
            days = D.group_days(key, g)
            nd = int(days.sum())
            if nd == 0:
                continue
            uni = float(D.base.loc[days, "n_strict"].mean())
            for name, m in sets.items():
                cnt = np.bincount(t[m], minlength=D.T)[days]
                rows.append({"scenario": key, "group": g, "set": name, "sessions": nd, "universe_names": uni,
                             "mean": float(cnt.mean()), "median": float(np.median(cnt)), "p10": float(np.percentile(cnt, 10)),
                             "p90": float(np.percentile(cnt, 90)), "share_zero": float((cnt == 0).mean()),
                             "share_lt3": float((cnt < 3).mean()), "share_of_universe": float(cnt.mean() / uni) if uni else np.nan})
    return pd.DataFrame(rows)


# ---- top-N emulation ---------------------------------------------------------------------------------
def composite(sub: pd.DataFrame, key: str) -> np.ndarray:
    """The prompt's ranking score, rebuilt from the inputs that exist (rank-normalised 0-100 inside each
    signal day, missing values neutral = 50, weights renormalised without the analyst-target factor)."""
    g = sub.groupby("t")

    def pr(v: pd.Series) -> np.ndarray:
        r = v.groupby(sub["t"]).rank(pct=True, method="average") * 100.0
        return r.fillna(50.0).to_numpy()

    with np.errstate(invalid="ignore"):
        fin = sub["financial"].to_numpy(dtype=np.float64) == 1
        q = (np.nan_to_num(sub["fcf_pos"].to_numpy(dtype=np.float64)) > 0).astype(float) \
            + (np.nan_to_num(sub["de_cr"].to_numpy(dtype=np.float64)) > 0) \
            + (np.nan_to_num(sub["margin_up"].to_numpy(dtype=np.float64)) > 0) \
            + (np.nan_to_num(sub["lev_pass"].to_numpy(dtype=np.float64)) > 0) \
            + (fin | (sub["altman_z"].to_numpy(dtype=np.float64) > 3))
    comp = {"tech": pr(sub["score"].astype(float)),
            "quality": pr(pd.Series(q, index=sub.index)),
            "valuation": pr(-sub["ev_pct"].astype(float)),
            "sentiment": 0.5 * (pr(-sub["zrank"].astype(float)) + pr(sub["rev13w"].astype(float))),
            "catalyst": pr(-sub["days_to_earn"].astype(float))}
    if "mom6" in sub and "mom12" in sub:
        comp["momentum"] = 0.5 * (pr(sub["mom6"].astype(float)) + pr(sub["mom12"].astype(float)))
    elif "x_rs6" in sub:
        comp["momentum"] = pr(sub["x_rs6"].astype(float))
    if key == "S04":
        comp["event"] = 0.5 * (pr(sub["x_surprise"].astype(float)) + pr(-sub["x_k"].astype(float)))
    del g
    w = {k: v for k, v in WEIGHTS[key].items() if k in comp}
    tot = float(sum(w.values()))
    out = np.zeros(len(sub))
    for k, v in w.items():
        out += (v / tot) * comp[k]
    return out


def top_n(D: Data, keys, group="PRIMARY", ns=(1, 3, 5)) -> pd.DataFrame:
    """Emulation of what a user sees: on every session of the group the screen is run and the N best-ranked
    names are bought (unless already held). `vs_pool` = the pick's result minus the mean result of all passers
    of the same day (does the ranking choose better-than-average passers?). The `random` rows are the average
    of N_RANDOM random rankings; their `seed_sd` is the spread of the excess between rankings."""
    rows = []
    for key in keys:
        arm = default_arm(key)
        df = D.events(key)
        base_sig = signal_mask(df, key, "pass") & universe_mask(df) & in_days(df, D.group_days(key, group)) \
            & np.isfinite(df[arm.ret].to_numpy(dtype=np.float64))
        for pool, extra in (("technical passers", np.ones(len(df), dtype=bool)),
                            ("technical + modelled Tier 1 (unknown = pass)", tier1_pass(df, key, True)),
                            ("technical + modelled Tier 1 (unknown = fail)", tier1_pass(df, key, False))):
            sub = df[base_sig & extra].copy()
            if len(sub) == 0:
                continue
            pool_ret = sub.groupby("t")[arm.ret].transform("mean")
            n_days = int(sub["t"].nunique())
            sub["rk_composite"] = composite(sub, key)
            sub["rk_tech"] = sub["score"].astype(float) + 1e-6 * sub["rk_composite"]
            head = {"scenario": key, "group": group, "pool": pool, "pool_days": n_days,
                    "pool_names_per_day": float(len(sub) / max(n_days, 1))}

            def picks(ranking: pd.Series, n: int, boot: bool) -> dict:
                pos = ranking.groupby(sub["t"]).rank(ascending=False, method="first")
                pick = sub[(pos <= n).to_numpy()]
                tr = take_trades(pick, np.ones(len(pick), dtype=bool), arm)
                out = stats_row(D, tr, arm, len(pick), boot=boot)
                vp = (tr[arm.ret] - pool_ret.loc[tr.index]).to_numpy(dtype=np.float64)
                out["vs_pool"] = float(np.nanmean(vp)) if len(vp) else np.nan
                if boot and len(vp):
                    bv = st.boot_mean(vp, D.month[tr["t"].to_numpy()], D.n_months)
                    out.update({"vs_pool_lo": bv["lo"], "vs_pool_hi": bv["hi"], "vs_pool_p": bv["p_le0"]})
                return out

            for n in ns:
                for ranking in ("rk_composite", "rk_tech"):
                    rows.append({**head, "ranking": ranking[3:], "top_n": n, **picks(sub[ranking], n, True)})
                runs = []
                for seed in range(N_RANDOM):
                    rng = np.random.default_rng(1000 + seed)
                    runs.append(picks(pd.Series(rng.random(len(sub)), index=sub.index), n, False))
                avg = {k: float(np.mean([r[k] for r in runs])) for k in runs[0]
                       if isinstance(runs[0][k], (int, float, np.integer, np.floating)) and runs[0][k] is not None}
                avg["seed_sd"] = float(np.std([r["excess"] for r in runs], ddof=1))
                rows.append({**head, "ranking": f"random (mean of {N_RANDOM})", "top_n": n, **avg})
    return pd.DataFrame(rows)


# ---- forward returns (no bracket) ----------------------------------------------------------------------
def forward_table(D: Data, keys, groups=("PRIMARY", "ALL"), ext_groups=("PRIMARY",)) -> pd.DataFrame:
    """Returns without target or stop: bought at the next open and held k sessions.

    basis "one position per stock": a stock is not bought again before its holding period has ended (what
    holding k sessions means). Basis "bracket trade set": the trades of arm A, where a stock re-enters as
    soon as its bracket trade has ended, so one strong rally is counted several times; shown for reference.
    The best-1 % columns come from `top1_comparison`. `ext_groups` are repeated on the earlier window
    (2014-01..2018-02, survivors only) and labelled with the suffix "_EXT"."""
    rows = []
    runs = [(g, g, "main") for g in groups] + [(g + "_EXT", g, "ext") for g in ext_groups]
    for key in keys:
        arm = default_arm(key)
        for label, group, which in runs:
            df, sig = signal_rows(D, key, arm, group, which)
            if not sig.any():
                continue
            t_all = df["t"].to_numpy(dtype=np.int64)
            bracket_set = take_trades(df, sig, arm)
            for k in (5, 21, 63, 126):
                held = take_trades(df, sig, replace(arm, ret=f"fwd{k}"), exit_idx=t_all + k)
                for basis, tr in (("one position per stock", held), ("bracket trade set (re-entries counted again)", bracket_set)):
                    m = D.month[tr["t"].to_numpy()]
                    r = tr[f"fwd{k}"].to_numpy(dtype=np.float64)
                    b = tr[f"base_fwd{k}"].to_numpy(dtype=np.float64)
                    mk = tr[f"mkt_fwd{k}"].to_numpy(dtype=np.float64)
                    if not np.isfinite(r).any():
                        continue
                    bx = st.boot_mean(r - b, m, D.n_months)
                    bm = st.boot_mean(r - mk, m, D.n_months)
                    row = {"scenario": key, "group": label, "basis": basis, "sessions_ahead": k, "n": int(np.isfinite(r).sum()),
                           "mean": float(np.nanmean(r)), "median": float(np.nanmedian(r)), "share_up": float(np.nanmean(r[np.isfinite(r)] > 0)),
                           "universe": float(np.nanmean(b)), "excess_vs_universe": bx["mean"], "ex_lo": bx["lo"], "ex_hi": bx["hi"],
                           "ex_p": bx["p_le0"], "index": float(np.nanmean(mk)), "excess_vs_index": bm["mean"], "ix_lo": bm["lo"],
                           "ix_hi": bm["hi"], "ix_p": bm["p_le0"], **top1_comparison(D, r - b, tr["t"].to_numpy(), k)}
                    if f"base_fwd{k}_vq" in tr:                  # stocks of the same volatility quintile on the same day
                        bv = st.boot_mean(r - tr[f"base_fwd{k}_vq"].to_numpy(dtype=np.float64), m, D.n_months)
                        row.update({"excess_vs_same_vol": bv["mean"], "vq_lo": bv["lo"], "vq_hi": bv["hi"], "vq_p": bv["p_le0"]})
                    rows.append(row)
    return pd.DataFrame(rows)


def trade_detail(D: Data, keys) -> pd.DataFrame:
    """Stop-outs and holding periods of the planned test's trades (arm A, own regime). From the second session
    on, a stock that opens beyond its stop is sold at that open (`screenbt.sim`), so the stop is not a floor
    under the loss; `gap_share_of_stops` and `gap_stop_mean` show how often and at what cost that happened."""
    rows = []
    for key in keys:
        arm = default_arm(key)
        tr, _ = primary_trades(D, key, arm)
        r = tr[arm.ret].to_numpy(dtype=np.float64)
        ok = np.isfinite(r)
        stop = ok & (tr[arm.reason].to_numpy() == STOP)
        gap = stop & tr[f"gapx_{arm.tag}"].fillna(False).to_numpy(dtype=bool)
        hold = tr[arm.hold].to_numpy(dtype=np.float64)[ok]
        worst_at = int(np.where(ok, r, np.inf).argmin())
        rows.append({"scenario": key, "n_trades": int(ok.sum()), "n_stops": int(stop.sum()),
                     "stop_mean": float(r[stop].mean()) if stop.any() else np.nan,
                     "gap_share_of_stops": float(gap.sum() / stop.sum()) if stop.any() else np.nan,
                     "gap_stop_mean": float(r[gap].mean()) if gap.any() else np.nan,
                     "p01": float(np.percentile(r[ok], 1)), "worst": float(r[ok].min()),
                     "worst_year": int(pd.Timestamp(tr["date"].iloc[worst_at]).year),
                     "share_below_m20": float((r[ok] < -0.20).mean()),
                     "hold_mean": float(hold.mean()), "hold_median": float(np.median(hold)),
                     "hold_p75": float(np.percentile(hold, 75)), "share_hold_le5": float((hold <= 5).mean())})
    return pd.DataFrame(rows)


def top1_comparison(D: Data, ex: np.ndarray, t: np.ndarray, k: int, n_draws: int = N_TOP1_DRAWS, seed: int = 5) -> dict:
    """How much of the picks' k-session excess rests on their best 1 %, like for like. Returns over months are so
    right-skewed that the best 1 % of *any* set of stocks carries more than its whole mean excess, so the picks
    are set against random strict-universe stocks bought on the same days in the same numbers (drawn with
    replacement, `n_draws` sets). Returned: the mean excess of the picks' best 1 % and of their other 99 %, and
    the same two means averaged over the random sets, with the 2.5 % and 97.5 % points of the random sets'
    other-99 % mean."""
    ex, t = np.asarray(ex, dtype=np.float64), np.asarray(t, dtype=np.int64)
    ok = np.isfinite(ex)
    ex, t = ex[ok], t[ok]
    out = {"top1_mean": np.nan, "without_top1": np.nan, "rand_top1_mean": np.nan, "rand_without_top1": np.nan,
           "rand_wo_lo": np.nan, "rand_wo_hi": np.nan}
    n = len(ex)
    if n < 2:
        return out
    n1 = max(int(np.ceil(n / 100.0)), 1)
    s = np.sort(ex)[::-1]
    out["top1_mean"], out["without_top1"] = float(s[:n1].mean()), float(s[n1:].mean())
    u = D.universe_forward(k)
    if u is None:
        return out
    val, ptr = u
    size = ptr[t + 1] - ptr[t]
    if (size == 0).any():
        return out
    base = D.base[f"base_fwd{k}"].to_numpy(dtype=np.float64)[t]
    rng = np.random.default_rng(seed)
    idx = ptr[t][None, :] + np.floor(rng.random((n_draws, n)) * size[None, :]).astype(np.int64)
    rx = -np.sort(-(val[idx].astype(np.float64) - base[None, :]), axis=1)          # each row sorted, best first
    top, rest = rx[:, :n1].mean(axis=1), rx[:, n1:].mean(axis=1)
    out.update({"rand_top1_mean": float(top.mean()), "rand_without_top1": float(rest.mean()),
                "rand_wo_lo": float(np.percentile(rest, 2.5)), "rand_wo_hi": float(np.percentile(rest, 97.5))})
    return out


def recent(D: Data, keys) -> pd.DataFrame:
    """The latest RECENT_MONTHS months of the window on their own: what somebody who started using a screen
    recently has seen (bracket trades of arm A, and the picks held 63 sessions without target or stop)."""
    rows = []
    for key in keys:
        arm = default_arm(key)
        for group in ("PRIMARY_RECENT", "ALL_RECENT"):
            df, sig = signal_rows(D, key, arm, group)
            days = D.group_days(key, group)
            row = {"scenario": key, "group": group, "from": D.dates[D.t_recent].date(), "to": D.dates[D.t_end - 1].date(),
                   "sessions": int(days.sum()), **stats_row(D, take_trades(df, sig, arm), arm, int(sig.sum()))}
            held = take_trades(df, sig, replace(arm, ret="fwd63"), exit_idx=df["t"].to_numpy(dtype=np.int64) + 63)
            if len(held):
                r = held["fwd63"].to_numpy(dtype=np.float64)
                row.update({"fwd63_n": int(len(r)), "fwd63_mean": float(r.mean()), "fwd63_share_up": float((r > 0).mean()),
                            "fwd63_universe": float(held["base_fwd63"].mean()), "fwd63_index": float(held["mkt_fwd63"].mean())})
            rows.append(row)
    return pd.DataFrame(rows)


# ---- the prompts' own entry / exit rules, like for like ----------------------------------------------------
ALT_RULES = {"S00": [("w", "entry", "wait for 5 sessions without a new 20-session closing low, then buy the next open")],
             "S01": [("x", "exit", "exit on a close below the confirmed higher low"),
                     ("w", "entry", "day-limit entry at max(20-day MA, higher low)"),
                     ("wx", "entry+exit", "limit entry and higher-low exit together")],
             "S02": [("x", "exit", "exit on a close below the 200-day MA / the named 100-day MA")],
             "S03": [("x", "exit", "exit on a close below the pivot on above-average volume"),
                     ("xnv", "exit", "exit on any close below the pivot")],
             "S04": [("x", "exit", "exit on a close below the gap floor")]}
ENTRY_FILTERS = {"S02": ("turn", "entry only on a turn-signal day"),
                 "S03": ("buy_zone", "entry only inside the 5 % buy zone")}
# a wait does not drop a signal: the stock is bought later instead, so the screen traded with the wait (all of its
# trades) is set against the screen traded without it, with the same month draws
ENTRY_WAITS = {"S04": ("Be", "entry not before the second session after the reaction day (the same signals traded "
                             "with and without the wait)")}


def paired_arms(D: Data, keys, group="PRIMARY") -> pd.DataFrame:
    """Like-for-like test of the prompts' own entry and exit rules. The arm A trades of the group are held
    fixed and each alternative rule is applied to those same signals, so the baseline cancels out:
    `diff` = mean(alternative return - arm A return) over the trades the alternative also takes.
    Entry filters are tested the other way round: excess return of the arm A trades the filter keeps minus
    the excess of those it rejects. An entry wait (ENTRY_WAITS) is compared as a strategy: mean return of all
    trades with the wait minus mean return of all trades without it; `share_taken` is then the share of arm A
    trades that the wait affects (signals that come too early)."""
    rows = []
    for key in keys:
        a = default_arm(key)
        tr, _ = primary_trades(D, key, a, group)
        if len(tr) == 0:
            continue
        m = D.month[tr["t"].to_numpy()]
        ra = tr[a.ret].to_numpy(dtype=np.float64)
        ex = ra - tr[a.base].to_numpy(dtype=np.float64)
        rs_a, hold_a = tr[a.reason].to_numpy(), tr[a.hold].to_numpy(dtype=np.float64)
        for col, kind, label in [("cs", "exit", "stop on a closing basis (sold at the next open)")] + ALT_RULES.get(key, []):
            rb = tr[f"ret_{col}"].to_numpy(dtype=np.float64)
            ok = np.isfinite(rb) & np.isfinite(ra)
            if not ok.any():
                continue
            d = st.boot_mean((rb - ra)[ok], m[ok], D.n_months)
            rs_b = tr[f"reason_{col}"].to_numpy()
            rows.append({"scenario": key, "group": group, "kind": kind, "rule": label, "n_base": int(len(tr)),
                         "n_taken": int(ok.sum()), "share_taken": float(ok.mean()),
                         "a_mean_taken": float(ra[ok].mean()),
                         "a_mean_not_taken": float(ra[~ok].mean()) if (~ok).any() else np.nan,
                         "alt_mean": float(rb[ok].mean()), "diff": d["mean"], "diff_lo": d["lo"], "diff_hi": d["hi"],
                         "p_le0": d["p_le0"], "a_target": float((rs_a[ok] == 2).mean()),
                         "alt_target": float((rs_b[ok] == 2).mean()), "alt_stop": float((rs_b[ok] == 1).mean()),
                         "alt_invalid": float((rs_b[ok] == 4).mean()), "a_hold": float(hold_a[ok].mean()),
                         "alt_hold": float(tr[f"hold_{col}"].to_numpy(dtype=np.float64)[ok].mean())})
        if key in ENTRY_FILTERS:
            rule, label = ENTRY_FILTERS[key]
            keep = signal_mask(tr, key, rule)
            if keep.any() and (~keep).any():
                d = st.boot_diff(ex[keep], m[keep], ex[~keep], m[~keep], D.n_months)
                rows.append({"scenario": key, "group": group, "kind": "entry filter", "rule": label, "n_base": int(len(tr)),
                             "n_taken": int(keep.sum()), "share_taken": float(keep.mean()),
                             "a_mean_taken": float(ra[keep].mean()), "a_mean_not_taken": float(ra[~keep].mean()),
                             "alt_mean": float(ra[keep].mean()), "diff": d["diff"], "diff_lo": d["lo"], "diff_hi": d["hi"],
                             "p_le0": d["p_le0"], "a_target": float((rs_a[~keep] == 2).mean()),
                             "alt_target": float((rs_a[keep] == 2).mean()), "alt_stop": float((rs_a[keep] == 1).mean()),
                             "alt_invalid": 0.0, "a_hold": float(hold_a[~keep].mean()), "alt_hold": float(hold_a[keep].mean())})
        if key in ENTRY_WAITS:
            arm_id, label = ENTRY_WAITS[key]
            b = next(x for x in arms(key) if x.key == arm_id)
            trb, _ = primary_trades(D, key, b, group)
            if len(trb):
                rb = trb[b.ret].to_numpy(dtype=np.float64)
                rs_b = trb[b.reason].to_numpy()
                early = ~signal_mask(tr, key, b.signal)
                d = st.boot_diff(rb, D.month[trb["t"].to_numpy()], ra, m, D.n_months)
                rows.append({"scenario": key, "group": group, "kind": "entry wait", "rule": label, "n_base": int(len(tr)),
                             "n_taken": int(len(trb)), "share_taken": float(early.mean()),
                             "a_mean_taken": float(ra.mean()), "a_mean_not_taken": float(ra[early].mean()) if early.any() else np.nan,
                             "alt_mean": float(rb.mean()), "diff": d["diff"], "diff_lo": d["lo"], "diff_hi": d["hi"],
                             "p_le0": d["p_le0"], "a_target": float((rs_a == TARGET).mean()),
                             "alt_target": float((rs_b == TARGET).mean()), "alt_stop": float((rs_b == STOP).mean()),
                             "alt_invalid": 0.0, "a_hold": float(hold_a.mean()),
                             "alt_hold": float(trb[b.hold].to_numpy(dtype=np.float64).mean())})
    return pd.DataFrame(rows)


def family_test(D: Data, keys=("S01", "S02", "S03", "S04")) -> pd.DataFrame:
    """One joint question for the new prompts: is the selection edge of their technical modules (arm A, each
    in its own regime) above zero on average? Signal months are resampled jointly for all scenarios, so the
    dependence between them is kept. Exploratory: the pre-specified tests are the per-scenario ones."""
    nm = D.n_months
    S: dict[str, dict[str, tuple[np.ndarray, np.ndarray]]] = {"excess": {}, "hit_edge": {}, "stop_edge": {}, "other_edge": {}}
    for key in keys:
        arm = default_arm(key)
        tr, _ = primary_trades(D, key, arm)
        m = D.month[tr["t"].to_numpy()]
        ex = (tr[arm.ret] - tr[arm.base]).to_numpy(dtype=np.float64)
        S["excess"][key] = st._month_sums(ex, m, nm)
        he = hit_edge_values(D, tr, arm)
        S["hit_edge"][key] = st._month_sums(he, m, nm)
        se = stop_edge_values(D, tr, arm)
        if se is not None:                                   # exits by time or delisting: what is left of 100 %
            S["stop_edge"][key] = st._month_sums(se, m, nm)
            S["other_edge"][key] = st._month_sums(-(he + se), m, nm)
    S = {k: v for k, v in S.items() if len(v) == len(keys)}
    idx = st._block_index(nm, st.BLOCK_MONTHS, st.N_BOOT, np.random.default_rng(11))
    rows = []
    for measure, parts in S.items():
        full = {k: s.sum() / c.sum() for k, (s, c) in parts.items()}
        with np.errstate(invalid="ignore", divide="ignore"):
            boot = {k: np.where(c[idx].sum(axis=1) > 0, s[idx].sum(axis=1) / c[idx].sum(axis=1), np.nan) for k, (s, c) in parts.items()}
        eq = np.nanmean(np.vstack(list(boot.values())), axis=0)
        ps = sum(s for s, _ in parts.values())
        pc = sum(c for _, c in parts.values())
        pooled = ps[idx].sum(axis=1) / np.maximum(pc[idx].sum(axis=1), 1)
        for name, point, b in (("equal weight per scenario", float(np.mean(list(full.values()))), eq),
                               ("pooled per trade", float(ps.sum() / pc.sum()), pooled)):
            b = b[np.isfinite(b)]
            rows.append({"scenarios": "+".join(keys), "measure": measure, "weighting": name, "n_trades": int(pc.sum()),
                         "estimate": point, "lo": float(np.percentile(b, 2.5)), "hi": float(np.percentile(b, 97.5)),
                         "p_le0": float((b <= 0).mean())})
    return pd.DataFrame(rows)


# ---- does the regime gate matter? ---------------------------------------------------------------------
def regime_fit(D: Data, keys) -> pd.DataFrame:
    """Each screen inside the regime it names as its own versus the same screen on all other sessions
    (S04: inside versus outside earnings season; trades de-overlapped inside each group).
    `diff` = own regime minus elsewhere, months resampled jointly."""
    rows = []
    for key in keys:
        arm = default_arm(key)
        ta, _ = primary_trades(D, key, arm, "PRIMARY")
        tb, _ = primary_trades(D, key, arm, "ELSEWHERE")
        if len(ta) == 0 or len(tb) == 0:
            continue
        own = "+".join(PRIMARY[key]) if len(PRIMARY[key]) < 4 else "any regime"
        own += ", earnings season" if key in SEASON_ONLY else ""
        ma, mb = D.month[ta["t"].to_numpy()], D.month[tb["t"].to_numpy()]
        ra, rb = ta[arm.ret].to_numpy(dtype=np.float64), tb[arm.ret].to_numpy(dtype=np.float64)
        for measure, xa, xb in (("mean return per trade", ra, rb),
                                ("excess over the same-day universe", ra - ta[arm.base].to_numpy(dtype=np.float64),
                                 rb - tb[arm.base].to_numpy(dtype=np.float64)),
                                ("target-hit rate", (ta[arm.reason].to_numpy() == TARGET).astype(np.float64),
                                 (tb[arm.reason].to_numpy() == TARGET).astype(np.float64)),
                                ("target-hit rate minus the universe's", hit_edge_values(D, ta, arm), hit_edge_values(D, tb, arm))):
            d = st.boot_diff(xa, ma, xb, mb, D.n_months)
            rows.append({"scenario": key, "own_regime": own, "measure": measure, "n_own": int(len(ta)),
                         "n_elsewhere": int(len(tb)), "own": float(np.nanmean(xa)), "elsewhere": float(np.nanmean(xb)),
                         "diff": d["diff"], "diff_lo": d["lo"], "diff_hi": d["hi"], "p_le0": d["p_le0"]})
    return pd.DataFrame(rows)


# ---- sensitivities -------------------------------------------------------------------------------------
def sensitivities(D: Data, keys, group="PRIMARY") -> pd.DataFrame:
    """Arm A of each screen under other conventions. None of these rows is a test: the pre-specified row is the
    base case, and the others show how far the result moves when a convention changes."""
    rows = []
    # columns that an override leaves stale: the hit-rate comparison (another baseline than the universe's own
    # target rate), or every exit-reason statistic (results changed, stored reasons did not)
    hit_cols = ("hit_edge", "base_target", "hit_lo", "hit_hi", "hit_p", "day_base_target", "mo_base_target")
    rate_cols = hit_cols + ("target", "stop", "time", "breakeven", "avg_target", "avg_stop", "avg_other", "day_target", "mo_target")

    def add(key, kind, name, s, blank: tuple = ()):
        rows.append({"scenario": key, "group": group, "kind": kind, "variant": name,
                     **{k: (np.nan if k in blank else v) for k, v in s.items()}})

    for key in keys:
        arm = default_arm(key)
        tag = TAG[key]
        df, sig = signal_rows(D, key, arm, group)
        n = int(sig.sum())
        tr = take_trades(df, sig, arm)
        add(key, "base", "base case", stats_row(D, tr, arm, n))
        r = tr[arm.ret].to_numpy(dtype=np.float64)

        # ---- how signals become trades
        add(key, "trade counting", "every signal day (no one-position-per-stock rule)",
            stats_row(D, take_trades(df, sig, arm, deoverlap=False), arm, n))
        add(key, "trade counting", f"no new position in a stock for {COOL_DOWN} sessions after a stop",
            stats_row(D, take_trades(df, sig, arm, cool=COOL_DOWN), arm, n))
        ep = D.episode_ids(key, group)
        if ep.max() >= 1 and len(PRIMARY[key]) == 1:
            dfe = df.assign(_episode=ep[df["t"].to_numpy()])
            add(key, "trade counting", "first signal of each stock in each regime episode",
                stats_row(D, take_trades(dfe, sig, replace(arm, once="_episode")), arm, n))

        # ---- how the regime table is read
        base_days = D.group_days(key, group)
        if group == "PRIMARY":
            for g, name in (("PRIMARY_NO_GAP", "without the sessions the regime table leaves unassigned (index above its 200-day MA, "
                                               "VIX > 25, slope not flat)"),
                            ("PRIMARY_NO_VIX25", "without every session above the 200-day MA with VIX > 25"),
                            ("PRIMARY_FLAT_R3", "regime: a flat 200-day slope overrides R1 / R2 (alternative reading of the R3 row)")):
                if (D.group_days(key, g) != base_days).any():
                    trg, ng = primary_trades(D, key, arm, g)
                    add(key, "regime reading", name, stats_row(D, trg, arm, ng))
        if key in ("S00", "S01"):
            for g, name in (("R1_LAST30", "regime = an R1 session among the last 30 sessions"),
                            ("POST_R1", "regime = R1 among the last 30 sessions but not today")):
                trg, ng = primary_trades(D, key, arm, g)
                add(key, "regime reading", name, stats_row(D, trg, arm, ng))
            # the trades of the row above (R1 among the last 30 sessions, not today) split by the state of the
            # index on the signal day, so that the parts add up to it; the last two parts use what the index did
            # next and only describe the result
            trp, _ = primary_trades(D, key, arm, "POST_R1")
            tp = trp["t"].to_numpy()
            reg = D.regime[tp]
            r34 = (reg == "R3") | (reg == "R4")
            again = D.below200_within(30)[tp]
            for name, m in (("after a panic, split: index still below its 200-day MA (R2)", reg == "R2"),
                            ("after a panic, split: index back above its 200-day MA (R3 or R4)", r34),
                            ("after a panic, split: back above, and below it again within the next 30 sessions "
                             "(known only afterwards)", r34 & again),
                            ("after a panic, split: back above, and still above it for the next 30 sessions "
                             "(known only afterwards)", r34 & ~again)):
                if m.any():
                    add(key, "regime reading", name, stats_row(D, trp[m], arm))

        # ---- window
        if group == "PRIMARY":
            trg, ng = primary_trades(D, key, arm, "PRIMARY_CLEAN")
            add(key, "window", f"signals from {CLEAN_START[:7]} only (names delisted later are fully represented)",
                stats_row(D, trg, arm, ng))
        if key != "S04":
            tre, ne = primary_trades(D, key, arm, group, which="ext")
            add(key, "window", "extended window 2014-01..2018-02 (survivors only)", stats_row(D, tre, arm, ne))
        yr = D.year[tr["t"].to_numpy()]
        ex = r - tr[arm.base].to_numpy(dtype=np.float64)
        loo = {int(y): float(ex[yr != y].mean()) for y in np.unique(yr) if (yr != y).any()}
        if loo:
            ymin, ymax = min(loo, key=loo.get), max(loo, key=loo.get)
            hit = tr[arm.reason].to_numpy() == TARGET
            bse = tr[arm.base].to_numpy(dtype=np.float64)
            for y, lab in ((ymin, "lowest"), (ymax, "highest")):
                k = yr != y
                rows.append({"scenario": key, "group": group, "kind": "window", "variant": f"leave one year out: {lab} (without {y})",
                             "n_trades": int(k.sum()), "mean": float(r[k].mean()), "target": float(hit[k].mean()),
                             "base": float(np.nanmean(bse[k])), "excess": loo[y]})

        # ---- simulator conventions
        both = tr[f"both_{tag}"].to_numpy(dtype=bool)
        add(key, "simulator", f"stop and target inside one bar counted as target, baseline too ({float(both.mean()):.2%} of trades)",
            stats_row(D, tr, arm, ret=np.where(both, TP[tag] - 0.001, r), base=tr[f"base_{tag}_tf"].to_numpy()), blank=rate_cols)
        dl = (tr[arm.reason].to_numpy() == ENDED) & tr["end_distress"].to_numpy(dtype=bool)
        add(key, "simulator", f"distressed delistings at -100 % ({int(dl.sum())} trades)",
            stats_row(D, tr, arm, ret=np.where(dl, -1.0, r)))
        add(key, "simulator", "costs 30 bps round trip instead of 10 (baseline too)",
            stats_row(D, tr, arm, ret=r - 0.002, base=tr[arm.base].to_numpy() - 0.002))
        if f"base_{tag}_cap" in tr:
            add(key, "simulator", f"single outcomes capped at +/-{OUTCOME_CAP:.0%} (baseline too)",
                stats_row(D, tr, arm, ret=np.clip(r, -OUTCOME_CAP, OUTCOME_CAP), base=tr[f"base_{tag}_cap"].to_numpy()))

        # ---- universe and baseline
        la = replace(arm, base=arm.base + "_lenient")
        dfl, sigl = signal_rows(D, key, la, group, universe="lenient")
        add(key, "universe / baseline", "lenient universe (unknown market cap admitted)",
            stats_row(D, take_trades(dfl, sigl, la), la, int(sigl.sum())), blank=hit_cols)
        if f"base_{tag}_vq" in tr:
            add(key, "universe / baseline", "baseline = stocks of the same volatility quintile on the day",
                stats_row(D, tr, arm, base=tr[f"base_{tag}_vq"].to_numpy()), blank=hit_cols)
        if "base_trend" in tr:
            add(key, "universe / baseline", "baseline = universe stocks in an intact uptrend (close above the 200-day MA, "
                "50-day above the 200-day)", stats_row(D, tr, arm, base=tr["base_trend"].to_numpy()), blank=hit_cols)
    return pd.DataFrame(rows)


def variants(D: Data) -> pd.DataFrame:
    """Alternative readings of rules the prompts leave undefined."""
    rows = []
    for key, table, label in (("S02", "S02", "pullback = sessions since the 52-week high (default)"),
                              ("S02", "S02_B", "pullback = current run of closes below the 50-day MA"),
                              ("S02", "S02_D", "pullback = sessions since the highest high of the last 50"),
                              ("S03", "S03", "8-week base = swing-high base (default)"),
                              ("S03", "S03_window", "8-week base = close above the high of the prior 40 sessions"),
                              ("S03", "S03_none", "52-week-high breakouts only"),
                              ("S04", "S04", "revision test on the latest snapshot visible on the signal day (default, point in time)"),
                              ("S04", "S04_h", "revision visible nine sessions after the reaction day and treated as known on it (hindsight: upper bound)")):
        if not (D.dir / f"events_{table}.parquet").exists():
            continue
        for arm in arms(key):
            if arm.key not in ("A", "B", "Be"):
                continue
            tr, n = primary_trades(D, key, arm, "PRIMARY", table=table)
            rows.append({"scenario": key, "reading": label, "arm": arm.key, **stats_row(D, tr, arm, n)})
    return pd.DataFrame(rows)


def s04_extras(D: Data) -> pd.DataFrame:
    """S04: where inside the 10-session window the entry happens, and how large the surprise was. (No signal
    can fall on the reaction day itself: the revision test needs the next weekly consensus snapshot.)"""
    key = "S04"
    arm = default_arm(key)
    tr, _ = primary_trades(D, key, arm)
    rows = []
    if len(tr) == 0:
        return pd.DataFrame(rows)
    k = tr["x_k"].to_numpy(dtype=np.float64)
    for lo, hi, name in ((0, 1, "0-1 sessions after the reaction day"), (2, 4, "2-4 sessions after"), (5, 9, "5-9 sessions after")):
        sub = tr[(k >= lo) & (k <= hi)]
        rows.append({"cut": "sessions since the reaction day", "bucket": name, **stats_row(D, sub, arm)})
    s = tr["x_surprise"].to_numpy(dtype=np.float64)
    parts = {}
    for lo, hi in ((0.05, 0.10), (0.10, 0.25), (0.25, 0.50), (0.50, np.inf)):
        name = f"{lo:.0%}..{hi:.0%}" if np.isfinite(hi) else f"> {lo:.0%}"
        parts[name] = tr[(s > lo) & (s <= hi)]
        rows.append({"cut": "EPS surprise", "bucket": name, **stats_row(D, parts[name], arm)})
    # the prompt ranks larger surprises higher ("larger surprises drift further"): smaller minus larger beats
    for label, x, y in (("beats of 5% to 10% minus beats above 50%", parts["5%..10%"], parts["> 50%"]),
                        ("beats of 5% to 25% minus beats above 25%", tr[(s > 0.05) & (s <= 0.25)], tr[s > 0.25])):
        d = _diff(D, x, y, arm)
        rows.append({"cut": "difference in excess", "bucket": label, "n_trades": len(x) + len(y),
                     "excess": d["diff"], "ex_lo": d["lo"], "ex_hi": d["hi"], "ex_p": d["p_le0"]})
    g = tr["x_gap"].to_numpy(dtype=np.float64)
    for lo, hi in ((0.03, 0.06), (0.06, 0.10), (0.10, np.inf)):
        sub = tr[(g >= lo) & (g < hi)]
        rows.append({"cut": "report-day gap", "bucket": f"{lo:.0%}..{hi:.0%}" if np.isfinite(hi) else f">= {lo:.0%}",
                     **stats_row(D, sub, arm)})
    return pd.DataFrame(rows)


def subset_rows(D: Data, key: str, cuts: dict, group="PRIMARY", arm: Arm | None = None,
                diffs: dict | None = None) -> list[dict]:
    """Each bucket is treated as a screen of its own: its signals are de-overlapped on their own (one open
    position per stock) and compared with the same date-matched baseline, so the bucket counts do not add up
    to the headline. `diffs` names pairs of buckets whose excess is compared (first minus second)."""
    arm = arm or default_arm(key)
    df, sig = signal_rows(D, key, arm, group)
    rows, sets = [], {}
    for cut, parts in cuts.items():
        for name, m in parts:
            mm = sig & np.asarray(m, dtype=bool)
            tr = take_trades(df, mm, arm)
            sets[name] = tr
            rows.append({"scenario": key, "group": group, "cut": cut, "bucket": name, "share_of_signals": float(mm.sum() / max(sig.sum(), 1)),
                         **stats_row(D, tr, arm, int(mm.sum()))})
    for label, (a, b) in (diffs or {}).items():
        d = _diff(D, sets[a], sets[b], arm)
        rows.append({"scenario": key, "group": group, "cut": "difference in excess", "bucket": label, "n_trades": len(sets[a]) + len(sets[b]),
                     "excess": d["diff"], "ex_lo": d["lo"], "ex_hi": d["hi"], "ex_p": d["p_le0"]})
    return rows


def s00_extras(D: Data) -> pd.DataFrame:
    """S00: the systemic-panic switch, and the stabilised entry like for like. On a panic day (index more than
    10 % below its 50-day MA) the prompt keeps names that are more than 25 % below their own 50-day MA, because
    "these lead the rebound"."""
    key = "S00"
    df = D.events(key)
    if len(df) == 0:
        return pd.DataFrame()
    panic = df["panic"].to_numpy(dtype=bool)
    fence = df["x_fence"].to_numpy(dtype=bool)
    # (no split by the length of the stabilisation wait: it is only known afterwards)
    cuts = {"systemic-panic switch": [("kept only because of the switch (more than 25 % below the 50-day MA on a panic day)", panic & fence),
                                      ("other picks on the same panic days", panic & ~fence),
                                      ("picks on R1 days without the switch", ~panic)]}
    rows = subset_rows(D, key, cuts)
    # the stabilised entry, like for like: the signals arm B trades, bought at the next open instead of waiting
    a, b = arms(key)[0], arms(key)[1]
    for g in ("PRIMARY", "ALL"):
        trb, n = primary_trades(D, key, b, g)
        if len(trb) == 0:
            continue
        e = entry_index(trb, b)
        rows.append({"scenario": key, "group": g, "cut": "stabilised entry", "bucket": "arm B: entry after the stabilisation wait",
                     "entered_outside_r1": float((D.regime[np.clip(e, 0, D.T - 1)] != "R1").mean()),
                     "mean_wait": float((e - trb["t"].to_numpy() - 1).mean()), **stats_row(D, trb, b, n)})
        rows.append({"scenario": key, "group": g, "cut": "stabilised entry", "bucket": "the same signals bought at the next open instead",
                     **stats_row(D, trb, a, n)})
        both = np.isfinite(trb[a.ret].to_numpy(dtype=np.float64))
        d = st.boot_mean((trb[b.ret] - trb[a.ret]).to_numpy(dtype=np.float64)[both], D.month[trb["t"].to_numpy()][both], D.n_months)
        rows.append({"scenario": key, "group": g, "cut": "stabilised entry", "bucket": "waiting minus next open, same signals (return per trade)",
                     "n_trades": int(both.sum()), "mean": d["mean"], "mean_lo": d["lo"], "mean_hi": d["hi"], "mean_p": d["p_le0"]})
    return pd.DataFrame(rows)


def s01_extras(D: Data) -> pd.DataFrame:
    """S01: the limit-entry arms against three baselines. A limit order fills below the open and only on a day
    the stock dips, so the universe bought at the open is not its counterpart; the placebo places the same
    order in every stock above its 20-day MA (with and without the screen's own signals among them)."""
    key = "S01"
    rows = []
    for arm in arms(key):
        if arm.key not in ("Be", "B"):
            continue
        for g in ("PRIMARY", "SECONDARY"):
            tr, n = primary_trades(D, key, arm, g)
            if len(tr) == 0:
                continue
            col = arm.base                                    # base_w / base_wx
            for name, base, bt in (("placebo: the same order in every stock above its 20-day MA", col, f"{col}_target"),
                                   ("placebo without the screen's own signals", f"{col}_ex", f"{col}_ex_target"),
                                   ("universe bought at the open of the fill day (not like for like)", "base_12_8", None)):
                if base not in tr:
                    continue
                a2 = replace(arm, base=base, base_target=bt, plain=None, plain_base=None)
                s = stats_row(D, tr, a2, n)
                if bt is None:
                    s = {k: (np.nan if k in ("hit_edge", "base_target", "hit_lo", "hit_hi", "hit_p") else v) for k, v in s.items()}
                rows.append({"scenario": key, "arm": arm.key, "group": g, "baseline": name, **s})
    return pd.DataFrame(rows)


def s02_extras(D: Data) -> pd.DataFrame:
    """S02: every arm against the uptrend population (universe stocks with the close above the 200-day MA and
    the 50-day above the 200-day - the screen's own first gate) instead of the whole universe."""
    key = "S02"
    rows = []
    for arm in arms(key):
        tr, n = primary_trades(D, key, arm)
        if len(tr) == 0 or "base_trend" not in tr:
            continue
        if arm.plain is None:
            cands = (("whole universe, plain bracket", arm.base), ("uptrend stocks, plain bracket", "base_trend"))
        else:
            cands = (("uptrend stocks, same moving-average exit", arm.base), ("whole universe, plain bracket (mixes selection and exit)", "base_12_8"))
        for name, base in cands:
            a2 = replace(arm, base=base, base_target=arm.base_target if base == arm.base else None)
            s = stats_row(D, tr, a2, n)
            if base != arm.base:
                s = {k: (np.nan if k in ("hit_edge", "base_target", "hit_lo", "hit_hi", "hit_p") else v) for k, v in s.items()}
            rows.append({"scenario": key, "arm": arm.key, "arm_label": arm.label, "group": "PRIMARY", "baseline": name, **s})
    return pd.DataFrame(rows)


def s03_extras(D: Data) -> pd.DataFrame:
    """S03: what kind of "breakout" the passers are. The gate sentence admits every close at a new 52-week
    high; the design note and the Stage 1 columns (base length, base depth) describe a breakout from a base."""
    key = "S03"
    df = D.events(key)
    if len(df) == 0:
        return pd.DataFrame()
    leg_b = df["x_leg_b"].to_numpy(dtype=np.float64) == 1
    blen = df["x_base_len"].to_numpy(dtype=np.float64)
    gap = df["x_prev_brk_gap"].to_numpy(dtype=np.float64)
    ext = df["x_ext"].to_numpy(dtype=np.float64)
    age = df["t"].to_numpy(dtype=np.float64) - df["x_brk_idx"].to_numpy(dtype=np.float64)
    late = df["x_late_stage"].to_numpy(dtype=bool)
    nh = df["x_ref_new_high"].to_numpy(dtype=bool) if "x_ref_new_high" in df else ~leg_b
    cont = "new 52-week high, previous high less than 8 weeks old (continuation)"
    based = "breakout from a base of 8 weeks or more (either leg)"
    cuts = {"kind of breakout": [(cont, ~leg_b & (blen < 40)),
                                 ("new 52-week high, previous high at most 5 sessions old", ~leg_b & (blen <= 5)),
                                 (based, leg_b | (blen >= 40)),
                                 ("base breakout that is also a new 52-week-high close", (leg_b & nh) | (~leg_b & (blen >= 40))),
                                 ("base breakout below the 52-week high", leg_b & ~nh),
                                 ("no other breakout day in the 40 sessions before", gap >= 40)],
            "late-stage tag (4th or later base, proxy)": [("early (1st-3rd)", ~late), ("late (4th+)", late)],
            "extension above the pivot at the signal": [("0-2 %", ext <= 0.02), ("2-5 %", (ext > 0.02) & (ext <= 0.05)),
                                                        ("5-10 %", ext > 0.05)],
            "sessions since the breakout day": [("0 (breakout day)", age == 0), ("1-4", (age >= 1) & (age <= 4)), ("5-9", age >= 5)]}
    return pd.DataFrame(subset_rows(D, key, cuts, diffs={"continuation minus base of 8 weeks or more": (cont, based)}))


# ----------------------------------------------------------------------------------------------------
def main(run_dir: Path, out_dir: Path) -> None:
    D = Data(run_dir)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    keys = [k for k in NAMES if (D.dir / f"events_{k}.parquet").exists()]

    def save(name: str, df: pd.DataFrame) -> None:
        df.to_csv(out / f"{name}.csv", index=False, float_format="%.6g")
        print(f"{name}: {len(df)} rows", flush=True)

    save("regime_calendar", regime_calendar(D))
    save("baseline_by_regime", baseline_by_regime(D))
    save("regime_differences", regime_differences(D))
    save("primary_tests", primary_tests(D, keys))
    save("headline", headline(D, keys))
    save("recent", recent(D, keys))
    save("by_year", by_year(D, keys))
    save("by_episode", by_episode(D, keys))
    save("exclusions", exclusions(D, keys))
    items, buckets = scorecard(D, keys)
    save("scorecard_items", items)
    save("scorecard_buckets", buckets)
    save("fundamentals_overlay", fundamentals_overlay(D, keys))
    save("tier1_trades", tier1_trades(D, keys))
    save("funnel", funnel(D, keys))
    save("top_n", top_n(D, keys))
    save("forward_returns", forward_table(D, keys))
    save("trade_detail", trade_detail(D, keys))
    save("paired_arms", paired_arms(D, keys))
    save("family_test", family_test(D, tuple(k for k in keys if k != "S00")))
    save("regime_fit", regime_fit(D, keys))
    save("sensitivities", sensitivities(D, keys))
    save("variants", variants(D))
    if "S04" in keys:
        save("s04_gates", gates_s04(D))
        save("s04_extras", s04_extras(D))
    if "S03" in keys:
        save("s03_extras", s03_extras(D))
    if "S02" in keys:
        save("s02_extras", s02_extras(D))
    if "S01" in keys:
        save("s01_extras", s01_extras(D))
    if "S00" in keys:
        save("s00_extras", s00_extras(D))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
