"""Sector-neutral residual reversal

Edge: Plain reversal is contaminated by industry moves, which continue instead of reversing.
    Measured against its own peers and in units of its own noise, a move is far more likely to be
    temporary.
Rules: Residual = return minus average of the peers (known sector, or the whole list). Score =
    -5-day residual / its volatility. Long the best fifth, short the worst. Every week.
Breaks: Real company news. It buys every profit warning.
Source: adapted | Da, Liu & Schaumburg (2014), A Closer Look at the Short-Term Return Reversal
"""
import pandas as pd

from quant101.sdk import Market, every, long_short, strategy
from quant101.universe import SECTOR_OF


@strategy("reversion", "stocks", effect="reversal", grid={"n": [3, 8], "frac": [0.1, 0.3]})
def signal(m: Market, n: int = 5, frac: float = 0.2):
    groups = pd.Series({s: SECTOR_OF.get(s, "other") for s in m.symbols})
    r = m.ret
    e = r - pd.concat([r[g.index].mean(axis=1).to_frame().dot(pd.DataFrame(1.0, [0], g.index))
                       for _, g in groups.groupby(groups)], axis=1)[m.symbols]
    return every(long_short(-e.rolling(n).sum() / e.rolling(60).std(), frac), "W")
