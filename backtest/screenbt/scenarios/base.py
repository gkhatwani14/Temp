"""Shared containers for the scenario modules."""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from ..features import Features
from ..panel import Panel


@dataclass
class Context:
    panel: Panel                 # equity columns only
    feat: Features
    regime: pd.DataFrame         # one row per session (market.regime_table)
    mkt_close: np.ndarray        # market proxy, same price basis as the stock closes
    fund: dict | None = None     # optional fundamentals arrays on the same columns
    events: pd.DataFrame | None = None   # earnings announcements (sec = equity column)


@dataclass
class Signals:
    """Everything a scenario's technical module produces for every stock-day.

    gate     all hard gates of the module hold (exclusions not yet applied)
    excl     named exclusion flags (True = the rule removes the stock-day)
    score    named scorecard items in points; `penalty` is subtracted and the total floored at 0
    extra    scenario-specific fields used by entry / exit variants
    """
    key: str
    gate: np.ndarray
    excl: dict[str, np.ndarray] = field(default_factory=dict)
    score: dict[str, np.ndarray] = field(default_factory=dict)
    penalty: np.ndarray | None = None
    extra: dict[str, np.ndarray] = field(default_factory=dict)
    tp: float = 0.12
    sl: float = 0.08

    def excluded(self, skip: tuple[str, ...] = ()) -> np.ndarray:
        out = np.zeros(self.gate.shape, dtype=bool)
        for k, v in self.excl.items():
            if k not in skip:
                out |= v
        return out

    def passed(self, skip: tuple[str, ...] = ()) -> np.ndarray:
        return self.gate & ~self.excluded(skip)

    def total_score(self) -> np.ndarray:
        tot = np.zeros(self.gate.shape, dtype=np.int8)
        for v in self.score.values():
            tot += v.astype(np.int8)
        if self.penalty is not None:
            tot = np.maximum(tot - self.penalty.astype(np.int8), 0).astype(np.int8)
        return tot
