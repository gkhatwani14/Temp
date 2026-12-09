"""Synthetic panels for the unit tests (no market data needed)."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from screenbt.panel import Panel


def make_panel(open_, high, low, close, volume=None, real=None) -> Panel:
    close = np.asarray(close, dtype=np.float64)
    T, S = close.shape
    volume = np.full((T, S), 1e6) if volume is None else np.asarray(volume, dtype=np.float64)
    src = np.where(np.isfinite(close), 2, 0).astype(np.int8) if real is None else np.where(real, 2, 0).astype(np.int8)
    secs = pd.DataFrame({"sec_id": np.arange(S), "name": [f"S{i}" for i in range(S)], "type": "common",
                         "first": 0, "last": T - 1, "ended": False})
    return Panel(dates=pd.bdate_range("2015-01-01", periods=T), open=np.asarray(open_, dtype=np.float64),
                 high=np.asarray(high, dtype=np.float64), low=np.asarray(low, dtype=np.float64), close=close,
                 px_close=close.copy(), volume=volume, src=src, dup=np.zeros((T, S), dtype=bool),
                 splitf=np.ones((T, S)), secs=secs, tmap=pd.DataFrame({"sec_id": [], "ticker": [], "lo": [], "hi": []}))


def random_panel(T: int = 700, S: int = 12, seed: int = 0, vol: float = 0.02) -> Panel:
    rng = np.random.default_rng(seed)
    r = rng.normal(0.0003, vol, size=(T, S))
    close = 50.0 * np.exp(np.cumsum(r, axis=0))
    open_ = np.vstack([close[:1], close[:-1]]) * np.exp(rng.normal(0, vol / 3, size=(T, S)))
    high = np.maximum(open_, close) * (1 + np.abs(rng.normal(0, vol / 2, size=(T, S))))
    low = np.minimum(open_, close) * (1 - np.abs(rng.normal(0, vol / 2, size=(T, S))))
    volume = rng.lognormal(13, 0.5, size=(T, S))
    return make_panel(open_, high, low, close, volume)


@pytest.fixture(scope="session")
def rp() -> Panel:
    return random_panel()
