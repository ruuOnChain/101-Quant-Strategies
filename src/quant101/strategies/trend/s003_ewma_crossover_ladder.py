"""EWMA crossover ladder

Edge: A crossover measures how far price has moved from its own slow average. Measured in units of
    volatility and passed through a response that fades at extremes, it is a trend signal that takes
    profit when a move is overextended.
Rules: For three speed pairs, (fast EWMA - slow EWMA) / price volatility, normalised by its one-year
    standard deviation, then x*exp(-x*x/4). Average the three, equal risk, weekly.
Breaks: Fades exactly the parabolic moves that a pure trend follower lives for.
Source: adapted | Baz et al. (2015), Dissecting Investment Strategies in the Cross Section and Time
    Series
"""
import numpy as np

from quant101.sdk import Market, by_risk, every, strategy


@strategy("trend", "multi_asset", effect="trend", grid={"fast": [6, 12], "ratio": [2.5, 4]})
def signal(m: Market, fast: int = 8, ratio: float = 3):
    total = 0.0
    for k in (1, 2, 4):
        gap = m.close.ewm(halflife=fast * k).mean() - m.close.ewm(halflife=fast * k * ratio).mean()
        x = gap / m.close.rolling(63).std()
        x = x / x.rolling(252, min_periods=126).std()
        total = total + x * np.exp(-(x**2) / 4) / 0.858
    return every(by_risk(m, (total / 3).clip(-1, 1)), "W")
