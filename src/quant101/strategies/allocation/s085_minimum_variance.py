"""Minimum variance with a cap

Edge: The minimum-variance portfolio needs no return forecast, and in stocks it has beaten the index
    per unit of risk because low-risk stocks were underpriced.
Rules: Minimise variance over long-only weights capped at 6% per stock, with a shrunk one-year
    covariance. Monthly.
Breaks: Concentrates in defensive sectors and lags strong bull markets.
Source: classic | Clarke, de Silva & Thorley (2006), Minimum-Variance Portfolios in the U.S. Equity
    Market
"""
from quant101.sdk import Market, cov_at, expanding_months, qp_weights, strategy


@strategy("allocation", "stocks", effect="low_risk", grid={"n": [126, 504], "cap": [0.04, 0.10]})
def signal(m: Market, n: int = 252, cap: float = 0.06):
    return expanding_months(m, lambda t, cols: qp_weights(cov_at(m, t, n, cols), cap=cap), n)
