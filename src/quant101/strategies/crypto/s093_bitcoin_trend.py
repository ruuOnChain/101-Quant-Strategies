"""Bitcoin trend

Edge: Bitcoin has no cash flows to anchor its price, so adoption, narrative and leverage create long
    self-reinforcing moves.
Rules: Average the signs of the 1, 2, 4 and 8-week returns. Long only, sized to 25% volatility, at
    most 100%. Trade when exposure is off by more than 10%.
Breaks: Sideways months with 10% swings in both directions.
Source: adapted | Liu & Tsyvinski (2021), Risks and Returns of Cryptocurrency
"""
from quant101.sdk import Market, strategy, vol, vote


@strategy("crypto", "btc", effect="trend", grid={"scale": [2.0, 4.0], "target": [0.15, 0.4]})
def signal(m: Market, scale: float = 3.0, target: float = 0.25):
    v = vote(m, [int(n * scale) for n in (7, 14, 28, 56)])
    return (v.clip(lower=0) * (target / vol(m, 40))).clip(upper=1.0).fillna(0.0)
