"""Intermediate-horizon momentum

Edge: Returns from 12 to 7 months ago predict better than the last 6 months in several studies, and
    they overlap less with short-term reversal.
Rules: Rank by the return between 12 and 7 months ago. Long the top fifth, short the bottom fifth.
    Monthly.
Breaks: The finding is disputed out of sample. Treat it as a diversifier of 12-1, not a replacement.
Source: classic | Novy-Marx (2012), Is Momentum Really Momentum?
"""
from quant101.sdk import Market, every, long_short, strategy


@strategy("momentum", "stocks", effect="lead_return", grid={"far": [210, 294], "near": [105, 147]})
def signal(m: Market, far: int = 252, near: int = 126, frac: float = 0.2):
    return every(long_short(m.close.shift(near) / m.close.shift(far) - 1, frac), "M")
