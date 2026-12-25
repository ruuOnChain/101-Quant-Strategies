"""Duration timing

Edge: The bond premium varies. It is high when the curve is steep and yields are high against their
    own past, and small when investors already expect cuts.
Rules: Average two scores in [0, 1]: the five-year percentile of the 30-year minus 3-month slope and
    of the 30-year yield. Hold that share of long bonds, doubled above 50%, and at most 125%.
    Monthly.
Breaks: High yields that go higher. It averages into the first year of an inflation shock.
Source: adapted | Fama & Bliss (1987); Ilmanen (1995)
"""
from quant101.sdk import Market, every, strategy, to_frame


@strategy("rates", "tlt", effect="curve", grid={"n": [756, 1512], "power": [1.0, 3.0]})
def signal(m: Market, n: int = 1260, power: float = 2.0):
    y = m.aux[["UST3M", "UST30Y"]].rolling(10).mean()
    slope = (y["UST30Y"] - y["UST3M"]).rolling(n, min_periods=252).rank(pct=True)
    level = y["UST30Y"].rolling(n, min_periods=252).rank(pct=True)
    score = (slope + level) / 2
    return every(to_frame(m, TLT=((score - 0.5) * power + 0.5).clip(0, 1.25)), "M")
