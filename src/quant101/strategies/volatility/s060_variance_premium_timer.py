"""Variance-premium timer

Edge: The gap between implied and realised variance measures how much investors pay for protection.
    When they overpay, holding equity has been well rewarded in the following quarter.
Rules: Premium = VIX squared minus 21-day realised variance. Exposure = its percentile over two
    years, scaled to 0-150%. Weekly.
Breaks: Realised volatility explodes first and implied follows. The premium turns negative after the
    loss.
Source: adapted | Bollerslev, Tauchen & Zhou (2009), Expected Stock Returns and Variance Risk Premia
"""
from quant101.sdk import Market, every, strategy, to_frame


@strategy("volatility", "spy", effect="panic", grid={"n": [252, 756], "win": [10, 42]})
def signal(m: Market, n: int = 504, win: int = 21):
    realised = (m.ret["SPY"] ** 2).rolling(win).mean() * m.ann
    prem = (m.aux["VIX"] / 100) ** 2 - realised
    rank = prem.rolling(n, min_periods=126).rank(pct=True)
    return every(to_frame(m, SPY=1.5 * rank), "W")
