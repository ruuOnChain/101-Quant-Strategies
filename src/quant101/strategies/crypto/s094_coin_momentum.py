"""Cross-sectional coin momentum

Edge: Attention spreads slowly across coins and retail flows chase recent winners. The effect lives
    on a scale of weeks, not months as in stocks.
Rules: Rank coins by 4-week return divided by volatility, skipping the last day. Long the top
    quarter, short the bottom quarter, sized to 15% volatility. Weekly.
Breaks: Rebounds after liquidation cascades: the worst coins bounce hardest.
Source: adapted | Liu, Tsyvinski & Wu (2022), Common Risk Factors in Cryptocurrency
"""
from quant101.sdk import Market, every, long_short, lookback, strategy, target_vol, vol


@strategy("crypto", "crypto", effect="lead_return", grid={"n": [14, 56], "frac": [0.15, 0.35]})
def signal(m: Market, n: int = 28, frac: float = 0.25):
    w = long_short(lookback(m, n, skip=1) / vol(m, 40), frac)
    return every(target_vol(m, w, 0.15, 60, cap=1.0), "W")
