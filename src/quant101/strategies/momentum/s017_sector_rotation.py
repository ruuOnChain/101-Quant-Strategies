"""Sector rotation with an absolute filter

Edge: Industry trends last longer than company news, because capital spending and analyst revisions
    move slowly. The absolute filter avoids owning the best house on a burning street.
Rules: Average the 3, 6 and 12-month returns. Hold the top three sectors at equal weight, but only
    those with a positive average. Missing slots stay in cash. Monthly.
Breaks: Leadership changes at market turns: it owns last cycle's winners in the first months of the
    new one.
Source: adapted | Moskowitz & Grinblatt (1999), Do Industries Explain Momentum?
"""
from quant101.sdk import Market, every, lookback, strategy, top


@strategy("momentum", "sectors", effect="trend", grid={"k": [2, 4], "speed": [0.75, 1.25]})
def signal(m: Market, k: int = 3, speed: float = 1.0):
    score = sum(lookback(m, int(n * speed)) for n in (63, 126, 252)) / 3
    return every((top(score, k) & (score > 0)).astype(float) / k, "M")
