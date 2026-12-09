"""Build the per-scenario event tables.

    python -m screenbt.run DATA_DIR OUT_DIR [--price-only] [--only=S03] [--fund=NAME]

For every scenario the table holds one row per *candidate* stock-day (inside the base universe and passing
the module's hard gates), with every exclusion flag, every scorecard item, the regime, the outcome of the
default bracket bought at the next open, the outcome under the prompt's own entry / exit wording, forward
returns, the date-matched universe baseline and the fundamentals known on that day. All results tables are
derived from these files by `screenbt.analysis`.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from . import indicators as ind
from . import market, sim, universe
from .config import OUTCOME_CAP, ROUND_TRIP_COST
from .features import Features
from .fundamentals import Fund
from .panel import Panel
from .scenarios import Context, s00, s01, s02, s03, s04

FIRST_SIGNAL = "2014-01-02"          # market caps (statements) are known for ~93 % of liquid names from 2014
FWD = (5, 21, 63, 126)
FUND_FIELDS = ["fcf_pos", "z_book", "total_liabilities", "lev_pass", "eps_cagr3", "eps_best", "eps_gaap_best", "de_cr",
               "margin_up", "classified", "financial", "net_debt", "ebitda_best", "nd_ebitda", "zrank", "z_vgm", "z_value", "z_growth",
               "z_momentum", "fy1", "fy2", "n_est", "rev13w", "rev4w", "last_beat"]


def log(t0, msg):
    print(f"[{time.time() - t0:6.0f}s] {msg}", flush=True)


class Run:
    def __init__(self, data_dir: Path, out_dir: Path, total_return: bool = True, fund_dir: str = "fund"):
        self.t0 = time.time()
        self.data_dir, self.out = Path(data_dir), Path(out_dir)
        self.out.mkdir(parents=True, exist_ok=True)
        full = Panel.load(self.data_dir / "panel", total_return=total_return)
        self.regime = market.regime_table(full, self.data_dir)
        j = full.col("SPY")
        self.mkt_close, self.mkt_open = full.close[:, j].copy(), full.open[:, j].copy()
        self.cols = universe.equity_columns(full)
        self.p = full.subset(self.cols)
        del full
        self.fund = Fund(self.data_dir / fund_dir)
        shares = np.asarray(self.fund["shares_best"])[:, self.cols]
        # price per share on the share basis of the statements (undoes the spin-off adjustment of the price)
        self.spin_f = np.asarray(self.fund["spinf"])[:, self.cols].astype(np.float32)
        self.U = universe.build_universe(self.p, shares, self.spin_f)
        del shares
        self.feat = Features(self.p)
        T, S = self.p.shape
        self.T, self.S = T, S
        self.t_first = int(np.searchsorted(self.p.dates.values, np.datetime64(FIRST_SIGNAL)))
        # earnings events with the equity-column index
        ev = self.fund.events()
        col_of = np.full(int(self.cols.max()) + 2, -1, dtype=np.int64)
        col_of[self.cols] = np.arange(S)
        sid = ev["sec_id"].to_numpy(dtype=np.int64)
        ev["sec"] = np.where((sid >= 0) & (sid < len(col_of)), col_of[np.clip(sid, 0, len(col_of) - 1)], -1)
        self.events = ev
        fund_small = {k: np.asarray(self.fund[k])[:, self.cols] for k in ("zrank", "rev13w")}
        self.ctx = Context(panel=self.p, feat=self.feat, regime=self.regime, mkt_close=self.mkt_close, fund=fund_small,
                           events=ev)
        log(self.t0, f"panel {self.p.shape}, universe ready")

    # ------------------------------------------------------------------ wide outcomes
    def wide(self, tp: float, sl: float) -> sim.WideResult:
        tag = f"wide_{int(round(tp * 100))}_{int(round(sl * 100))}"
        f = self.out / f"{tag}.npz"
        if f.exists():
            z = np.load(f)
            return sim.WideResult(ret=z["ret"], reason=z["reason"], hold=z["hold"], both=z["both"], gap=z["gap"])
        w = sim.bracket_wide(self.p, tp, sl)
        np.savez(f, ret=w.ret, reason=w.reason, hold=w.hold, both=w.both, gap=w.gap)
        log(self.t0, f"{tag} simulated")
        return w

    def forwards(self) -> dict[int, np.ndarray]:
        if not hasattr(self, "_fwd"):
            self._fwd = {k: sim.forward_return(self.p, k) for k in FWD}
        return self._fwd

    def market_forward(self, k: int) -> np.ndarray:
        T = self.T
        out = np.full(T, np.nan)
        out[:T - k] = self.mkt_close[k:] / self.mkt_open[1:T - k + 1] - 1.0
        return out

    # ------------------------------------------------------------------ daily baseline
    def baseline(self) -> pd.DataFrame:
        f = self.out / "baseline_daily.parquet"
        df = self.regime.copy()
        df.index.name = "date"
        df["t"] = np.arange(self.T)
        for name, mask in (("strict", self.U.strict), ("lenient", self.U.lenient)):
            df[f"n_{name}"] = mask.sum(axis=1)
        df["mkt_open"], df["mkt_close"] = self.mkt_open, self.mkt_close
        self.volq = self.vol_quintile()
        self.base_vq: dict[str, np.ndarray] = {}
        for tp, sl in ((0.12, 0.08), (0.15, 0.10)):
            w = self.wide(tp, sl)
            tag = f"{int(round(tp * 100))}_{int(round(sl * 100))}"
            for name, mask in (("strict", self.U.strict), ("lenient", self.U.lenient)):
                r = np.where(mask, w.ret, np.nan)
                df[f"base_{tag}_{name}"] = _rowmean(r)
                if name == "strict":
                    ok = mask & np.isfinite(w.ret)
                    n = np.maximum(ok.sum(axis=1), 1)
                    df[f"base_{tag}_target"] = (ok & (w.reason == sim.TARGET)).sum(axis=1) / n
                    df[f"base_{tag}_stop"] = (ok & (w.reason == sim.STOP)).sum(axis=1) / n
                    df[f"base_{tag}_win"] = (ok & (w.ret > 0)).sum(axis=1) / n
                    df[f"base_{tag}_n"] = ok.sum(axis=1)
                    # sensitivity: stop and target inside one bar resolved in favour of the target
                    df[f"base_{tag}_tf"] = _rowmean(np.where(mask, np.where(w.both, tp - ROUND_TRIP_COST, w.ret), np.nan))
                    # sensitivity: outcomes capped (bad prints and unadjusted distributions end up in the tails)
                    df[f"base_{tag}_cap"] = _rowmean(np.where(mask, np.clip(w.ret, -OUTCOME_CAP, OUTCOME_CAP), np.nan))
            bq = np.full((self.T, 5), np.nan)
            for q in range(5):
                bq[:, q] = _rowmean(np.where(self.U.strict & (self.volq == q), w.ret, np.nan))
                df[f"base_{tag}_vq{q}"] = bq[:, q]
            self.base_vq[tag] = bq
            del w
        self.base_fwd_vq: dict[int, np.ndarray] = {}
        rag: dict[str, np.ndarray] = {}
        for k, fw in self.forwards().items():
            df[f"base_fwd{k}"] = _rowmean(np.where(self.U.strict, fw, np.nan))
            rag[f"fwd{k}_val"], rag[f"fwd{k}_ptr"] = ragged_rows(self.U.strict, fw)
            df[f"mkt_fwd{k}"] = self.market_forward(k)
            bq = np.full((self.T, 5), np.nan)
            for q in range(5):
                bq[:, q] = _rowmean(np.where(self.U.strict & (self.volq == q), fw, np.nan))
                df[f"base_fwd{k}_vq{q}"] = bq[:, q]
            self.base_fwd_vq[k] = bq
        # every strict-universe stock's forward return, session by session: the random same-day stocks that the
        # forward table compares the picks' best 1 % with (analysis.top1_comparison) are drawn from here
        np.savez(self.out / "universe_fwd.npz", **rag)
        df.reset_index().to_parquet(f, index=False)
        log(self.t0, "baseline table written")
        return df

    def vol_quintile(self) -> np.ndarray:
        """Quintile (0 = calmest) of the 60-session volatility of daily returns, with break points taken from
        the strict universe of the day; -1 where the volatility is unknown."""
        c = self.p.close
        with np.errstate(invalid="ignore", divide="ignore"):
            r = pd.DataFrame(c / ind.shift(c, 1) - 1.0)
        vol = r.rolling(60, min_periods=40).std(ddof=1).to_numpy(dtype=np.float32)
        del r
        q = np.full(vol.shape, -1, dtype=np.int8)
        for t in range(self.T):
            v = vol[t]
            m = self.U.strict[t] & np.isfinite(v)
            if m.sum() < 50:
                continue
            brk = np.percentile(v[m], [20, 40, 60, 80])
            qq = np.searchsorted(brk, v, side="left").astype(np.int8)
            qq[~np.isfinite(v)] = -1
            q[t] = qq
        self.vol60 = vol
        return q

    # ------------------------------------------------------------------ fundamentals at event rows
    def fundamentals_at(self, t: np.ndarray, sec: np.ndarray) -> pd.DataFrame:
        out = {}
        full_cols = self.cols[sec]
        order = np.lexsort((full_cols, t))                     # sorted access is friendlier to the memory maps
        for k in FUND_FIELDS:
            arr = self.fund[k]
            v = np.empty(len(t), dtype=np.float32)
            v[order] = arr[t[order], full_cols[order]]
            out[k] = v
        df = pd.DataFrame(out)
        mcap = self.U.mcap[t, sec].astype(np.float64)
        px = self.p.px_close[t, sec] * self.spin_f[t, sec]
        with np.errstate(invalid="ignore", divide="ignore"):
            df["altman_z"] = df["z_book"] + 0.6 * mcap / df["total_liabilities"].astype(np.float64)
            df["pe_ttm"] = np.where(df["eps_gaap_best"] > 0, px / df["eps_gaap_best"], np.nan)
            df["fwd_pe"] = np.where(df["fy1"] > 0, px / df["fy1"], np.nan)
            g = (df["fy2"] / df["fy1"] - 1.0) * 100.0
            df["peg_proxy"] = np.where((df["fy1"] > 0) & (g > 0), df["fwd_pe"] / g, np.nan)
            df["ev_ebitda"] = np.where(df["ebitda_best"] > 0, (mcap + df["net_debt"]) / df["ebitda_best"], np.nan)
        for k in ("ev_pct", "ev_ma3_ratio", "ebitda_up", "sharpe3y", "ret3y", "days_to_earn", "mom6", "mom12"):
            if k in self.wide_fund:
                df[k] = self.wide_fund[k][t, sec]
        return df

    def build_wide_fund(self) -> None:
        """Arrays that need the daily market cap or the price history: EV/EBITDA against its own 5-year
        monthly history, 3-year weekly Sharpe ratio, 3-year return, days to the next earnings date."""
        p, T, S = self.p, self.T, self.S
        wf: dict[str, np.ndarray] = {}
        nd = np.asarray(self.fund["net_debt"])[:, self.cols]
        eb = np.asarray(self.fund["ebitda_best"])[:, self.cols]
        with np.errstate(invalid="ignore", divide="ignore"):
            evx = np.where(eb > 0, (self.U.mcap + nd) / eb, np.nan).astype(np.float32)
            wf["ebitda_up"] = (eb > ind.shift(eb.astype(np.float64), 252)).astype(np.float32)
            wf["ebitda_up"][~np.isfinite(ind.shift(eb.astype(np.float64), 252))] = np.nan
        del nd, eb
        # month-end samples
        per = p.dates.to_period("M")
        last = np.flatnonzero(np.r_[per[1:] != per[:-1], True])
        me = evx[last]                                           # [M, S]
        m_of_t = np.searchsorted(last, np.arange(T), side="left")     # month-ends strictly before t: indices < m_of_t
        pct = np.full((T, S), np.nan, dtype=np.float32)
        ma3 = np.full((T, S), np.nan, dtype=np.float32)
        for m in range(len(last)):
            rows = np.flatnonzero(m_of_t == m)
            if m < 36 or len(rows) == 0:
                continue
            h5 = me[max(0, m - 60):m]                             # up to 60 month-ends before the current month
            h3 = me[m - 36:m]
            n5 = np.isfinite(h5).sum(axis=0)
            cur = evx[rows]                                       # [r, S]
            with np.errstate(invalid="ignore"):
                below = (h5[None, :, :] < cur[:, None, :]).sum(axis=1)
                pc = below / np.maximum(n5, 1)[None, :]
                pc[:, n5 < 36] = np.nan
                pc[~np.isfinite(cur)] = np.nan
                pct[rows] = pc
                m3 = np.nanmean(h3, axis=0)
                m3[np.isfinite(h3).sum(axis=0) < 24] = np.nan
                ma3[rows] = cur / m3[None, :]
        wf["ev_pct"], wf["ev_ma3_ratio"] = pct, ma3
        del evx, me
        # 3-year weekly Sharpe (5-session returns sampled every 5 sessions, 156 of them) and 3-year return
        c = p.close
        with np.errstate(invalid="ignore", divide="ignore"):
            r5 = c / ind.shift(c, 5) - 1.0
            wf["ret3y"] = (c / ind.shift(c, 756) - 1.0).astype(np.float32)
        try:
            tb = pd.read_csv(self.data_dir / "dolt_rates" / "us_treasury.csv", parse_dates=["date"]).set_index("date")["3_month"]
            rf = (tb.reindex(p.dates).ffill().to_numpy() / 100.0) / 52.0
        except FileNotFoundError:
            rf = np.zeros(T)
        sh = np.full((T, S), np.nan, dtype=np.float32)
        for res in range(5):
            rows = np.arange(res, T, 5)
            x = pd.DataFrame(r5[rows])
            mu = x.rolling(156, min_periods=156).mean().to_numpy()
            sd = x.rolling(156, min_periods=156).std(ddof=1).to_numpy()
            with np.errstate(invalid="ignore", divide="ignore"):
                sh[rows] = (np.sqrt(52.0) * (mu - rf[rows][:, None]) / sd).astype(np.float32)
        wf["sharpe3y"] = sh
        # 6- and 12-month return relative to the index (ranking factor "Momentum" of S02 / S03)
        mk = self.mkt_close
        for name, n in (("mom6", 126), ("mom12", 252)):
            with np.errstate(invalid="ignore", divide="ignore"):
                rel = (c / ind.shift(c, n)) / (mk / np.r_[np.full(n, np.nan), mk[:-n]])[:, None] - 1.0
            wf[name] = rel.astype(np.float32)
        # calendar days to the next earnings date as it can be expected on the day: 91 days after the latest
        # report (the calendar's own future dates are final dates and would be hindsight)
        dte = np.full((T, S), np.nan, dtype=np.float32)
        ev = self.events[self.events["sec"] >= 0]
        dnum = p.dates.values.astype("datetime64[D]").astype(np.int64)
        for s_, grp in ev.groupby("sec"):
            ed = np.sort(grp["date"].values.astype("datetime64[D]").astype(np.int64))
            pos = np.searchsorted(ed, dnum, side="right") - 1          # latest report on or before the day
            ok = pos >= 0
            since = dnum[ok] - ed[pos[ok]]
            v = np.full(T, np.nan, dtype=np.float32)
            v[ok] = np.where(since <= 120, np.maximum(91 - since, 0), np.nan).astype(np.float32)
            dte[:, s_] = v
        wf["days_to_earn"] = dte
        self.wide_fund = wf
        log(self.t0, "valuation-history / Sharpe / earnings-date arrays ready")

    # ------------------------------------------------------------------ event table
    def event_table(self, sg, base: pd.DataFrame, extra_cols: dict | None = None) -> pd.DataFrame:
        p, U, T = self.p, self.U, self.T
        cand = sg.gate & U.base
        cand[: self.t_first] = False
        t, sec = np.nonzero(cand)
        df = pd.DataFrame({"t": t.astype(np.int32), "sec": sec.astype(np.int32)})
        df["date"] = p.dates.values[t]
        df["name"] = p.secs["name"].to_numpy()[sec]
        df["sec_id"] = p.secs["sec_id"].to_numpy()[sec]
        for c in ("regime", "above_vix25", "panic", "r1_last30", "vix", "above200"):
            df[c] = self.regime[c].to_numpy()[t]
        df["strict"] = U.strict[t, sec]
        df["lenient"] = U.lenient[t, sec]
        df["mcap"] = U.mcap[t, sec]
        df["adv90"] = U.adv90[t, sec]
        df["px"] = p.px_close[t, sec] * p.splitf[t, sec]              # unadjusted price on the day
        for k, v in sg.excl.items():
            df[k] = v[t, sec]
        df["pass"] = ~sg.excluded()[t, sec]
        for k, v in sg.score.items():
            df[k] = v[t, sec]
        df["score"] = sg.total_score()[t, sec]
        for k, v in sg.extra.items():
            df["x_" + k] = v[t, sec]
        # default bracket (bought at the next open), plus the other bracket for cross-reference
        for tp, sl in ((0.12, 0.08), (0.15, 0.10)):
            w = self.wide(tp, sl)
            tag = f"{int(round(tp * 100))}_{int(round(sl * 100))}"
            df[f"ret_{tag}"] = w.ret[t, sec]
            df[f"reason_{tag}"] = w.reason[t, sec]
            df[f"hold_{tag}"] = w.hold[t, sec]
            df[f"both_{tag}"] = w.both[t, sec]
            df[f"gapx_{tag}"] = w.gap[t, sec]
            df[f"base_{tag}"] = base[f"base_{tag}_strict"].to_numpy()[t]
            df[f"base_{tag}_lenient"] = base[f"base_{tag}_lenient"].to_numpy()[t]
            df[f"base_{tag}_tf"] = base[f"base_{tag}_tf"].to_numpy()[t]
            df[f"base_{tag}_cap"] = base[f"base_{tag}_cap"].to_numpy()[t]
            vq = self.volq[t, sec]
            df[f"base_{tag}_vq"] = np.where(vq >= 0, self.base_vq[tag][t, np.maximum(vq, 0)], np.nan)
            del w
        df["volq"] = self.volq[t, sec]
        df["vol60"] = self.vol60[t, sec]
        for k, fw in self.forwards().items():
            df[f"fwd{k}"] = fw[t, sec]
            df[f"base_fwd{k}"] = base[f"base_fwd{k}"].to_numpy()[t]
            df[f"mkt_fwd{k}"] = base[f"mkt_fwd{k}"].to_numpy()[t]
            vq = self.volq[t, sec]
            df[f"base_fwd{k}_vq"] = np.where(vq >= 0, self.base_fwd_vq[k][t, np.maximum(vq, 0)], np.nan)
        df = pd.concat([df, self.fundamentals_at(t, sec)], axis=1)
        # end-of-data exits: was the last price a collapse (possible bankruptcy) rather than a takeover?
        last_idx = p.secs["last"].to_numpy()[sec]
        lc = p.px_close[np.minimum(last_idx, T - 1), sec] * p.splitf[np.minimum(last_idx, T - 1), sec]
        hi60 = ind.rolling_max(np.where(np.isfinite(p.close), p.close, np.nan), 60, 1)
        with np.errstate(invalid="ignore", divide="ignore"):
            rel = p.close[np.minimum(last_idx, T - 1), sec] / hi60[np.maximum(np.minimum(last_idx, T - 1) - 1, 0), sec]
        df["end_distress"] = p.secs["ended"].to_numpy()[sec] & ((rel <= 0.6) | (lc < 1.0))
        # sensitivity arm: the stop works on a closing basis (a close at or below the stop sells at the next open)
        res = sim.bracket_events(p, sec, t + 1, sg.tp, sg.sl, close_stop=True)
        self.add_arm(df, "cs", res)
        if extra_cols:
            for k, v in extra_cols.items():
                df[k] = v(df) if callable(v) else v
        return df

    def add_arm(self, df: pd.DataFrame, name: str, res: sim.EventResult) -> None:
        df[f"ret_{name}"] = res.ret.astype(np.float32)
        df[f"reason_{name}"] = res.reason
        df[f"hold_{name}"] = res.hold
        df[f"exit_{name}"] = res.exit_idx.astype(np.int32)
        df[f"entry_{name}"] = res.entry_idx.astype(np.int32)

    def base_for_entries(self, base: pd.DataFrame, tag: str, entry_idx: np.ndarray) -> np.ndarray:
        """Universe baseline for a trade whose entry session is entry_idx (baseline rows are signal days)."""
        b = base[f"base_{tag}_strict"].to_numpy()
        i = np.clip(entry_idx - 1, 0, self.T - 1)
        return np.where(entry_idx > 0, b[i], np.nan)


def ragged_rows(mask: np.ndarray, values: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The finite values inside `mask`, row by row: (values, offsets), row t being values[offsets[t]:offsets[t + 1]]."""
    ok = mask & np.isfinite(values)
    ptr = np.zeros(ok.shape[0] + 1, dtype=np.int64)
    np.cumsum(ok.sum(axis=1), out=ptr[1:])
    return values[ok].astype(np.float32), ptr


