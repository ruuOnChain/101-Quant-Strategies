"""Drawdown ladder

Edge: Distance from the peak is a trend signal that every investor watches and that forces some of
    them to act. Cutting in steps converts one timing decision into several small ones.
Rules: Start fully invested at equal weight. Measure each asset's drawdown from its one-year high in
    units of its own monthly volatility. Scale out linearly between 1 and 3 units, back in on the
    same scale. Weekly.
Breaks: Quick dips that recover: each one costs a round trip.
Source: original | Designed for this repository
"""
import numpy as np

from quant101.sdk import Market, every, strategy, vol


@strategy("trend", "core", effect="trend", grid={"near": [0.5, 1.5], "far": [2.5, 4.0]})
def signal(m: Market, near: float = 1.0, far: float = 3.0):
    depth = 1 - m.close / m.close.rolling(252, min_periods=200).max()
    units = depth / (vol(m, 120) / np.sqrt(12))
    keep = ((far - units) / (far - near)).clip(0, 1)
    return every(keep.div(depth.notna().sum(axis=1).clip(lower=1), axis=0), "W")
