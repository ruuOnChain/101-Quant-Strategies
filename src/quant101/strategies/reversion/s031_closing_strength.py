"""Internal bar strength

Edge: A close near the low of the day shows sellers who had to finish before the bell. Their
    pressure is gone the next morning.
Rules: Bar strength = (close - low) / (high - low), averaged over two days. Below 0.2 buy, above 0.7
    sell. Equal slice per index.
Breaks: Trending sell-offs, where every close is near the low for weeks.
Source: adapted | Internal bar strength, a practitioner indicator; two-day average
"""
import numpy as np

from quant101.sdk import Market, latch, strategy


@strategy("reversion", "index", effect="reversal", grid={"low": [0.15, 0.3], "high": [0.6, 0.8]})
def signal(m: Market, low: float = 0.2, high: float = 0.7):
    ibs = ((m.close - m.low) / (m.high - m.low).replace(0, np.nan)).fillna(0.5).rolling(2).mean()
    return latch(ibs < low, ibs > high) / len(m.symbols)
