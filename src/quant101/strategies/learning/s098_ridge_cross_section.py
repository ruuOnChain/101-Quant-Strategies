"""Ridge regression on ranked signals

Edge: Single signals are weak and overlap. A heavily regularised linear model learns how to weigh
    them without the freedom to memorise noise.
Rules: Eight price and volume features, ranked each month across stocks. Every January fit a ridge
    regression of next-month ranked returns on all earlier months, with the last month held out so
    that labels never overlap the present. Long-short fifths.
Breaks: The training period has to resemble the future. It learns momentum in calm years and gets a
    crash.
Source: adapted | Gu, Kelly & Xiu (2020), Empirical Asset Pricing via Machine Learning; linear and
    small on purpose
"""
import numpy as np
import pandas as pd

from quant101.sdk import Market, long_short, lookback, starts_period, strategy


@strategy("learning", "stocks", effect="lead_return", grid={"alpha": [0.1, 10.0], "frac": [0.1, 0.3]})
def signal(m: Market, alpha: float = 1.0, frac: float = 0.2, warm: int = 24):
    v = m.ret.rolling(60).std()
    raw = [lookback(m, 5), lookback(m, 21), lookback(m, 126, 21), lookback(m, 252, 21),
           m.close / m.close.rolling(252).max(), v, m.ret.rolling(21).max(),
           m.volume.rolling(21).mean() / m.volume.rolling(252).mean().replace(0, np.nan)]
    rows = np.flatnonzero(starts_period(m.index, "M"))
    X = np.stack([(f.iloc[rows].rank(axis=1, pct=True) - 0.5).to_numpy() for f in raw], axis=2)
    p = m.close.iloc[rows]
    fwd = (p.shift(-1) / p - 1).rank(axis=1, pct=True).to_numpy() - 0.5  # label of row i is known at row i+1
    ok = np.isfinite(X).all(axis=2)
    score, coef = np.full(p.shape, np.nan), None
    for i in range(warm, len(rows)):
        if coef is None or m.index[rows[i]].month == 1:
            train = ok[:i] & np.isfinite(fwd[:i])
            if train.sum() < 200:
                continue
            A, b = X[:i][train], fwd[:i][train]
            coef = np.linalg.solve(A.T @ A / len(b) + alpha * 0.05 * np.eye(A.shape[1]), A.T @ b / len(b))
        score[i] = np.where(ok[i], X[i] @ coef, np.nan)
    return long_short(pd.DataFrame(score, p.index, p.columns), frac).reindex(m.index)
