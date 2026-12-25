"""Losing-streak bounce

Edge: After several down days in a row, sellers with a price target are done and those who fear
    further losses have already acted.
Rules: Buy after three lower closes in a row when the total fall exceeds one daily standard
    deviation times 1.5. Sell on the first higher close. Equal slice per index.
Breaks: Crashes begin with losing streaks.
Source: adapted | Run-length reversal; the size condition is ours
"""
import numpy as np

from quant101.sdk import Market, latch, strategy, vol


@strategy("reversion", "index", effect="reversal", grid={"days": [2, 4], "size": [1.0, 2.0]})
def signal(m: Market, days: int = 3, size: float = 1.5):
    down = m.ret < 0
    fall = m.close / m.close.shift(days) - 1
    enter = (down.astype(float).rolling(days).sum() == days) & (fall < -size * vol(m, 60) / np.sqrt(m.ann))
    return latch(enter, m.ret > 0) / len(m.symbols)
