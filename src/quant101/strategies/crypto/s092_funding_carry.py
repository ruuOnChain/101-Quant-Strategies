"""Funding carry across coins

Edge: Perpetual funding is what leveraged longs pay to stay long. Being short the coins with the
    highest funding and long those with the lowest collects it with little market exposure.
Rules: Average funding over 7 days. Long the quarter with the lowest, short the quarter with the
    highest, inverse volatility within each side. Every three days.
Breaks: High funding goes with strong momentum. The short leg can double in a week.
Source: adapted | Schmeling, Schrimpf & Todorov (2023), Crypto Carry; cross-sectional version
"""
import numpy as np
import pandas as pd

from quant101.sdk import Market, invvol, long_short, strategy, vol


@strategy("crypto", "crypto", effect="funding", grid={"n": [3, 14], "frac": [0.15, 0.35]})
def signal(m: Market, n: int = 7, frac: float = 0.25):
    score = -m.funding.where(m.close.notna()).rolling(n).mean()
    side = long_short(score, frac)
    v = vol(m, 30)
    w = (invvol(side > 0, v) - invvol(side < 0, v)) / 2
    day = (m.index - pd.Timestamp("2000-01-01")).days
    return w.where(pd.Series(day % 3 == 0, m.index), np.nan)
