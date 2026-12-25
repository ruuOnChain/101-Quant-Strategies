"""Country momentum

Edge: Country indices react slowly to macro news, since most investors keep a home bias and
    rebalance rarely. Relative strength across countries persists for 3 to 12 months.
Rules: Rank countries on 6-month return, skipping the last week. Long the top quarter, short the
    bottom quarter, weighted by inverse volatility within each side. Monthly.
Breaks: Currency shocks and policy surprises that flip a whole region overnight.
Source: adapted | Asness, Liew & Stevens (1997), Parallels Between the Cross-Sectional
    Predictability...
"""
from quant101.sdk import Market, every, invvol, long_short, lookback, strategy, vol


@strategy("momentum", "countries", effect="lead_return", grid={"n": [84, 189, 252], "frac": [0.15, 0.35]})
def signal(m: Market, n: int = 126, frac: float = 0.25):
    side = long_short(lookback(m, n, skip=5), frac)
    v = vol(m, 60)
    longs, shorts = invvol(side > 0, v), invvol(side < 0, v)
    return every((longs - shorts) / 2, "M")
