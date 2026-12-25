"""Market timer with a dead zone

Edge: Most of the cost of a moving-average timer comes from crossing back and forth around the line.
    A dead zone scaled to current volatility ignores crossings that are just noise.
Rules: Own the market after a close above the 200-day average plus half a monthly standard
    deviation. Move to cash after a close the same distance below it. In between, keep the current
    position.
Breaks: A slow grind around the average. Exits come later than with the plain rule.
Source: adapted | Moving-average timing with a volatility-scaled band
"""
import numpy as np

from quant101.sdk import Market, latch, strategy, vol


@strategy("trend", "spy", effect="trend", grid={"n": [120, 250], "width": [0.25, 1.0]})
def signal(m: Market, n: int = 200, width: float = 0.5):
    ma = m.close.rolling(n).mean()
    band = width * vol(m, 60) / np.sqrt(12)
    return latch(m.close > ma * (1 + band), m.close < ma * (1 - band))
