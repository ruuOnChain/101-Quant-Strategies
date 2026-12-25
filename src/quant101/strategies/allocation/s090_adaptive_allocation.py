"""Adaptive asset allocation

Edge: Momentum says what to own, covariance says how much. Each corrects the other's typical
    mistake: a concentrated momentum book and a minimum-variance portfolio full of falling assets.
Rules: Take the better half of assets by 6-month return, keep those with a positive return, then
    minimise variance among them with a 50% cap. Monthly.
Breaks: Correlation shifts right after a rebalance.
Source: adapted | Butler, Philbrick & Gordillo (2012), Adaptive Asset Allocation
"""
import numpy as np

from quant101.sdk import Market, cov_at, expanding_months, lookback, qp_weights, strategy


@strategy("allocation", "core", effect="trend", grid={"look": [63, 189, 252], "n": [40, 120]})
def signal(m: Market, look: int = 126, n: int = 60):
    past = lookback(m, look)

    def solve(t, cols):
        s = past.iloc[t][cols].to_numpy()
        pick = np.flatnonzero((s >= np.median(s)) & (s > 0))
        w = np.zeros(len(cols))
        if len(pick):
            sub = [cols[i] for i in pick]
            w[pick] = qp_weights(cov_at(m, t, n, sub), cap=0.5) * min(1.0, 0.5 * len(pick))
        return w

    return expanding_months(m, solve, max(look, n))
