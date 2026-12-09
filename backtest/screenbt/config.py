"""Global constants. Data and output directories are always passed on the command line."""
from __future__ import annotations

# Universe thresholds taken from the prompts ("Universe" section)
MIN_MCAP_USD = 1.0e9          # Market Cap > $1B
MIN_ADV_USD = 1.0e7           # 90-day average daily traded value > $10M
ADV_WINDOW = 90

HORIZON_SESSIONS = 126        # "Horizon: 6 months"
ROUND_TRIP_COST = 0.0010      # 10 bps, applied to every simulated trade
OUTCOME_CAP = 0.30            # sensitivity: single-trade outcomes clipped to +/-30 %

MARKET_PROXY = "SPY"          # prompts: "SPY acceptable as proxy"
