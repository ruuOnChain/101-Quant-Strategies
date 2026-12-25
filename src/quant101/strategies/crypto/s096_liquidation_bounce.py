"""Liquidation bounce

Edge: Leveraged positions are closed by the exchange at any price. The cascade pushes prices below
    what voluntary sellers would accept, and the gap closes within days.
Rules: When a coin falls more than 2 standard deviations below the coin average in 3 days, buy it,
    and short an equal amount of the whole list as a hedge. Hold for 4 days.
Breaks: Coins that fall because they are broken. LUNA never bounced.
Source: original | Designed for this repository
"""
import numpy as np

from quant101.sdk import Market, strategy


@strategy("crypto", "crypto", effect="reversal", grid={"size": [1.25, 2.0], "hold": [2, 7]})
def signal(m: Market, size: float = 1.5, hold: int = 4, n: int = 3):
    r = m.ret
    e = r.sub(r.mean(axis=1), axis=0)
    z = e.rolling(n).sum() / (e.ewm(halflife=30, min_periods=40).std().shift(n) * np.sqrt(n))
    hit = (z < -size).astype(float).rolling(hold, min_periods=1).max()
    longs = hit.clip(upper=1) * 0.125
    longs = longs.div((longs.sum(axis=1) / 0.5).clip(lower=1), axis=0)
    hedge = m.close.notna().astype(float)
    hedge = hedge.div(hedge.sum(axis=1).clip(lower=1), axis=0).mul(longs.sum(axis=1), axis=0)
    return longs - hedge
