"""Volatility-normalised shock absorber

Edge: Moves of several standard deviations trigger stops, margin calls and rebalancing in every
    asset class. Those trades are not price-sensitive, so price overshoots.
Rules: When an asset moves more than 2 of its own standard deviations in 3 days, take the other side
    at equal risk and hold for 5 sessions.
Breaks: The start of a genuine repricing: February 2020 or October 2008.
Source: original | Designed for this repository
"""
import numpy as np

from quant101.sdk import Market, strategy, vol


@strategy("reversion", "multi_asset", effect="reversal", grid={"size": [1.5, 2.5], "hold": [3, 8]})
def signal(m: Market, size: float = 2.0, hold: int = 5, n: int = 3):
    sd = m.ret.ewm(halflife=40, min_periods=60).std().shift(n)
    z = np.log(m.close / m.close.shift(n)) / (sd * np.sqrt(n))
    hit = (-np.sign(z)).where(z.abs() > size)
    return (hit.ffill(limit=hold - 1).fillna(0.0) * 0.10 / vol(m).clip(lower=0.03) / 4).clip(-0.5, 0.5).fillna(0.0)
