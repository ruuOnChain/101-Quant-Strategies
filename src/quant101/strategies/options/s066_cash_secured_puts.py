"""Cash-secured put writing

Edge: Implied volatility is on average higher than the volatility that follows, because put buyers
    pay for certainty. The writer collects the difference and carries the crash risk.
Rules: Sell a one-month put at 35 delta on 100% of capital, hold to expiry, repeat. Cash earns the
    bill rate. MODEL-PRICED.
Breaks: Fast falls. The premium of a year can go in one month.
Source: classic | Cboe PutWrite methodology, out of the money; Coval & Shumway (2001)
"""
from quant101.sdk import Leg, Market, simulate, strategy


@strategy("options", "spy", effect="vrp", grid={"delta": [0.25, 0.5], "tenor": [10, 42]})
def signal(m: Market, delta: float = 0.35, tenor: int = 21):
    return simulate(m, [Leg("P", -1.0, delta=delta)], tenor)
