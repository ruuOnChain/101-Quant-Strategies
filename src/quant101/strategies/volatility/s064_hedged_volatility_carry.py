"""Volatility carry with its own insurance

Edge: Short volatility earns a premium and has unbounded risk. Spending part of the premium on long
    volatility when the curve flattens keeps the income and limits the damage.
Rules: Slope = 1 - VIX/VIX3M. Hold SVXY in proportion to the slope, at most 35%. When the slope is
    negative hold up to 15% VIXY. A volatility target of 10% limits both.
Breaks: Overnight jumps from a steep curve, before the hedge is on.
Source: original | Designed for this repository
"""
import numpy as np

from quant101.sdk import Market, port_vol, strategy, to_frame


@strategy("volatility", "vix_etp", effect="vrp", grid={"full": [0.06, 0.15], "target": [0.07, 0.14]})
def signal(m: Market, full: float = 0.10, target: float = 0.10):
    slope = (1 - m.aux["VIX"] / m.aux["VIX3M"]).ewm(span=3).mean()
    short_vol = (slope / full).clip(0, 1) * 0.35
    long_vol = (-slope / full).clip(0, 1) * 0.15
    w = to_frame(m, SVXY=short_vol, VIXY=long_vol)
    k = (target / port_vol(m, w, 60).replace(0, np.nan)).clip(upper=1.0).fillna(0.0)
    return w.mul(k, axis=0)
