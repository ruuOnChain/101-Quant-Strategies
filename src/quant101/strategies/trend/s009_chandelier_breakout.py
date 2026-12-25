"""Breakout with a chandelier stop

Edge: Entries matter less than exits. A stop that trails the highest close by a multiple of the
    average range lets winners run for as long as they behave and gets out when they stop behaving.
Rules: Long at a 100-day high, short at a 100-day low. Leave when price retraces 4 average true
    ranges from its best close since entry. Equal risk per position.
Breaks: Volatility shocks widen the stop just when it is needed. Overnight gaps jump over it.
Source: adapted | Chandelier exit (C. LeBeau) on a channel breakout, both directions
"""
import numpy as np
import pandas as pd

from quant101.sdk import Market, by_risk, strategy


@strategy("trend", "multi_asset", effect="trend", grid={"n": [60, 150], "mult": [3.0, 5.0]})
def signal(m: Market, n: int = 100, mult: float = 4.0):
    c = m.close
    prev = c.shift(1)
    tr = np.maximum(m.high, prev) - np.minimum(m.low, prev)
    atr = tr.ewm(span=20, min_periods=20).mean().to_numpy()
    up, dn = (c >= c.rolling(n).max()).to_numpy(), (c <= c.rolling(n).min()).to_numpy()
    p = c.to_numpy()
    pos, best, out = np.zeros(p.shape[1]), np.full(p.shape[1], np.nan), np.zeros(p.shape)
    for t in range(len(p)):
        best = np.where(pos > 0, np.fmax(best, p[t]), np.where(pos < 0, np.fmin(best, p[t]), best))
        pos = np.where((pos != 0) & ((best - p[t]) * pos > mult * atr[t]), 0.0, pos)
        new = np.where(up[t], 1.0, np.where(dn[t], -1.0, 0.0))
        flip = (new != 0) & (new != pos)
        pos, best = np.where(flip, new, pos), np.where(flip, p[t], best)
        out[t] = pos
    return by_risk(m, pd.DataFrame(out, c.index, c.columns))
