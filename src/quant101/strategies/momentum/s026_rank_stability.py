"""Rank-stability momentum

Edge: A stock that ranks high at every horizon has a persistent cause behind it. A stock that ranks
    high at one horizon had an event.
Rules: Rank stocks by 2, 4, 8 and 12-month return. Score = mean rank divided by (dispersion of the
    ranks + 0.15). Long the top fifth, short the bottom fifth. Monthly.
Breaks: Turning points, where stable ranks are the slowest to change.
Source: original | Designed for this repository
"""
import numpy as np

from quant101.sdk import Market, every, long_short, lookback, strategy


@strategy("momentum", "stocks", effect="lead_return", grid={"soft": [0.1, 0.3], "frac": [0.1, 0.3]})
def signal(m: Market, soft: float = 0.15, frac: float = 0.2):
    ranks = [lookback(m, n, skip=10).rank(axis=1, pct=True) - 0.5 for n in (42, 84, 168, 252)]
    mean = sum(ranks) / 4
    spread = np.sqrt(sum((r - mean) ** 2 for r in ranks) / 4)
    return every(long_short(mean / (spread + soft), frac), "M")
