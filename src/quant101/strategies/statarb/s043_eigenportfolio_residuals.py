"""Eigenportfolio residual reversion

Edge: A few principal components explain most common stock moves. What remains is mostly order flow,
    and order flow mean-reverts.
Rules: Each month extract 5 eigenportfolios from a year of standardised returns. Each day regress
    the last 60 returns of every stock on them, fit an Ornstein-Uhlenbeck process to the cumulative
    residual and trade its s-score: enter beyond 1.25, leave inside 0.5. Only names with a half-life
    under 25 days.
Breaks: Quant deleveraging, August 2007. Everyone holds the same residuals.
Source: classic | Avellaneda & Lee (2010), Statistical Arbitrage in the U.S. Equities Market
"""
import numpy as np
import pandas as pd

from quant101.sdk import Market, band_state, starts_period, strategy


@strategy("statarb", "stocks", effect="spread", grid={"factors": [3, 8], "enter": [1.0, 1.5]})
def signal(m: Market, factors: int = 5, enter: float = 1.25, n: int = 252, win: int = 60):
    r = m.ret.to_numpy()
    T, N = r.shape
    month = starts_period(m.index, "M")
    s, Q = np.full((T, N), np.nan), None
    for t in range(n, T):
        if month[t] or Q is None:
            x = r[t - n + 1: t + 1]
            ok = np.isfinite(x).all(axis=0)
            if ok.sum() <= 2 * factors:
                continue
            sd = x[:, ok].std(axis=0)
            C = np.corrcoef(x[:, ok].T)
            v = np.linalg.eigh(C)[1][:, -factors:]
            Q = np.zeros((N, factors))
            Q[ok] = v / sd[:, None]
        y = np.nan_to_num(r[t - win + 1: t + 1])
        F = np.column_stack([np.ones(win), y @ Q])
        e = y - F @ np.linalg.lstsq(F, y, rcond=None)[0]
        X = e.cumsum(axis=0)
        a, b = X[:-1], X[1:]
        am, bm = a.mean(0), b.mean(0)
        va = ((a - am) ** 2).sum(0) + 1e-18
        phi = ((a - am) * (b - bm)).sum(0) / va
        c = bm - phi * am
        noise = (b - c - phi * a).std(axis=0)
        good = ok & (phi > 0) & (phi < 0.5 ** (1 / 25))
        mean = np.where(good, c / np.where(good, 1 - phi, 1), 0)
        eq = noise / np.sqrt(np.where(good, 1 - phi**2, 1)) + 1e-12
        s[t] = np.where(good, -(mean - mean[good].mean() if good.any() else mean) / eq, np.nan)
    side = band_state(s, enter, 0.5)
    side = side - side.mean(axis=1, keepdims=True)
    k = np.maximum(np.abs(side).sum(axis=1, keepdims=True), N / 4)
    return pd.DataFrame(side / k, m.index, m.symbols)
