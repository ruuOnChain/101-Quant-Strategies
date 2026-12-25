"""Mean-variance with heavy shrinkage

Edge: Plain mean-variance optimisation maximises estimation error. Shrinking expected returns most
    of the way to equal Sharpe ratios keeps a small, honest amount of information from the data.
Rules: Expected Sharpe of each asset = 80% common value + 20% own 12-month trend score. Solve
    long-only mean-variance with a shrunk covariance and a 35% cap. Monthly.
Breaks: With shrinkage it behaves like risk parity, without it like a momentum fund. There is no
    free middle.
Source: adapted | Jorion (1986); DeMiguel, Garlappi & Uppal (2009); trend prior is ours
"""
import numpy as np

from quant101.sdk import Market, cov_at, erc_weights, expanding_months, lookback, qp_weights, strategy


@strategy("allocation", "core", effect="premium", grid={"own": [0.1, 0.4], "cap": [0.25, 0.5]})
def signal(m: Market, own: float = 0.2, cap: float = 0.35, n: int = 252):
    past = lookback(m, 252)

    def solve(t, cols):
        C = cov_at(m, t, n, cols)
        sd = np.sqrt(np.diag(C))
        score = np.clip(past.iloc[t][cols].to_numpy() / sd, -1.5, 1.5)
        mu = ((1 - own) * 0.4 + own * score) * sd
        flat_risk = erc_weights(C)
        aversion = max(mu @ flat_risk, 0.005) / (flat_risk @ C @ flat_risk)
        return qp_weights(aversion * C, mu, cap)

    return expanding_months(m, solve, n)
