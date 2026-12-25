"""Semivariance scaling

Edge: Investors dislike losses, not variance. An asset whose volatility comes from upward moves is
    less risky than its volatility says.
Rules: Weight each asset by one over its downside deviation. Scale the book to 10% volatility and
    cut it further when downside deviation exceeds upside deviation across the book. Weekly.
Breaks: Assets with small, regular gains and hidden crash risk look safest right before the crash.
Source: original | Designed for this repository
"""
import numpy as np

from quant101.sdk import Market, every, gross, strategy, target_vol


@strategy("volatility", "core", effect="premium", grid={"n": [60, 180], "target": [0.07, 0.13]})
def signal(m: Market, n: int = 120, target: float = 0.10):
    r = m.ret
    down = np.sqrt((r.clip(upper=0) ** 2).ewm(halflife=n / 2, min_periods=60).mean() * m.ann)
    up = np.sqrt((r.clip(lower=0) ** 2).ewm(halflife=n / 2, min_periods=60).mean() * m.ann)
    w = target_vol(m, gross(1 / down.clip(lower=0.005)), target, cap=1.5)
    tilt = (up / down).mean(axis=1).clip(0.6, 1.0)
    return every(w.mul(tilt, axis=0).fillna(0.0), "W")
