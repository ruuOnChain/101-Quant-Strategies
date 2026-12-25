"""Equal risk contribution

Edge: A 60/40 portfolio gets about 90% of its risk from stocks. Equalising risk contributions,
    correlations included, spreads the bet over all sources of return.
Rules: Solve for long-only weights with equal contributions to variance from a shrunk one-year
    covariance. Scale to 8% volatility with at most 1.5 times leverage. Monthly.
Breaks: Stocks and bonds falling together, as in 2022.
Source: classic | Maillard, Roncalli & Teiletche (2010), Equally Weighted Risk Contribution
    Portfolios
"""
import numpy as np

from quant101.sdk import Market, cov_at, erc_weights, expanding_months, strategy


@strategy("allocation", "core", effect="premium", grid={"n": [126, 378], "target": [0.06, 0.12]})
def signal(m: Market, n: int = 252, target: float = 0.08):
    def solve(t, cols):
        C = cov_at(m, t, n, cols)
        w = erc_weights(C)
        return w * min(1.5, target / np.sqrt(w @ C @ w))

    return expanding_months(m, solve, n)
