"""Covered calls

Edge: Selling upside beyond a level you would be happy to sell at turns uncertain gains into income.
    The premium contains a volatility risk premium, but a smaller one than puts.
Rules: Own the index, sell a one-month 30-delta call against it, repeat at expiry. MODEL-PRICED.
Breaks: Strong recoveries. It keeps all the downside and gives up the rebound.
Source: classic | Whaley (2002), Return and Risk of CBOE Buy Write Monthly Index
"""
from quant101.sdk import Leg, Market, simulate, strategy


@strategy("options", "spy", effect="vrp", grid={"delta": [0.2, 0.45], "tenor": [10, 42]})
def signal(m: Market, delta: float = 0.30, tenor: int = 21):
    return simulate(m, [Leg("C", -1.0, delta=delta)], tenor, stock=1.0)
