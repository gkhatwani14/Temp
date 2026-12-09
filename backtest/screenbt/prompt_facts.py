"""Counts quoted in the report's lists of problems in the prompt texts.

    python -m screenbt.prompt_facts DATA_DIR RUN_DIR OUT_DIR [--price-only] [--fund=fund]

Each row is one fact about how a rule of a prompt behaves on the data: how often the regime label changes,
how many names the early-recovery screen offers after a panic, where the pullback screen's 100-day "support"
sits, how far the breakout pivot and the earnings gap floor lie below the price, and how often the
three-year EPS growth gate cannot be computed. All counts are inside the main window and, unless the fact
says otherwise, over the technical passers of the screen's own regime (the stock-days of the funnel's
"technical module" row). The panel is opened read-only with memory mapping; only the cells needed are read.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from . import analysis as an
from .fundamentals import Q_LAG_DAYS, month_end_key


def runs(labels: np.ndarray, value: str) -> np.ndarray:
    """Lengths of the uninterrupted runs of `value` in a sequence of labels."""
    m = np.asarray(labels == value, dtype=np.int8)
    if not m.any():
        return np.zeros(0, dtype=np.int64)
    edges = np.diff(np.r_[0, m, 0])
    return np.flatnonzero(edges == -1) - np.flatnonzero(edges == 1)


def passers(D: an.Data, key: str, group: str = "PRIMARY") -> tuple[pd.DataFrame, np.ndarray]:
    df = D.events(key)
    return df, an.signal_mask(df, key, "pass") & an.universe_mask(df) & an.in_days(df, D.group_days(key, group))


def facts(D: an.Data, panel_dir: Path | None, total_return: bool = True, fund_dir: Path | None = None) -> pd.DataFrame:
    rows: list[dict] = []

    def add(key: str, fact: str, value: float, n: int) -> None:
        rows.append({"scenario": key, "fact": fact, "value": float(value), "n": int(n)})

    # ---- the regime label ------------------------------------------------------------------------------
    days = D.group_days("S00", "ALL")                          # the tested sessions, in order
    lab = pd.Series(D.regime[days]).fillna("none").to_numpy(dtype=object)
    add("ALL", "sessions in the window", len(lab), len(lab))
    add("ALL", "regime label changes from one session to the next", int((lab[1:] != lab[:-1]).sum()), len(lab))
    for r in ("R1", "R4"):
        ln = runs(lab, r)
        add("ALL", f"{r} runs", len(ln), len(ln))
        add("ALL", f"{r} runs of one or two sessions", int((ln <= 2).sum()), len(ln))
        add("ALL", f"{r} runs: median length in sessions", float(np.median(ln)) if len(ln) else np.nan, len(ln))

    # ---- S01: where the list fills, and how many financials ------------------------------------------
    if (D.dir / "events_S01.parquet").exists():
        for group, label in (("PRIMARY", "panic sessions (R1)"), ("POST_R1", "the 30 sessions after a panic session, not R1 that day")):
            df, m = passers(D, "S01", group)
            days = D.group_days("S01", group)
            cnt = np.bincount(df["t"].to_numpy()[m], minlength=D.T)[days]
            add("S01", f"technical passers per session, median: {label}", float(np.median(cnt)), int(days.sum()))
        df, m = passers(D, "S01")
        fin = df["financial"].to_numpy(dtype=np.float64)[m]
        add("S01", "share of technical passers flagged as financials (R1)", float(np.nanmean(fin > 0.5)), int(m.sum()))

    # ---- S02: the 100-day "support" and the relative-strength wording ---------------------------------
    if (D.dir / "events_S02.parquet").exists():
        df, m = passers(D, "S02")
        d100 = df["x_dist100"].to_numpy(dtype=np.float64)[m]
        ok = np.isfinite(d100)
        add("S02", "share of technical passers closing below their 100-day average", float((d100[ok] < 0).mean()), int(ok.sum()))
        add("S02", "share of technical passers less than 3% above their 100-day average", float(((d100[ok] >= 0) & (d100[ok] < 0.03)).mean()),
            int(ok.sum()))
        r126 = D.base["spx_ret126"].to_numpy(dtype=np.float64)     # index close / close 126 sessions earlier
        for group, label in (("PRIMARY", "its own regime (R3, R4)"), ("ALL", "all sessions")):
            days = D.group_days("S02", group) & np.isfinite(r126)
            add("S02", f"share of sessions with a negative six-month index return: {label}", float((r126[days] < 1.0).mean()), int(days.sum()))

    # ---- S03: how far below the price the pivot sits ---------------------------------------------------
    if (D.dir / "events_S03.parquet").exists():
        df, m = passers(D, "S03")
        ext = df["x_ext"].to_numpy(dtype=np.float64)[m]
        ok = np.isfinite(ext)
        below = ext[ok] / (1.0 + ext[ok])                      # pivot below the close, as a share of the close
        add("S03", "pivot below the signal close, median", float(np.median(below)), int(ok.sum()))
        add("S03", "share of technical passers with the pivot at least 7% below the close", float((below >= 0.07).mean()), int(ok.sum()))

    # ---- S04: the gap floor against the -8% stop, and the EPS growth gate -----------------------------
    if (D.dir / "events_S04.parquet").exists():
        df, m = passers(D, "S04")
        if panel_dir is not None:
            close = np.load(Path(panel_dir) / "close.npy", mmap_mode="r")
            t, sid = df["t"].to_numpy()[m], df["sec_id"].to_numpy()[m]
            c = np.asarray(close[t, sid], dtype=np.float64)
            if total_return:
                tr = np.load(Path(panel_dir) / "tr.npy", mmap_mode="r")
                c = c * np.asarray(tr[t, sid], dtype=np.float64)
            floor = df["x_floor"].to_numpy(dtype=np.float64)[m]
            with np.errstate(invalid="ignore", divide="ignore"):
                dist = 1.0 - floor / c                        # floor below the close, as a share of the close
            ok = np.isfinite(dist)
            add("S04", "share of technical passers with the gap floor less than 8% below the signal close", float((dist[ok] < 0.08).mean()),
                int(ok.sum()))
            add("S04", "gap floor below the signal close, median", float(np.median(dist[ok])), int(ok.sum()))
        g = df["eps_cagr3"].to_numpy(dtype=np.float64)[m]
        add("S04", "share of technical passers whose 3-year EPS growth is undefined (EPS zero or negative at either end)",
            float((g == -1.0).mean()), int(m.sum()))
        add("S04", "share of technical passers with no 3-year EPS history", float(np.isnan(g).mean()), int(m.sum()))
        # the EV/EBITDA cap is to be read with the post-report TTM EBITDA; here a quarter's statement counts as
        # known only Q_LAG_DAYS after the quarter end (longer after a fiscal year end), so a signal that comes
        # earlier sees the previous quarter's EBITDA
        fd = Path(fund_dir) if fund_dir is not None else None
        if fd is not None and (fd / "earnings_events.parquet").exists() and (fd / "statements.parquet").exists():
            ee = pd.read_parquet(fd / "earnings_events.parquet", columns=["event_id", "sec_id", "period_end_date"])
            ee["pkey"] = month_end_key(ee["period_end_date"])
            ee = ee.set_index("event_id")
            st = pd.read_parquet(fd / "statements.parquet", columns=["sec_id", "pkey", "a_idx"])
            usable_from = st.groupby(["sec_id", "pkey"])["a_idx"].min()      # first session the quarter's figures are used
            eid = df["x_event_id"].to_numpy(dtype=np.float64)[m]
            t = df["t"].to_numpy()[m]
            ok = np.isfinite(eid)
            ev = ee.reindex(eid[ok].astype(np.int64))
            a_idx = usable_from.reindex(pd.MultiIndex.from_arrays([ev["sec_id"].to_numpy(), ev["pkey"].to_numpy()]))
            a_idx = a_idx.to_numpy(dtype=np.float64)
            add("S04", "share of technical passers whose reported quarter's statement is not yet usable on the signal day "
                f"(the EV/EBITDA cap then uses the previous quarter's EBITDA; statements count as known {Q_LAG_DAYS} days "
                "after a quarter end, later after a fiscal year end)", float((~(a_idx <= t[ok])).mean()), int(ok.sum()))
            days = np.asarray((D.dates[t[ok]] - pd.DatetimeIndex(ev["period_end_date"].to_numpy())).days, dtype=np.float64)
            fin = np.isfinite(days)
            add("S04", "days from the end of the reported quarter to the signal, median", float(np.median(days[fin])), int(fin.sum()))
    return pd.DataFrame(rows)


def main(argv: list[str]) -> None:
    price_only = "--price-only" in argv
    fund = [a.split("=", 1)[1] for a in argv if a.startswith("--fund=")]
    argv = [a for a in argv if not a.startswith("--")]
    data_dir, run_dir, out_dir = Path(argv[0]), Path(argv[1]), Path(argv[2])
    D = an.Data(run_dir)
    out = facts(D, data_dir / "panel", total_return=not price_only, fund_dir=data_dir / (fund[0] if fund else "fund"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out.to_csv(out_dir / "prompt_facts.csv", index=False, float_format="%.6g")
    print(f"prompt_facts: {len(out)} rows")


if __name__ == "__main__":
    main(sys.argv[1:])
