"""Reversal on normal volume

Edge: A price move on huge volume carries information and tends to continue. The same move on
    ordinary volume is noise that tends to revert.
Rules: Take the weekly reversal score and multiply it by one minus the percentile of this week's
    volume against its own past year. Long-short fifths, weekly.
Breaks: Index and month-end flows raise volume without information and switch the filter off.
Source: adapted | Volume conditioning as in Campbell, Grossman & Wang (1993), sign chosen for
    news-driven volume
"""
from quant101.sdk import Market, every, long_short, lookback, strategy


@strategy("reversion", "stocks", effect="reversal", grid={"n": [3, 10], "frac": [0.1, 0.3]})
def signal(m: Market, n: int = 5, frac: float = 0.2):
    move = lookback(m, n)
    move = move.sub(move.mean(axis=1), axis=0) / m.ret.rolling(60).std()
    busy = m.volume.rolling(n).mean().rolling(252, min_periods=126).rank(pct=True)
    return every(long_short(-move * (1.25 - busy), frac), "W")
