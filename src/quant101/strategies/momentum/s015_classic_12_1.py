"""Twelve-minus-one momentum

Edge: Stocks that beat their peers over the past year keep beating them for a few months. News is
    priced in slowly and winners attract flows. The last month is skipped because it tends to
    reverse.
Rules: Rank by return from 12 months to 1 month ago. Long the top fifth, short the bottom fifth,
    equal weight, dollar-neutral. Rebalance monthly.
Breaks: Momentum crashes: after a bear market the short leg (beaten-down, high-beta stocks) rebounds
    violently.
Source: classic | Jegadeesh & Titman (1993), Returns to Buying Winners and Selling Losers
"""
from quant101.sdk import Market, every, long_short, strategy


@strategy("momentum", "stocks", effect="lead_return", grid={"n": [126, 189], "frac": [0.1, 0.3]})
def signal(m: Market, n: int = 252, skip: int = 21, frac: float = 0.2):
    return every(long_short(m.close.shift(skip) / m.close.shift(n) - 1, frac), "M")
