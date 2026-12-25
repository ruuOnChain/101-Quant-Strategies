"""Income per unit of risk

Edge: Reaching for yield makes investors ignore the risk behind it. Ranking bond funds by income
    over cash per unit of volatility favours the segments that pay honestly.
Rules: Trailing 12-month distribution yield minus the bill rate, divided by volatility. Hold the top
    half with positive scores at inverse volatility. Monthly.
Breaks: An inverted curve makes every score negative and leaves it in cash. Credit volatility is low
    until it is not.
Source: original | Designed for this repository
"""
from quant101.sdk import Market, every, invvol, strategy, top, vol


@strategy("rates", "bonds", effect="yield", grid={"k": [3, 7], "n": [40, 120]})
def signal(m: Market, k: int = 5, n: int = 60):
    income = m.divs.rolling(252).sum().where(m.close.shift(252).notna())
    v = vol(m, n)
    score = income.sub(m.rf * m.ann, axis=0) / v.clip(lower=0.005)
    return every(invvol(top(score, k) & (score > 0), v), "M")
