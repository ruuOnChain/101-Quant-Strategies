"""Minimum expected shortfall

Edge: Variance treats a gain like a loss. Minimising the average of the worst 5% of days targets
    what hurts and reacts to fat tails that a covariance matrix cannot see.
Rules: Minimise historical 95% expected shortfall over two years of daily returns, long-only, 35%
    cap, solved as a linear programme. Scale to a 1% daily shortfall, at most 1.5 times. Monthly.
Breaks: Uses about 25 observations per solve. The next tail event is usually a different one.
Source: classic | Rockafellar & Uryasev (2000), Optimization of Conditional Value-at-Risk
"""
import numpy as np
from scipy.optimize import linprog

from quant101.sdk import Market, expanding_months, strategy


@strategy("allocation", "core", effect="premium", grid={"cap": [0.25, 0.5], "limit": [0.007, 0.014]})
def signal(m: Market, cap: float = 0.35, limit: float = 0.010, n: int = 504, tail: float = 0.05):
    def solve(t, cols):
        R = m.ret.iloc[t - n + 1: t + 1][cols].fillna(0.0).to_numpy()
        k = R.shape[1]
        # Variables: weights, value-at-risk, one excess loss per day.
        c = np.concatenate([np.zeros(k), [1.0], np.full(n, 1 / (tail * n))])
        A = np.hstack([-R, -np.ones((n, 1)), -np.eye(n)])
        eq = np.concatenate([np.ones(k), np.zeros(n + 1)])[None]
        lim = [(0, max(cap, 1.01 / k))] * k + [(None, None)] + [(0, None)] * n
        res = linprog(c, A, np.zeros(n), eq, [1.0], lim, method="highs")
        return res.x[:k] * min(1.5, limit / max(res.fun, 1e-6)) if res.success else None

    return expanding_months(m, solve, n)
