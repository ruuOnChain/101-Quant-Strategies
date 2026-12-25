"""Residual momentum

Edge: Raw momentum is partly a bet on whichever factor worked last year. Removing the market leaves
    stock-specific news, which is under-reacted to and carries much less crash risk.
Rules: Regress a year of daily returns on the equal-weight market. Score = sum of residuals from
    month 12 to month 1 divided by their standard deviation. Long the top fifth, short the bottom
    fifth, monthly.
Breaks: Periods when only macro factors matter and stock-specific news is ignored.
Source: adapted | Blitz, Huij & Martens (2011), Residual Momentum; one factor, daily data
"""
from quant101.sdk import Market, every, long_short, strategy


@strategy("momentum", "stocks", effect="lead_return", grid={"n": [189, 378], "frac": [0.1, 0.3]})
def signal(m: Market, n: int = 252, frac: float = 0.2):
    r = m.ret
    mkt = r.mean(axis=1)
    beta = r.rolling(n).cov(mkt).div(mkt.rolling(n).var(), axis=0)
    e = r - beta.shift(1).mul(mkt, axis=0)
    e = e.shift(21)
    score = e.rolling(n - 21).sum() / e.rolling(n - 21).std()
    return every(long_short(score, frac), "M")
