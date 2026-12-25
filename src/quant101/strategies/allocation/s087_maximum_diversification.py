"""Maximum diversification

Edge: If every asset pays the same reward per unit of risk, the portfolio with the highest ratio of
    average volatility to portfolio volatility is the best one.
Rules: Maximise the diversification ratio over long-only weights: minimum variance on the
    correlation matrix, then divide by volatility. Cap each asset at 30% before rescaling. Monthly.
Breaks: Loads on the oddest asset, whether or not it earns anything.
Source: classic | Choueifaty & Coignard (2008), Toward Maximum Diversification
"""
import numpy as np

from quant101.sdk import Market, cov_at, expanding_months, qp_weights, strategy


@strategy("allocation", "multi_asset", effect="premium", grid={"n": [126, 378], "cap": [0.2, 0.5]})
def signal(m: Market, n: int = 252, cap: float = 0.3):
    def solve(t, cols):
        C = cov_at(m, t, n, cols)
        sd = np.sqrt(np.diag(C))
        w = qp_weights(C / np.outer(sd, sd), cap=cap) / sd
        return w / w.sum()

    return expanding_months(m, solve, n)
