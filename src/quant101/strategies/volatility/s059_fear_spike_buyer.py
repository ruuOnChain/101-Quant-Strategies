"""Fear-spike buyer

Edge: At panic levels, the marginal seller is a risk limit or a margin clerk. Compensation for
    taking the other side is highest then.
Rules: Buy when VIX stands 1.5 standard deviations above its 60-day mean and closes below the
    previous day, or stays above that level. Hold until the z-score falls below 0.25.
Breaks: The second month of a real crisis. September 2008 looked like a buying opportunity.
Source: adapted | Nagel (2012), Evaporating Liquidity
"""
from quant101.sdk import Market, latch, strategy, to_frame, zscore


@strategy("volatility", "spy", effect="panic", grid={"enter": [1.0, 2.0], "n": [40, 120]})
def signal(m: Market, enter: float = 1.5, n: int = 60):
    z = zscore(m.aux["VIX"], n)
    return to_frame(m, SPY=latch(z > enter, z < 0.25))
