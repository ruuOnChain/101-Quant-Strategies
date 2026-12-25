"""Put spreads only when premium is rich

Edge: The variance premium changes over time and is sometimes negative. Selling only when implied
    volatility is clearly above the recent realised level avoids selling insurance below cost.
Rules: When VIX is at least 1.15 times 21-day realised volatility and the VIX curve is upward
    sloping, sell a 30-delta put and buy a 10-delta put. One month. MODEL-PRICED.
Breaks: Calm before the storm: premium looks rich exactly because realised volatility is low.
Source: adapted | Carr & Wu (2009), Variance Risk Premiums; gate is ours
"""
import numpy as np

from quant101.sdk import Leg, Market, simulate, strategy


@strategy("options", "spy", effect="vrp", grid={"rich": [1.0, 1.3], "short": [0.2, 0.4]})
def signal(m: Market, rich: float = 1.15, short: float = 0.30, size: float = 2.0):
    realised = m.ret["SPY"].rolling(21).std() * np.sqrt(m.ann) * 100
    gate = (m.aux["VIX"] > rich * realised) & (m.aux["VIX"] < m.aux["VIX3M"])
    return simulate(m, [Leg("P", -size, delta=short), Leg("P", size, delta=0.10)], 21, gate=gate)
