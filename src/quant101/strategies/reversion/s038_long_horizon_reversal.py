"""Long-horizon country reversal

Edge: Years of outperformance pull in money until valuations are stretched. Over three to five
    years, country winners and losers trade places.
Rules: Score = -(return from 48 months to 12 months ago). Long the top quarter, short the bottom
    quarter. Rebalance quarterly.
Breaks: Structural winners. Being short the US for the decade after 2010 was expensive.
Source: adapted | De Bondt & Thaler (1985); Richards (1997) for countries
"""
from quant101.sdk import Market, every, long_short, strategy


@strategy("reversion", "countries", effect="slow_reversal", grid={"far": [756, 1260], "frac": [0.15, 0.35]})
def signal(m: Market, far: int = 1008, near: int = 252, frac: float = 0.25):
    return every(long_short(-(m.close.shift(near) / m.close.shift(far) - 1), frac), "Q")
