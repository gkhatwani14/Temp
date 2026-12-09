"""Shared technical features on the equity panel, computed once and cached (float32 [T, S])."""
from __future__ import annotations

import numpy as np

from . import indicators as ind
from .panel import Panel


class Features:
    def __init__(self, panel: Panel):
        self.p = panel
        self._c: dict[str, np.ndarray] = {}

    def _get(self, key: str, fn, keep64: bool = False) -> np.ndarray:
        """keep64: price levels that are compared with a price for equality-sensitive tests (a close exactly
        equal to the prior high is not a breakout) stay in double precision."""
        if key not in self._c:
            v = fn()
            self._c[key] = v.astype(np.float32) if (v.dtype == np.float64 and not keep64) else v
        return self._c[key]

    # ---- moving averages / oscillators (closes are total-return adjusted, see Panel)
    def sma(self, n: int) -> np.ndarray:
        return self._get(f"sma{n}", lambda: ind.sma(self.p.close, n), keep64=True)

    @property
    def rsi14(self) -> np.ndarray:
        return self._get("rsi14", lambda: ind.rsi_wilder(self.p.close, 14))

    @property
    def avgvol90(self) -> np.ndarray:
        """mean(volume[t-90 .. t-1]) over the sessions with a trade (at least 60 of them, the tolerance the
        liquidity filter of the universe uses; a no-trade day must not blank the average for 90 sessions)"""
        return self._get("avgvol90", lambda: ind.prior_mean(self.p.volume, 90, 60))

    @property
    def hh252(self) -> np.ndarray:
        """max(high[t-252 .. t-1])"""
        return self._get("hh252", lambda: ind.prior_max(self.p.high, 252), keep64=True)

    @property
    def down(self) -> np.ndarray:
        return self._get("down", lambda: self.p.close < ind.shift(self.p.close, 1))

    @property
    def up(self) -> np.ndarray:
        return self._get("up", lambda: self.p.close > ind.shift(self.p.close, 1))

    @property
    def newlow20(self) -> np.ndarray:
        """close[t] < min(close[t-19 .. t-1]): a new 20-session closing low set on day t."""
        return self._get("newlow20", lambda: self.p.close < ind.prior_min(self.p.close, 19))

    def any_last(self, x: np.ndarray, n: int) -> np.ndarray:
        """True if x was true on at least one of the n sessions ending at t."""
        return ind.rolling_max(x.astype(np.float32), n, 1) > 0
