"""Dual momentum

Edge: Relative strength picks the leader, absolute strength decides whether leading is worth
    anything. Together they keep the upside of rotation and avoid long bear markets.
Rules: Each month hold the three assets with the best 12-month return, each only if it also beat
    cash. Otherwise that slot earns the bill rate.
Breaks: Whipsaw years such as 2011 and 2015, when leadership and direction both flip several times.
Source: adapted | Antonacci (2014), Dual Momentum Investing; three slots instead of one
"""
import numpy as np

from quant101.sdk import Market, every, lookback, strategy, top


@strategy("momentum", "core", effect="trend", grid={"n": [126, 189], "k": [2, 4]})
def signal(m: Market, n: int = 252, k: int = 3):
    past = lookback(m, n)
    cash = (1 + m.rf).rolling(n).apply(np.prod, raw=True) - 1
    return every((top(past, k) & past.gt(cash, axis=0)).astype(float) / k, "M")
