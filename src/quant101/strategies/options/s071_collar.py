"""Zero-cost style collar

Edge: Not a source of return. It converts equity into a bounded payoff, financing the put with a
    call. Useful to investors who would otherwise sell at the bottom.
Rules: Own the index, buy a two-month 25-delta put and sell a 25-delta call. MODEL-PRICED.
Breaks: Skew makes the put dearer than the call, so long-run return is below a plain mix of index
    and cash.
Source: classic | Israelov & Klein (2016), Risk and Return of Equity Index Collar Strategies
"""
from quant101.sdk import Leg, Market, simulate, strategy


@strategy("options", "spy", effect="premium", grid={"put": [0.15, 0.35], "call": [0.15, 0.35]})
def signal(m: Market, put: float = 0.25, call: float = 0.25, tenor: int = 42):
    return simulate(m, [Leg("P", 1.0, delta=put), Leg("C", -1.0, delta=call)], tenor, stock=1.0)
