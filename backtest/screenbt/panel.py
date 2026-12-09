"""In-memory view of the adjusted price panel written by `screenbt.data.master`."""
from __future__ import annotations

from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

import numpy as np
import pandas as pd


@dataclass
class Panel:
    """Prices are split-adjusted AND total-return adjusted (cash distributions reinvested) - used for all
    indicators and for trade simulation. `px_close` is split-adjusted only and is used with `volume` for
    traded value and market capitalisation."""
    dates: pd.DatetimeIndex
    open: np.ndarray
    high: np.ndarray
    low: np.ndarray
    close: np.ndarray
    px_close: np.ndarray
    volume: np.ndarray
    src: np.ndarray               # 0 none, 1 cross-check confirmed by primary, 2 primary, 3 flat fill, 4 cross-check only
    dup: np.ndarray               # stock-days that duplicate another security (excluded from every universe)
    splitf: np.ndarray            # cumulative split factor: unadjusted price = px_close * splitf
    secs: pd.DataFrame            # one row per column
    tmap: pd.DataFrame            # sec_id, ticker, lo, hi  (which ticker a security traded under, by session index)

    @classmethod
    def load(cls, d: Path, total_return: bool = True) -> "Panel":
        d = Path(d)
        tr = np.load(d / "tr.npy") if total_return else 1.0
        px_close = np.load(d / "close.npy")
        return cls(dates=pd.DatetimeIndex(np.load(d / "dates.npy")),
                   open=np.load(d / "open.npy") * tr, high=np.load(d / "high.npy") * tr, low=np.load(d / "low.npy") * tr,
                   close=px_close * tr, px_close=px_close, volume=np.load(d / "volume.npy"), src=np.load(d / "src.npy"),
                   dup=np.load(d / "dup.npy"), splitf=np.load(d / "splitf.npy"),
                   secs=pd.read_parquet(d / "securities.parquet").reset_index(drop=True),
                   tmap=pd.read_parquet(d / "ticker_map.parquet"))

    @property
    def shape(self):
        return self.close.shape

    @cached_property
    def real(self) -> np.ndarray:
        """True where a genuine traded bar exists (not a flat fill)."""
        return (self.src == 1) | (self.src == 2) | (self.src == 4)

    @cached_property
    def confirmed(self) -> np.ndarray:
        """True where the bar comes from, or is confirmed by, the primary (ticker-accurate) source."""
        return (self.src == 1) | (self.src == 2)

    def subset(self, cols: np.ndarray) -> "Panel":
        """Panel restricted to the given columns (sec_id keeps the original numbering in `secs['sec_id']`)."""
        cols = np.asarray(cols)
        return Panel(dates=self.dates, open=self.open[:, cols], high=self.high[:, cols], low=self.low[:, cols],
                     close=self.close[:, cols], px_close=self.px_close[:, cols], volume=self.volume[:, cols],
                     src=self.src[:, cols], dup=self.dup[:, cols], splitf=self.splitf[:, cols],
                     secs=self.secs.iloc[cols].reset_index(drop=True), tmap=self.tmap)

    def col(self, name: str) -> int:
        m = np.flatnonzero((self.secs["name"] == name).to_numpy())
        if len(m) == 0:
            raise KeyError(name)
        return int(m[0])

    def series(self, name: str, field: str = "close") -> pd.Series:
        return pd.Series(getattr(self, field)[:, self.col(name)], index=self.dates, name=name)
