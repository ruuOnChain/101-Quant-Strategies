"""Range-compression breakout

Edge: Volatility clusters, but it also cycles. After a very quiet stretch positions are crowded and
    stops sit close, so the first break out of the range travels further than usual.
Rules: When the 10-day range is in the lowest quarter of its past year, watch the 10-day channel.
    Trade a close outside it in that direction for 15 sessions at equal risk.
Breaks: Quiet markets that stay quiet: many small false breaks.
Source: adapted | Crabel (1990), Day Trading with Short Term Price Patterns and Opening Range
    Breakout
"""
from quant101.sdk import Market, by_risk, strategy


@strategy("volatility", "multi_asset", effect="trend", grid={"n": [7, 15], "hold": [10, 30]})
def signal(m: Market, n: int = 10, hold: int = 15, quiet: float = 0.25):
    hi, lo = m.close.rolling(n).max().shift(1), m.close.rolling(n).min().shift(1)
    width = (hi - lo) / m.close
    tight = width.rolling(252, min_periods=126).rank(pct=True) < quiet
    hit = ((m.close > hi).astype(float) - (m.close < lo).astype(float)).where(tight & ((m.close > hi) | (m.close < lo)))
    return by_risk(m, hit.ffill(limit=hold - 1).fillna(0.0))
