"""Momentum with crash control

Edge: The risk of momentum is highly predictable, its return is not. Scaling by the strategy's own
    recent volatility cuts exposure before most crashes.
Rules: Build the 12-1 long-short book. Scale it to 10% volatility using the last 126 days of what
    today's holdings would have done, with gross exposure limited to 2. Monthly.
Breaks: Crashes that start from calm markets. Leverage is then at its highest.
Source: classic | Barroso & Santa-Clara (2015), Momentum Has Its Moments
"""
from quant101.sdk import Market, every, long_short, lookback, strategy, target_vol


@strategy("momentum", "stocks", effect="lead_return", grid={"target": [0.07, 0.14], "n": [63, 189]})
def signal(m: Market, target: float = 0.10, n: int = 126):
    w = long_short(lookback(m, 252, skip=21), 0.2)
    return every(target_vol(m, w, target, n), "M")
