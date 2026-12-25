"""Volatility-scaled time-series momentum

Edge: Assets that rose over the past year tend to keep rising for months, because investors react
    slowly to news and then chase it. Trading each asset on its own trend also pays in long crises.
Rules: Long when the 12-month return is positive, short when negative. Size every asset to the same
    volatility and the book to 10%. Rebalance monthly.
Breaks: Sharp reversals (March 2009, late 2018) and long sideways markets, where every signal is
    late.
Source: classic | Moskowitz, Ooi & Pedersen (2012), Time Series Momentum
"""
import numpy as np

from quant101.sdk import Market, by_risk, every, strategy


@strategy("trend", "multi_asset", effect="trend", grid={"lookback": [126, 189, 315], "target": [0.05, 0.15]})
def signal(m: Market, lookback: int = 252, target: float = 0.10):
    past = m.close / m.close.shift(lookback) - 1
    return every(by_risk(m, np.sign(past), target), "M")
