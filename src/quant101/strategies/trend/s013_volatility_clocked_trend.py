"""Trend on a volatility clock

Edge: Information arrives in bursts. A 6-month window holds little news in quiet markets and years
    of it in a crisis. Counting time in units of variance makes the trend window adapt to it.
Rules: Speed up the lookback when volatility is above its two-year median and slow it down when it
    is below, by blending a 60-day and a 240-day signal. Equal risk, weekly.
Breaks: Volatility spikes without news flow, such as the 2010 flash crash, speed it up for nothing.
Source: original | Designed for this repository
"""
import numpy as np

from quant101.sdk import Market, by_risk, every, strategy, vol


@strategy("trend", "multi_asset", effect="trend", grid={"fast": [40, 90], "slow": [180, 300]})
def signal(m: Market, fast: int = 60, slow: int = 240):
    v = vol(m, 40)
    hot = (np.log(v / v.rolling(504, min_periods=252).median()) / 0.5 + 0.5).clip(0, 1)
    risk = v / np.sqrt(m.ann)
    p = np.log(m.close)

    def score(n):
        return ((p - p.shift(n)) / (risk * np.sqrt(n))).clip(-1, 1)

    return every(by_risk(m, hot * score(fast) + (1 - hot) * score(slow)), "W")
