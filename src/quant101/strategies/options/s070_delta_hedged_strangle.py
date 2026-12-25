"""Delta-hedged strangle

Edge: Hedging the direction every day leaves a nearly pure position in implied minus realised
    volatility: the variance premium itself.
Rules: Sell a one-month 25-delta strangle at notional equal to capital and flatten delta daily with
    the index. MODEL-PRICED.
Breaks: Gaps cannot be hedged. Losses grow with the square of the move.
Source: classic | Bakshi & Kapadia (2003), Delta-Hedged Gains and the Negative Market Volatility
    Risk Premium
"""
from quant101.sdk import Leg, Market, simulate, strategy


@strategy("options", "spy", effect="vrp", grid={"delta": [0.15, 0.4], "tenor": [15, 42]})
def signal(m: Market, delta: float = 0.25, tenor: int = 21):
    return simulate(m, [Leg("P", -1.0, delta=delta), Leg("C", -1.0, delta=delta)], tenor, hedge=True)
