"""Donchian channel ensemble

Edge: A new high means every holder of the last N days is in profit and nobody is waiting to sell at
    break-even. Using several channel lengths avoids depending on one lucky N.
Rules: For each channel, go long on a close at the N-day high and short at the N-day low. Leave when
    price closes beyond the midpoint of the channel. Average the channels, equal risk.
Breaks: False breakouts in ranges. Losses are small and frequent, gains rare and large.
Source: adapted | Donchian channel rule; ensemble as in Zarattini, Pagani & Barbon (2025)
"""
from quant101.sdk import Market, by_risk, latch, strategy


@strategy("trend", "multi_asset", effect="trend", grid={"scale": [0.75, 1.5]})
def signal(m: Market, scale: float = 1.0):
    total = 0.0
    for n in (int(x * scale) for x in (20, 50, 100, 200)):
        hi, lo = m.close.rolling(n).max(), m.close.rolling(n).min()
        mid = (hi + lo) / 2
        up = latch(m.close >= hi, m.close < mid)
        down = latch(m.close <= lo, m.close > mid)
        total = total + (up - down)
    return by_risk(m, total / 4)
