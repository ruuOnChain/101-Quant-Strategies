"""Trend confirmed by acceleration

Edge: Trends are born with rising momentum and die with fading momentum. Asking the 3-month pace to
    be at least the 12-month pace skips the last part of old trends.
Rules: Take the sign of the 12-month return. Full size when the last 3 months ran at the same sign
    and a faster pace, half size when only the sign agrees, flat when it does not. Weekly.
Breaks: Skips slow and steady trends that never accelerate.
Source: adapted | Trend-acceleration idea, e.g. Chen & Yu (2013), with volatility-neutral grading
"""
import numpy as np

from quant101.sdk import Market, by_risk, every, strategy


@strategy("trend", "multi_asset", effect="trend", grid={"slow": [189, 315], "fast": [42, 84]})
def signal(m: Market, slow: int = 252, fast: int = 63):
    p = np.log(m.close)
    a, b = (p - p.shift(slow)) / slow, (p - p.shift(fast)) / fast
    agree = np.sign(a) == np.sign(b)
    size = 0.5 * agree + 0.5 * (agree & (b.abs() > a.abs()))
    return every(by_risk(m, np.sign(a) * size), "W")
