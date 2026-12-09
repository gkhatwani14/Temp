"""Market regime ("Step 0" of prompts S01-S04) from an S&P 500 proxy and the VIX.

The prompts' table, coded so that every session maps to exactly one regime:

    index <= 200-day MA :  R1 if VIX > 25 else R2
    index >  200-day MA :  R3 if (VIX >= 18 or the 200-day MA is flat) else R4

"Flat" = |SMA200[t] / SMA200[t-60] - 1| < 2 %. The table as printed leaves "above the 200-day MA with
VIX > 25" unassigned; it is put in R3 here and flagged (`above_vix25`) so it can be reported separately.
The R3 row reads "above the 200-day MA AND VIX 18-25, OR 200-day MA slope flat"; `regime_literal` holds
the other reading of that sentence, in which a flat average means R3 wherever the index stands.

S04 names "any regime, earnings season only" as its own, so its primary group is every regime inside the
season (`SEASON_ONLY`). The S00 prompt names no regime; R1 is the regime the newer prompts assign to it.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from .config import MARKET_PROXY
from .data import raw
from .panel import Panel

PRIMARY = {"S00": ("R1",), "S01": ("R1",), "S02": ("R3", "R4"), "S03": ("R4",), "S04": ("R1", "R2", "R3", "R4")}
SECONDARY = {"S00": (), "S01": ("R2",), "S02": (), "S03": (), "S04": ()}
SEASON_ONLY = ("S04",)               # primary group = the primary regimes inside earnings season


def index_close(panel: Panel, data_dir: Path) -> pd.Series:
    """SPY split-adjusted close (price basis, as the prompts allow). The few sessions SPY lacks in the
    primary feed are patched with the S&P 500 index return where FRED has it."""
    j = panel.col(MARKET_PROXY)
    c = pd.Series(panel.px_close[:, j].copy(), index=panel.dates)
    # no bar that day, or a vendor snapshot whose "close" was repaired with the next open
    hole = pd.Series(panel.src[:, j] == 3, index=panel.dates) | pd.Series(snapshot_sessions(panel, data_dir), index=panel.dates)
    try:
        spx = raw.load_sp500_fred(Path(data_dir)).reindex(panel.dates)
    except FileNotFoundError:
        spx = pd.Series(np.nan, index=panel.dates)
    for d in c.index[hole.to_numpy()]:
        i = c.index.get_loc(d)
        if i > 0 and np.isfinite(spx.iloc[i]) and np.isfinite(spx.iloc[i - 1]):
            c.iloc[i] = c.iloc[i - 1] * spx.iloc[i] / spx.iloc[i - 1]
    return c


def snapshot_sessions(panel: Panel, data_dir: Path) -> np.ndarray:
    """Sessions on which the primary vendor delivered an intraday snapshot instead of the close. The panel
    builder replaced those closes by the next session's open, so nothing may be decided on them."""
    f = Path(data_dir) / "panel" / "qa" / "snapshot_sessions.csv"
    out = np.zeros(len(panel.dates), dtype=bool)
    if f.exists():
        d = pd.to_datetime(pd.read_csv(f)["date"])
        out[panel.dates.isin(d)] = True
    return out


def regime_table(panel: Panel, data_dir: Path) -> pd.DataFrame:
    spx = index_close(panel, data_dir)
    vix = raw.load_vix(Path(data_dir)).reindex(panel.dates).ffill()
    df = pd.DataFrame({"spx": spx, "vix": vix})
    df["sma50"] = spx.rolling(50).mean()
    df["sma200"] = spx.rolling(200).mean()
    df["above200"] = spx > df["sma200"]
    df["slope60"] = df["sma200"] / df["sma200"].shift(60) - 1
    df["flat"] = df["slope60"].abs() < 0.02
    ok = df["sma200"].notna() & df["slope60"].notna() & df["vix"].notna()
    below = ~df["above200"]
    reg = np.where(below, np.where(df["vix"] > 25, "R1", "R2"),
                   np.where((df["vix"] >= 18) | df["flat"], "R3", "R4"))
    df["regime"] = pd.Series(reg, index=df.index).where(ok)
    lit = np.where(df["flat"], "R3", np.where(below, np.where(df["vix"] > 25, "R1", "R2"),
                                              np.where(df["vix"] >= 18, "R3", "R4")))
    df["regime_literal"] = pd.Series(lit, index=df.index).where(ok)
    df["snapshot"] = snapshot_sessions(panel, data_dir)
    df["above_vix25"] = df["above200"] & (df["vix"] > 25) & ok
    df["panic"] = spx < 0.90 * df["sma50"]                               # S00 systemic-panic switch
    r1 = (df["regime"] == "R1").astype(float)
    df["r1_last30"] = r1.rolling(30, min_periods=1).max() > 0              # diagnostic: an R1 day in the last 30 sessions
    df["spx_ret126"] = spx / spx.shift(126)
    return df
