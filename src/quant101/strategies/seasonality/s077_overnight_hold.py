"""Overnight hold

Edge: Most of the historical equity premium was earned while the exchange was closed. Holding
    overnight carries gap risk that day traders refuse to take.
Rules: Buy at the close, sell at the next open, but only when the index closed above its 200-day
    average.
Breaks: Costs. Two trades a day need an edge of several basis points each night. Most accounts
    cannot get that.
Source: adapted | Cooper, Cliff & Gulen (2008), Return Differences between Trading and Non-Trading
    Hours
"""
from quant101.sdk import Market, Orders, flat, strategy


@strategy("seasonality", "spy", effect="overnight", grid={"trend": [100, 250]})
def signal(m: Market, trend: int = 200):
    ma = m.close.rolling(trend).mean()
    return Orders(flat(m), (m.close > ma).astype(float))
