"""Regression-slope trend with a significance filter

Edge: A trend that explains most of the price path is different from a start and end point that
    happen to be far apart. The t-statistic of the slope measures that in one number.
Rules: Regress log price on time over 120 days. Position = clip(t / 40, -1, 1), zero when |t| < 10.
    Residuals are autocorrelated, so t is a score here, not a p-value. Weekly.
Breaks: Regime changes: the regression still sees the old trend for weeks.
Source: adapted | Linear-regression trend signals; thresholds chosen for overlapping daily prices
"""
import numpy as np
import pandas as pd

from quant101.sdk import Market, by_risk, every, strategy


@strategy("trend", "multi_asset", effect="trend", grid={"n": [90, 180], "floor": [5, 15]})
def signal(m: Market, n: int = 120, floor: float = 10):
    y = np.log(m.close)
    x = pd.Series(np.arange(len(y), dtype=float), y.index)
    mx, my = x.rolling(n).mean(), y.rolling(n).mean()
    sxx = n * (n**2 - 1) / 12
    sxy = y.mul(x, axis=0).rolling(n).sum() - my.mul(mx, axis=0) * n
    slope = sxy / sxx
    sse = (y.rolling(n).var() * (n - 1) - slope**2 * sxx).clip(lower=1e-12)
    t = slope / np.sqrt(sse / (n - 2) / sxx)
    return every(by_risk(m, (t / 40).clip(-1, 1).where(t.abs() > floor, 0.0)), "W")
