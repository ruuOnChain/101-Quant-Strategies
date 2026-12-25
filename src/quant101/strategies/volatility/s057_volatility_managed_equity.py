"""Volatility-managed equity

Edge: Volatility is persistent and expected returns do not rise with it one for one. Holding less
    when risk is high improves return per unit of risk.
Rules: Hold 12% divided by forecast volatility, at most 150%. The forecast blends a fast and a slow
    EWMA. Trades are skipped until exposure is off by more than 10%.
Breaks: V-shaped recoveries: volatility is still high when the rebound starts.
Source: classic | Moreira & Muir (2017), Volatility-Managed Portfolios
"""
from quant101.sdk import Market, strategy, vol


@strategy("volatility", "spy", effect="vol_managed", grid={"target": [0.08, 0.16], "fast": [5, 21]})
def signal(m: Market, target: float = 0.12, fast: int = 10):
    v = 0.6 * vol(m, 2 * fast) + 0.4 * vol(m, 120)
    return (target / v.clip(lower=0.05)).clip(upper=1.5).fillna(0.0)
