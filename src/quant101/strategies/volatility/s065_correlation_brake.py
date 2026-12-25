"""Correlation brake

Edge: Diversification fails when it is needed. Rising average correlation signals that one macro
    factor is taking over and that a balanced portfolio is less balanced than it looks.
Rules: Hold an inverse-volatility portfolio. Scale it by how low the 40-day average pairwise
    correlation is against its two-year range, between 40% and 130%. Weekly.
Breaks: Correlation can rise in rallies as well. It then cuts exposure for no reason.
Source: original | Designed for this repository
"""
from quant101.sdk import Market, every, invvol, strategy, vol


@strategy("volatility", "core", effect="premium", grid={"n": [25, 60], "floor": [0.2, 0.7]})
def signal(m: Market, n: int = 40, floor: float = 0.4):
    z = m.ret / m.ret.rolling(n).std()
    live = z.notna().sum(axis=1).clip(lower=2)
    # Var of the mean of standardised returns = (1 + (N-1) * average correlation) / N.
    rho = ((z.mean(axis=1).rolling(n).var() * live - 1) / (live - 1)).clip(-0.2, 1)
    rank = rho.rolling(504, min_periods=126).rank(pct=True)
    scale = 1.3 - (1.3 - floor) * rank
    return every(invvol(m.close.notna(), vol(m, 60)).mul(scale, axis=0).fillna(0.0), "W")
