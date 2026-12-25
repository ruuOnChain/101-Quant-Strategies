"""Trend weighted by path efficiency

Edge: The same 6-month gain can come from a straight line or from noise. Straight paths point to
    steady order flow, noisy paths to luck. Efficiency separates the two.
Rules: Efficiency = |net move| / sum of |daily moves| over 126 days. Position = sign of the move
    times efficiency relative to what a random walk would show, capped at 1. Weekly.
Breaks: Smooth trends attract crowds. When they end, they gap.
Source: adapted | Kaufman (1995) efficiency ratio, here as position size and scaled by the
    random-walk level
"""
import numpy as np

from quant101.sdk import Market, by_risk, every, strategy


@strategy("trend", "multi_asset", effect="trend", grid={"n": [63, 189], "full": [1.5, 2.5]})
def signal(m: Market, n: int = 126, full: float = 2.0):
    p = np.log(m.close)
    net, path = p - p.shift(n), p.diff().abs().rolling(n).sum()
    noise = np.sqrt(np.pi / 2 / n)  # expected |net|/path scale of a driftless random walk
    return every(by_risk(m, (net / path / noise / full).clip(-1, 1)), "W")
