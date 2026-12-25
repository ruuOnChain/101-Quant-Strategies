"""Sector snapback

Edge: A sector that falls hard against the market within two weeks is usually hit by fund flows.
    Flows end faster than fundamentals change.
Rules: Compute each sector's 10-day return in excess of the average, as a z-score of its own
    history. Buy sectors below -1.5, short those above +1.5, leave when they cross 0.25. Equal risk.
Breaks: Real sector news such as the 2014 oil collapse, where the z-score stays extreme for months.
Source: original | Designed for this repository
"""
import pandas as pd

from quant101.sdk import Market, band_state, strategy


@strategy("reversion", "sectors", effect="reversal", grid={"n": [5, 15], "enter": [1.25, 2.0]})
def signal(m: Market, n: int = 10, enter: float = 1.5):
    e = m.ret.sub(m.ret.mean(axis=1), axis=0).rolling(n).sum()
    z = e / e.rolling(252, min_periods=126).std()
    side = pd.DataFrame(band_state(z, enter, 0.25), m.index, m.symbols)
    side = side.sub(side.mean(axis=1), axis=0)  # keep the book dollar-neutral
    return side / 4
