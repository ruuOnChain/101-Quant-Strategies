"""Betting against beta

Edge: Investors who cannot borrow buy high-beta stocks to get more return. That makes them
    expensive, so low-beta stocks earn more per unit of risk.
Rules: Estimate beta from a year of daily returns, shrunk halfway to 1. Long the lowest-beta fifth
    scaled up to beta 1, short the highest-beta fifth scaled down to beta 1. Gross exposure at most
    2. Monthly.
Breaks: Funding stress. Leveraged low-beta books are sold when margins rise, as in 2008 and March
    2020.
Source: adapted | Frazzini & Pedersen (2014), Betting Against Beta
"""
import numpy as np

from quant101.sdk import Market, every, long_short, strategy


@strategy("momentum", "stocks", effect="low_risk", grid={"n": [126, 504], "frac": [0.1, 0.3]})
def signal(m: Market, n: int = 252, frac: float = 0.2):
    r = m.ret
    mkt = r.mean(axis=1)
    beta = 0.5 + 0.5 * r.rolling(n).cov(mkt).div(mkt.rolling(n).var(), axis=0)
    side = long_short(-beta, frac) * 2
    longs, shorts = side.clip(lower=0), side.clip(upper=0)
    lo, hi = (longs * beta).sum(axis=1).clip(lower=0.3), -(shorts * beta).sum(axis=1).clip(upper=-0.3)
    w = longs.div(lo, axis=0) + shorts.div(hi, axis=0)
    return every(w.mul((2 / w.abs().sum(axis=1).replace(0, np.nan)).clip(upper=1), axis=0).fillna(0.0), "M")
