"""Skew-harvesting risk reversal

Edge: Puts trade at higher implied volatility than calls at the same distance. Selling the put to
    buy the call takes equity exposure and is paid for it.
Rules: Sell a 25-delta put, buy a 25-delta call, two-month expiry, notional equal to capital, only
    when VIX is below its one-year 90th percentile. MODEL-PRICED.
Breaks: It is equity risk with a twist. Large falls hurt as much as owning the index.
Source: adapted | Bali & Murray (2013), Does Risk-Neutral Skewness Predict the Cross Section; index
    version with a gate
"""
from quant101.sdk import Leg, Market, simulate, strategy


@strategy("options", "spy", effect="vrp", grid={"delta": [0.15, 0.35], "tenor": [21, 63]})
def signal(m: Market, delta: float = 0.25, tenor: int = 42):
    vix = m.aux["VIX"]
    gate = vix < vix.rolling(252, min_periods=60).quantile(0.9)
    return simulate(m, [Leg("P", -1.0, delta=delta), Leg("C", 1.0, delta=delta)], tenor, gate=gate)
