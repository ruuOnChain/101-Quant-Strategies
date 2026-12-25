"""Turnaround Tuesday

Edge: Bad weekend news and margin calls are concentrated on Monday. When the forced selling is over,
    Tuesday often recovers part of it.
Rules: If Monday closed down by more than half a daily standard deviation, buy at Tuesday's open and
    sell at Tuesday's close.
Breaks: Crisis weeks in which Tuesday is worse.
Source: adapted | Folklore, related to French (1980), Stock Returns and the Weekend Effect
"""
import numpy as np

from quant101.sdk import Market, Orders, flat, strategy, vol


@strategy("seasonality", "spy", effect="tuesday", grid={"size": [0.0, 1.0]})
def signal(m: Market, size: float = 0.5):
    weak = m.ret < -size * vol(m, 60) / np.sqrt(m.ann)
    buy = weak.mul(np.asarray(m.index.day_of_week == 0), axis=0).astype(float)
    return Orders(buy, flat(m))
