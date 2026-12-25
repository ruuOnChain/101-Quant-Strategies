"""Distance pairs

Edge: Two stocks that moved together for a year share drivers. When they separate without a common
    cause, arbitrageurs close the gap.
Rules: Every quarter pick the 20 pairs with the smallest squared distance between normalised prices
    over the past year. Trade a pair when its gap exceeds 2 formation standard deviations, close it
    when the gap is gone.
Breaks: Mergers, spin-offs and real divergence. Crowding has shrunk the edge since the early 2000s.
Source: classic | Gatev, Goetzmann & Rouwenhorst (2006), Pairs Trading
"""
import numpy as np
import pandas as pd

from quant101.sdk import Market, band_state, starts_period, strategy


@strategy("statarb", "stocks", effect="spread", grid={"pairs": [10, 40], "enter": [1.5, 2.5]})
def signal(m: Market, pairs: int = 20, enter: float = 2.0, n: int = 252):
    p = np.log(m.close).to_numpy()
    starts = [t for t in np.flatnonzero(starts_period(m.index, "Q")) if t >= n]
    w = np.zeros(p.shape)
    iu = np.triu_indices(p.shape[1], 1)
    for t0, t1 in zip(starts, starts[1:] + [len(p)]):
        x = p[t0 - n: t0 + 1]
        x = x - x[0]
        ok = np.isfinite(x).all(axis=0)
        x = np.where(ok, x, 0.0)
        ss = (x**2).sum(axis=0)
        d = ss[:, None] + ss[None] - 2 * x.T @ x
        d = np.where(ok[:, None] & ok[None], d, np.inf)[iu]
        best = np.argsort(d, kind="stable")[:pairs]
        best = best[np.isfinite(d[best])]
        i, j = iu[0][best], iu[1][best]
        gap = (p[t0:t1, i] - p[t0 - n, i]) - (p[t0:t1, j] - p[t0 - n, j])
        s = band_state(gap / (x[:, i] - x[:, j]).std(axis=0), enter, 0.0, 6.0) / (2 * pairs) * 2
        for k in range(len(best)):
            w[t0:t1, i[k]] += s[:, k]
            w[t0:t1, j[k]] -= s[:, k]
    return pd.DataFrame(w, m.index, m.symbols)
