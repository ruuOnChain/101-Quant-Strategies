"""Local-linear-trend Kalman filter

Edge: Moving averages have a fixed lag. A state-space model estimates level and slope together and
    updates more when price is informative relative to noise.
Rules: Filter each log price with a level-plus-slope model whose noise ratio is fixed. Position =
    filtered slope over its own standard error, capped. Equal risk, weekly.
Breaks: The noise ratio is a trend-speed choice in disguise. A wrong one is just a wrong moving
    average.
Source: adapted | Harvey (1989), Forecasting, Structural Time Series Models and the Kalman Filter
"""
import numpy as np
import pandas as pd

from quant101.sdk import Market, by_risk, every, strategy, vol


@strategy("trend", "multi_asset", effect="trend", grid={"q": [3e-5, 3e-4], "full": [0.75, 1.5]})
def signal(m: Market, q: float = 1e-4, full: float = 1.0):
    # The steady-state gain depends only on q, so solve the Riccati recursion once.
    F, Q, P = np.array([[1, 1], [0, 1.0]]), np.diag([1.0, q]), np.eye(2)
    for _ in range(3000):
        P = F @ P @ F.T + Q
        K = P[:, 0] / (P[0, 0] + 0.1)
        P = P - np.outer(K, P[0])
    y = np.log(m.close).to_numpy()
    lvl, slope, out = np.full(y.shape[1], np.nan), np.zeros(y.shape[1]), np.full(y.shape, np.nan)
    for t in range(len(y)):
        fresh = np.isnan(lvl) & np.isfinite(y[t])
        lvl, slope = np.where(fresh, y[t], lvl + slope), np.where(fresh, 0.0, slope)
        e = np.where(np.isfinite(y[t]), y[t] - lvl, 0.0)
        lvl, slope = lvl + K[0] * e, slope + K[1] * e
        out[t] = slope
    sd = vol(m, 120) / np.sqrt(m.ann)
    z = pd.DataFrame(out, m.index, m.symbols) / (sd * np.sqrt(P[1, 1]))
    return every(by_risk(m, (z / full).clip(-1, 1)), "W")