def _rowmean(x: np.ndarray) -> np.ndarray:
    n = np.isfinite(x).sum(axis=1)
    with np.errstate(invalid="ignore"):
        return np.where(n > 0, np.nansum(x, axis=1) / np.maximum(n, 1), np.nan)


def _day_mean(day: np.ndarray, values: np.ndarray, T: int) -> np.ndarray:
    """Mean of `values` per session index `day` (NaN where a session has none)."""
    ok = np.isfinite(values)
    cnt = np.bincount(day[ok], minlength=T).astype(np.float64)
    return np.where(cnt > 0, np.bincount(day[ok], weights=values[ok], minlength=T) / np.maximum(cnt, 1), np.nan)


def main(data_dir: Path, out_dir: Path, total_return: bool = True, only: tuple[str, ...] = (), fund_dir: str = "fund") -> None:
    R = Run(data_dir, out_dir, total_return=total_return, fund_dir=fund_dir)
    p, ctx, T = R.p, R.ctx, R.T
    base = R.baseline()
    R.build_wide_fund()
    t0 = R.t0

    def want(k):
        return not only or k in only

    # ---------------- S00 -------------------------------------------------------------------------
    if want("S00"):
        sg = s00.build(ctx)
        df = R.event_table(sg, base)
        # "as written": wait for stabilisation (no new 20-session closing low for 5 sessions), then next open
        t, sec = df["t"].to_numpy(), df["sec"].to_numpy()
        wait = df["x_stab_wait"].to_numpy(dtype=np.float64)
        e_idx = np.where(np.isfinite(wait), t + np.nan_to_num(wait) + 1, -1).astype(np.int64)
        res = sim.bracket_events(p, sec, e_idx, sg.tp, sg.sl)
        R.add_arm(df, "w", res)
        df["base_w"] = R.base_for_entries(base, "12_8", e_idx)
        df.to_parquet(R.out / "events_S00.parquet", index=False)
        log(t0, f"S00 events {len(df)} (pass {int(df['pass'].sum())})")
        del sg, df
        R.feat._c.clear()                 # the per-scenario feature cache is large

    # ---------------- S01 -------------------------------------------------------------------------
    if want("S01"):
        sg = s01.build(ctx)
        df = R.event_table(sg, base)
        t, sec = df["t"].to_numpy(), df["sec"].to_numpy()
        hl = df["x_hl_level"].to_numpy(dtype=np.float64)
        # exit variant: a close below the confirmed higher low sells at the next open
        res = sim.bracket_events(p, sec, t + 1, sg.tp, sg.sl, inv_level=hl)
        R.add_arm(df, "x", res)
        # entry "as written": day-limit order at the higher of the 20-day MA and the higher low
        def limit_fill(tt, ss, level):
            e = np.minimum(tt + 1, T - 1)
            o, l = p.open[e, ss], p.low[e, ss]
            with np.errstate(invalid="ignore"):
                f_ = np.where(o <= level, o, np.where(l <= level, level, np.nan))
            f_[(tt + 1) >= T] = np.nan
            return f_

        lvl = np.fmax(df["x_sma20"].to_numpy(dtype=np.float64), hl)
        fill = limit_fill(t, sec, lvl)
        res = sim.bracket_events(p, sec, np.where(np.isfinite(fill), t + 1, -1), sg.tp, sg.sl, entry_px=fill)
        R.add_arm(df, "w", res)
        res = sim.bracket_events(p, sec, np.where(np.isfinite(fill), t + 1, -1), sg.tp, sg.sl, entry_px=fill, inv_level=hl)
        R.add_arm(df, "wx", res)
        # Like-for-like baseline for the two limit arms. A limit order fills below the open and only on a day
        # the stock dips, so "any stock bought at the open" is not its counterpart. The same order (day limit at
        # the higher of the 20-day MA and the stock's own confirmed higher low) is therefore placed in every
        # stock of the universe that closed above its 20-day MA; the baseline of a signal day is the mean
        # outcome of the orders that filled.
        sma20w, hlw = R.feat.sma(20), sg.extra["hl_level"]
        with np.errstate(invalid="ignore"):
            pm = R.U.strict & (p.close > sma20w)
        pm[: R.t_first] = False
        pt, ps = np.nonzero(pm)
        phl = hlw[pt, ps].astype(np.float64)
        pfill = limit_fill(pt, ps, np.fmax(sma20w[pt, ps].astype(np.float64), phl))
        okp = np.isfinite(pfill)
        pt, ps, phl, pfill = pt[okp], ps[okp], phl[okp], pfill[okp]
        own = (sg.gate & ~sg.excluded())[pt, ps]           # the screen's own signals among the placebo orders
        for name, kw in (("w", {}), ("wx", {"inv_level": phl})):
            res = sim.bracket_events(p, ps, pt + 1, sg.tp, sg.sl, entry_px=pfill, **kw)
            ret = res.ret.astype(np.float64)
            hit = np.where(np.isfinite(ret), (res.reason == sim.TARGET).astype(np.float64), np.nan)
            df[f"base_{name}"] = _day_mean(pt, ret, T)[t]
            df[f"base_{name}_target"] = _day_mean(pt, hit, T)[t]
            df[f"base_{name}_n"] = np.bincount(pt[np.isfinite(ret)], minlength=T)[t].astype(np.int32)
            # the same baseline without the screen's own signals (19 % of the filled orders are its picks)
            df[f"base_{name}_ex"] = _day_mean(pt[~own], ret[~own], T)[t]
            df[f"base_{name}_ex_target"] = _day_mean(pt[~own], hit[~own], T)[t]
        log(t0, f"S01 limit-order baseline: {len(pt)} filled orders in the universe ({own.mean():.1%} are S01 signals)")
        del pm, pt, ps, phl, pfill
        df.to_parquet(R.out / "events_S01.parquet", index=False)
        log(t0, f"S01 events {len(df)} (pass {int(df['pass'].sum())})")
        del sg, df
        R.feat._c.clear()                 # the per-scenario feature cache is large

    # ---------------- S02 -------------------------------------------------------------------------
    if want("S02"):
        base_x = None
        for reading in ("A", "B", "D"):
            sg = s02.build(ctx, reading=reading)
            df = R.event_table(sg, base)
            t, sec = df["t"].to_numpy(), df["sec"].to_numpy()
            all_true = np.ones(len(df), dtype=bool)
            res = sim.bracket_events(p, sec, t + 1, sg.tp, sg.sl,
                                     inv_wide=[(sg.extra["below200"], all_true),
                                               (sg.extra["below100"], df["x_sup100"].to_numpy(dtype=bool))])
            R.add_arm(df, "x", res)
            if base_x is None:
                # Like-for-like baselines for the moving-average exit. The exit sells early, so a trade that uses
                # it is not comparable with a universe held under the plain bracket. The same exit is therefore
                # applied to every stock of the universe in an intact uptrend (the screen's first gate: close
                # above the 200-day MA, 50-day above the 200-day), bought at the same open. `trend` is the plain
                # bracket in that same population.
                s50, s200 = R.feat.sma(50), R.feat.sma(200)
                with np.errstate(invalid="ignore"):
                    pm = R.U.strict & (p.close > s200) & (s50 > s200)
                pm[: R.t_first] = False
                w = R.wide(sg.tp, sg.sl)
                trend = _rowmean(np.where(pm, w.ret, np.nan))
                del w
                bx, bxt, n_orders = np.full(T, np.nan), np.full(T, np.nan), 0
                for lo in range(R.t_first, T, 250):            # in slices of sessions: about 1,200 orders a day
                    pt, ps = np.nonzero(pm[lo:lo + 250])
                    pt = pt + lo
                    if len(pt) == 0:
                        continue
                    rb = sim.bracket_events(p, ps, pt + 1, sg.tp, sg.sl,
                                            inv_wide=[(sg.extra["below200"], np.ones(len(pt), dtype=bool)),
                                                      (sg.extra["below100"], sg.extra["sup100"][pt, ps])])
                    ret = rb.ret.astype(np.float64)
                    hit = np.where(np.isfinite(ret), (rb.reason == sim.TARGET).astype(np.float64), np.nan)
                    bx[lo:lo + 250] = _day_mean(pt, ret, T)[lo:lo + 250]
                    bxt[lo:lo + 250] = _day_mean(pt, hit, T)[lo:lo + 250]
                    n_orders += len(pt)
                base_x = (bx, bxt, trend)
                log(t0, f"S02 same-exit baseline: {n_orders} orders in the uptrend universe")
                del pm, s50, s200
            df["base_x"], df["base_x_target"], df["base_trend"] = base_x[0][t], base_x[1][t], base_x[2][t]
            df = df.drop(columns=["x_below200", "x_below100"])
            df.to_parquet(R.out / f"events_S02{'' if reading == 'A' else '_' + reading}.parquet", index=False)
            log(t0, f"S02[{reading}] events {len(df)} (pass {int(df['pass'].sum())})")
            del sg, df
        R.feat._c.clear()                 # the per-scenario feature cache is large

    # ---------------- S03 -------------------------------------------------------------------------
    if want("S03"):
        for mode in ("base", "window", "none"):
            sg = s03.build(ctx, leg_b_mode=mode)
            df = R.event_table(sg, base)
            t, sec = df["t"].to_numpy(), df["sec"].to_numpy()
            piv = df["x_pivot"].to_numpy(dtype=np.float64)
            res = sim.bracket_events(p, sec, t + 1, sg.tp, sg.sl, inv_level=piv, inv_cond=sg.extra["vol_above_avg"])
            R.add_arm(df, "x", res)
            res = sim.bracket_events(p, sec, t + 1, sg.tp, sg.sl, inv_level=piv)
            R.add_arm(df, "xnv", res)
            df = df.drop(columns=["x_vol_above_avg"])
            df.to_parquet(R.out / f"events_S03{'' if mode == 'base' else '_' + mode}.parquet", index=False)
            log(t0, f"S03[{mode}] events {len(df)} (pass {int(df['pass'].sum())})")
            del sg, df
        R.feat._c.clear()                 # the per-scenario feature cache is large

    # ---------------- S04 -------------------------------------------------------------------------
    if want("S04"):
        # candidates for the ablations: every stock-day inside a report window (gates stored as flags)
        sg = s04.build(ctx)
        full_gate = sg.gate
        sg.gate = sg.extra["in_window"] & np.isfinite(sg.extra["surprise"])
        df = R.event_table(sg, base)
        t, sec = df["t"].to_numpy(), df["sec"].to_numpy()
        df["gate_full"] = full_gate[t, sec]
        res = sim.bracket_events(p, sec, t + 1, sg.tp, sg.sl, inv_level=df["x_floor"].to_numpy(dtype=np.float64))
        R.add_arm(df, "x", res)
        df.to_parquet(R.out / "events_S04.parquet", index=False)
        log(t0, f"S04 events {len(df)} (full gate {int(df['gate_full'].sum())}, pass {int((df['gate_full'] & df['pass']).sum())})")
        del sg, df
    if want("S04") or "S04h" in only:
        # sensitivity: the revision test read from the first post-report snapshot before it was published
        sg = s04.build(ctx, revision_hindsight=True)
        full_gate = sg.gate
        df = R.event_table(sg, base)
        t, sec = df["t"].to_numpy(), df["sec"].to_numpy()
        df["gate_full"] = full_gate[t, sec]
        res = sim.bracket_events(p, sec, t + 1, sg.tp, sg.sl, inv_level=df["x_floor"].to_numpy(dtype=np.float64))
        R.add_arm(df, "x", res)
        df.to_parquet(R.out / "events_S04_h.parquet", index=False)
        log(t0, f"S04[hindsight revision] events {len(df)} (pass {int(df['pass'].sum())})")
        del sg, df
        R.feat._c.clear()                 # the per-scenario feature cache is large
    log(t0, "done")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = [a for a in sys.argv[1:] if a.startswith("--")]
    only = tuple(a.split("=")[1] for a in flags if a.startswith("--only="))
    fund = [a.split("=")[1] for a in flags if a.startswith("--fund=")]
    main(Path(args[0]), Path(args[1]), total_return="--price-only" not in flags, only=only, fund_dir=fund[0] if fund else "fund")
