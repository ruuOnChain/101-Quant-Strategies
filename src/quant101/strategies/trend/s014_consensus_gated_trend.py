"""Trend gated by cross-asset agreement

Edge: Trend following earns most when many markets move on one macro theme. If assets trend but
    their trends are weak and scattered, the signals are mostly noise.
Rules: Compute the four-horizon vote per asset. Scale the whole book by the average absolute vote
    across assets, ranked against its own last three years. Weekly.
Breaks: Agreement also means concentration. When the theme ends, everything reverses together.
Source: original | Designed for this repository
"""
from quant101.sdk import Market, by_risk, every, strategy, vote


@strategy("trend", "multi_asset", effect="trend", grid={"window": [504, 1000], "floor": [0.0, 0.5]})
def signal(m: Market, window: int = 756, floor: float = 0.25):
    v = vote(m, (21, 63, 126, 252))
    force = v.abs().mean(axis=1)
    rank = force.rolling(window, min_periods=252).rank(pct=True)
    return every(by_risk(m, v).mul(floor + (1 - floor) * rank, axis=0), "W")
