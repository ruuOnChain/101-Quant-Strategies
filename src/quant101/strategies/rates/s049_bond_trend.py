"""Bond trend

Edge: Central banks move in small steps in one direction. Yields therefore trend for quarters, and
    inflation expectations adjust slowly.
Rules: Four-horizon trend vote on each bond fund, equal risk, 5% book volatility, weekly.
Breaks: Policy pivots, and years when rates are pinned.
Source: classic | Durham (2015), Momentum and the Term Structure of Interest Rates
"""
from quant101.sdk import Market, by_risk, every, strategy, vote


@strategy("rates", "bonds", effect="trend", grid={"base": [14, 28], "target": [0.03, 0.07]})
def signal(m: Market, base: int = 21, target: float = 0.05):
    return every(by_risk(m, vote(m, [base, 3 * base, 6 * base, 12 * base]), target), "W")
