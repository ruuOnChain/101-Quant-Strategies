"""Inverse volatility

Edge: Expected returns are hard to estimate, volatilities are easy. If Sharpe ratios are similar,
    weighting by one over volatility is close to optimal.
Rules: Weight each asset by the inverse of its volatility, fully invested, monthly.
Breaks: It ignores correlation, so several bond funds together can dominate.
Source: classic | Naive risk parity; see Maillard, Roncalli & Teiletche (2010)
"""
from quant101.sdk import Market, every, invvol, strategy, vol


@strategy("allocation", "core", effect="premium", grid={"n": [40, 120, 252]})
def signal(m: Market, n: int = 60):
    return every(invvol(m.close.notna(), vol(m, n)), "M")
