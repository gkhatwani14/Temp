"""Point-in-time investable universe ("Universe" section, identical in all five prompts).

    primary listing NYSE / NASDAQ / NYSE American   -> all securities of the US-listed price panel
    common shares and ADRs                          -> security type from the listing files
    market cap > $1B                                -> point-in-time shares x close
    90-day average daily traded value > $10M        -> mean(close x volume) over the 90 sessions before t

LSE names are not covered (no data); this is a US-only test.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .config import ADV_WINDOW, MIN_ADV_USD, MIN_MCAP_USD
from .panel import Panel

EQUITY_TYPES = ("common", "unknown_reused_ticker")
MIN_HISTORY = 280            # sessions of price history before a stock is evaluated (indicator warm-up)
MAX_CAP_TO_ADV = 20000.0


def equity_columns(panel: Panel) -> np.ndarray:
    return np.flatnonzero(panel.secs["type"].isin(EQUITY_TYPES).to_numpy())


@dataclass
class Universe:
    adv90: np.ndarray        # float32, traded value over the 90 sessions before t
    mcap: np.ndarray         # float32, NaN when no share count is known
    base: np.ndarray         # bool: tradable bar, enough history, liquidity
    strict: np.ndarray       # base & market cap known and > $1B          (primary definition)
    lenient: np.ndarray      # base & (market cap > $1B or unknown)       (sensitivity)


def build_universe(panel: Panel, shares: np.ndarray, spin_f: np.ndarray | None = None) -> Universe:
    """`panel` must already be restricted to equity columns; `shares` is the matching share-count array
    (today's share basis) and `spin_f` the factor that takes the adjusted price back to that basis (see
    `fundamentals.share_factors`; 1 everywhere when omitted)."""
    tv = panel.px_close * panel.volume
    tv = np.where(panel.real, tv, np.nan)
    adv = pd.DataFrame(tv).rolling(ADV_WINDOW, min_periods=60).mean().shift(1).to_numpy(dtype=np.float32)
    hist = np.cumsum(panel.real, axis=0) > MIN_HISTORY
    px = panel.px_close if spin_f is None else panel.px_close * spin_f
    mcap = (px * shares).astype(np.float32)
    # a company does not trade less than 1/20,000 of its value a day: such a "market cap" is a share count
    # on the wrong basis (serial reverse splits) and is treated as unknown
    with np.errstate(invalid="ignore"):
        mcap[mcap > MAX_CAP_TO_ADV * adv] = np.nan
    base = panel.real & ~panel.dup & hist & (adv > MIN_ADV_USD)
    known = np.isfinite(mcap)
    return Universe(adv90=adv, mcap=mcap, base=base, strict=base & known & (mcap > MIN_MCAP_USD),
                    lenient=base & ((mcap > MIN_MCAP_USD) | ~known))
