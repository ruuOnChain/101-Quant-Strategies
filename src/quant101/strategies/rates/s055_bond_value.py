"""Bond value and trend

Edge: Yields revert to their multi-year average very slowly, so value alone is early. Waiting for
    the trend to turn in the same direction removes most of the waiting.
Rules: Value = 10-year yield minus its five-year average, in standard deviations. Trend = sign of
    the 3-month change in the long bond. Long when both are positive, short when both are negative,
    half size when only trend speaks. 8% volatility.
Breaks: Secular trends in rates: 40 years of falling yields kept value neutral or wrong.
Source: adapted | Asness, Moskowitz & Pedersen (2013), Value and Momentum Everywhere
"""
import numpy as np

from quant101.sdk import Market, every, lookback, strategy, to_frame, vol


@strategy("rates", "tlt", effect="curve", grid={"n": [756, 1512], "fast": [42, 126]})
def signal(m: Market, n: int = 1260, fast: int = 63, target: float = 0.08):
    y = m.aux["UST10Y"]
    r = y.rolling(n, min_periods=252)
    value = np.sign(((y - r.mean()) / r.std()).where(lambda z: z.abs() > 0.25, 0.0))
    trend = np.sign(lookback(m, fast)["TLT"])
    side = trend.where(trend * value > 0, trend * 0.5 * (value == 0)) + 0.25 * value
    return every(to_frame(m, TLT=side.clip(-1, 1) * (target / vol(m)["TLT"]).clip(upper=1.5)), "W")
