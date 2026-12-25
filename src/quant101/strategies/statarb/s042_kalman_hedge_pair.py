"""Kalman-filtered size spread

Edge: Large and small caps share the market factor, but the hedge ratio drifts. A filter that tracks
    the ratio separates temporary deviations from slow changes.
Rules: Model log(IWM) = a + b*log(SPY) with random-walk coefficients. The one-step forecast error,
    scaled by its own forecast deviation and smoothed over 5 days, is the signal. Enter at 1, leave
    at 0.
Breaks: A filter that adapts too fast explains the signal away. One that adapts too slowly is a
    static regression.
Source: adapted | Elliott, van der Hoek & Malcolm (2005), Pairs Trading; time-varying hedge ratio
"""
import numpy as np
import pandas as pd

from quant101.sdk import Market, band_state, strategy, to_frame


@strategy("statarb", "index", effect="spread", grid={"q": [3e-6, 3e-5], "enter": [0.75, 1.25]})
def signal(m: Market, q: float = 1e-5, enter: float = 1.0):
    a, b = ("IWM", "SPY") if {"IWM", "SPY"} <= set(m.symbols) else m.symbols[:2]
    y, x = np.log(m.close[a]).to_numpy(), np.log(m.close[b]).to_numpy()
    y, x = y - y[np.isfinite(y)][0], x - x[np.isfinite(x)][0]
    th, P, R = np.array([0.0, 1.0]), np.eye(2) * 0.05, 4e-4
    err, hedge = np.full(len(y), np.nan), np.ones(len(y))
    for t in range(len(y)):
        if not (np.isfinite(y[t]) and np.isfinite(x[t])):
            continue
        P = P + q * np.eye(2)
        H = np.array([1.0, x[t]])
        S = H @ P @ H + R
        e = y[t] - H @ th
        K = P @ H / S
        th, P = th + K * e, P - np.outer(K, H @ P)
        err[t], hedge[t] = e, np.clip(th[1], 0.3, 2.0)
    e = pd.Series(err, m.index)
    side = band_state(e.ewm(span=5).mean() / e.ewm(halflife=126, min_periods=126).std(), enter, 0.0)
    return to_frame(m, **{a: side / (1 + hedge), b: -side * hedge / (1 + hedge)})
