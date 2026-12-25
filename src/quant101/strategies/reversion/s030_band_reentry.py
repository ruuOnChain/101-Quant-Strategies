"""Bollinger band re-entry

Edge: Buying a falling market below the lower band catches falling knives. Waiting for the close
    back inside means that the selling has paused.
Rules: After a close below the 20-day mean minus 2 standard deviations, buy when price closes back
    inside. Leave at the mean, or after 10 sessions. Equal slice per index.
Breaks: Slow declines that ride the band: each re-entry fails.
Source: adapted | Bollinger bands, with re-entry trigger and time stop
"""
from quant101.sdk import Market, latch, strategy, zscore


@strategy("reversion", "index", effect="reversal", grid={"width": [1.5, 2.25], "hold": [5, 15]})
def signal(m: Market, n: int = 20, width: float = 1.75, hold: int = 10):
    z = zscore(m.close, n)
    enter = (z.shift(1) < -width) & (z >= -width)
    recent = enter.astype(float).rolling(hold, min_periods=1).max() > 0
    return latch(enter, (z > 0) | ~recent) / len(m.symbols)
