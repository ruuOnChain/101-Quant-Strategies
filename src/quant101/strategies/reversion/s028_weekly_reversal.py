"""Weekly cross-sectional reversal

Edge: Losers of the past week were often sold by someone who had to. Buying them and selling the
    week's winners is paid market making.
Rules: Every week, long the fifth of stocks with the worst 5-day return, short the fifth with the
    best. Equal weight.
Breaks: Costs. Turnover is enormous and the gross edge per trade is only a few basis points in large
    caps.
Source: classic | Lehmann (1990); Jegadeesh (1990), Evidence of Predictable Behavior of Security
    Returns
"""
from quant101.sdk import Market, every, long_short, lookback, strategy


@strategy("reversion", "stocks", effect="reversal", grid={"n": [3, 10], "frac": [0.1, 0.3]})
def signal(m: Market, n: int = 5, frac: float = 0.2):
    return every(long_short(-lookback(m, n), frac), "W")
