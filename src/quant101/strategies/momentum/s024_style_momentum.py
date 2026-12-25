"""Style momentum

Edge: Flows into value, growth, quality or small caps persist for quarters because allocators follow
    recent performance with a lag.
Rules: Rank style funds by their 6-month return in excess of the group. Long the top three, short
    the bottom three. Monthly.
Breaks: Abrupt style rotations, for example November 2020.
Source: adapted | Barberis & Shleifer (2003), Style Investing
"""
from quant101.sdk import Market, equal, every, lookback, strategy, top


@strategy("momentum", "styles", effect="lead_return", grid={"n": [63, 189, 252], "k": [2, 4]})
def signal(m: Market, n: int = 126, k: int = 3):
    score = lookback(m, n)
    live = (score.notna().sum(axis=1) >= 2 * k).to_numpy()[:, None]
    return every((equal(top(score, k) & live) - equal(top(-score, k) & live)) / 2, "M")
