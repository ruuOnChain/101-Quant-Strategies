"""Calm sectors

Edge: Stable businesses are boring and under-owned, and benchmarked managers avoid them because they
    lag in rallies. They have earned market-like returns with less risk.
Rules: Hold the four sectors with the lowest 120-day volatility relative to their beta-implied
    level, at inverse volatility. Monthly.
Breaks: Strong cyclical recoveries, and rate shocks that hit utilities and staples together.
Source: adapted | Ang, Hodrick, Xing & Zhang (2006), The Cross-Section of Volatility and Expected
    Returns
"""
import numpy as np

from quant101.sdk import Market, every, invvol, strategy, top, vol


@strategy("volatility", "sectors", effect="low_risk", grid={"k": [3, 5], "n": [60, 252]})
def signal(m: Market, k: int = 4, n: int = 120):
    r = m.ret
    mkt = r.mean(axis=1)
    beta = r.rolling(n).cov(mkt).div(mkt.rolling(n).var(), axis=0)
    idio = np.sqrt((r.rolling(n).var() - (beta**2).mul(mkt.rolling(n).var(), axis=0)).clip(lower=0) * m.ann)
    risk = beta.rank(axis=1) + idio.rank(axis=1)
    return every(invvol(top(-risk, k), vol(m, n)), "M")
