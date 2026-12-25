"""Cointegrated country pairs

Edge: Economies with the same exports or the same central bank are priced off the same factors. A
    stationary spread between them is a tradable long-run relation.
Rules: Every quarter test all pairs over two years: regress one log price on the other, then run a
    Dickey-Fuller regression on the residual. Keep the 8 most stationary pairs with a hedge ratio
    between 0.4 and 2.5. Enter at 1.75 standard deviations, exit at 0.25, stop at 4.
Breaks: Testing 190 pairs always finds some. Many formed pairs are luck and drift apart.
Source: adapted | Engle & Granger (1987); Vidyamurthy (2004), Pairs Trading
"""
import numpy as np
import pandas as pd

from quant101.sdk import Market, band_state, starts_period, strategy


@strategy("statarb", "countries", effect="spread", grid={"pairs": [5, 12], "enter": [1.5, 2.25]})
def signal(m: Market, pairs: int = 8, enter: float = 1.75, n: int = 504):
    p = np.log(m.close).to_numpy()
    starts = [t for t in np.flatnonzero(starts_period(m.index, "Q")) if t >= n]
    w = np.zeros(p.shape)
    a, b = np.triu_indices(p.shape[1], 1)
    for t0, t1 in zip(starts, starts[1:] + [len(p)]):
        x = p[t0 - n + 1: t0 + 1]
        ok = np.isfinite(x).all(axis=0)
        keep = ok[a] & ok[b]
        i, j = a[keep], b[keep]
        if len(i) == 0:
            continue
        mx = x.mean(axis=0)
        xi, xj = x[:, i] - mx[i], x[:, j] - mx[j]
        h = (xi * xj).sum(0) / (xj**2).sum(0)
        e = xi - h * xj
        lag, de = e[:-1], np.diff(e, axis=0)
        g = (lag * de).sum(0) / (lag**2).sum(0)
        t = g / np.sqrt(((de - g * lag) ** 2).sum(0) / (n - 2) / (lag**2).sum(0))
        t = np.where((h > 0.4) & (h < 2.5), t, np.inf)
        best = np.argsort(t, kind="stable")[:pairs]
        best = best[t[best] < -2.5]
        i, j, h = i[best], j[best], h[best]
        z = ((p[t0:t1, i] - mx[i]) - h * (p[t0:t1, j] - mx[j])) / e[:, best].std(axis=0)
        s = band_state(z, enter, 0.25, 4.0) / pairs
        for k in range(len(best)):
            w[t0:t1, i[k]] += s[:, k] / (1 + h[k])
            w[t0:t1, j[k]] -= s[:, k] * h[k] / (1 + h[k])
    return pd.DataFrame(w * 1.5, m.index, m.symbols)
