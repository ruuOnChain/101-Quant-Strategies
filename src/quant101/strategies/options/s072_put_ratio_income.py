"""Put ratio spread

Edge: Skew makes far puts expensive in volatility terms. Buying one near put and selling two further
    ones sells that skew and profits in small declines.
Rules: Buy a 40-delta put, sell two 20-delta puts, one month, 75% of capital in notional.
    MODEL-PRICED.
Breaks: A crash through the lower strikes. Below them it is net short a put.
Source: classic | Standard skew trade
"""
from quant101.sdk import Leg, Market, simulate, strategy


@strategy("options", "spy", effect="vrp", grid={"near": [0.35, 0.45], "far": [0.15, 0.25]})
def signal(m: Market, near: float = 0.40, far: float = 0.20, size: float = 0.75):
    return simulate(m, [Leg("P", size, delta=near), Leg("P", -2 * size, delta=far)], 21)
