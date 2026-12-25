"""Iron condor

Edge: Sells the expensive middle of the distribution on both sides and buys the wings back, so the
    maximum loss is known before the trade.
Rules: Sell 20-delta put and call, buy 7-delta wings, one-month expiry, on twice the capital in
    notional. MODEL-PRICED.
Breaks: Wings are relatively expensive because of skew. After costs the edge is thin.
Source: classic | Standard defined-risk volatility sale
"""
from quant101.sdk import Leg, Market, simulate, strategy


@strategy("options", "spy", effect="vrp", grid={"body": [0.15, 0.3], "wing": [0.04, 0.10]})
def signal(m: Market, body: float = 0.20, wing: float = 0.07, tenor: int = 21, size: float = 2.0):
    legs = [Leg("P", -size, delta=body), Leg("C", -size, delta=body),
            Leg("P", size, delta=wing), Leg("C", size, delta=wing)]
    return simulate(m, legs, tenor)
