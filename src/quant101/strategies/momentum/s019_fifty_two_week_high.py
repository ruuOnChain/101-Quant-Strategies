"""Distance to the 52-week high

Edge: Traders use the 52-week high as an anchor and hesitate to buy near it even when news is good.
    The hesitation delays the move and the stock drifts through the high later.
Rules: Score = close divided by the highest close of the past year. Long the top fifth, short the
    bottom fifth, monthly.
Breaks: Junk rallies, where the stocks furthest from their highs jump the most.
Source: classic | George & Hwang (2004), The 52-Week High and Momentum Investing
"""
from quant101.sdk import Market, every, long_short, strategy


@strategy("momentum", "stocks", effect="lead_return", grid={"n": [189, 378], "frac": [0.1, 0.3]})
def signal(m: Market, n: int = 252, frac: float = 0.2):
    return every(long_short(m.close / m.close.rolling(n).max(), frac), "M")
