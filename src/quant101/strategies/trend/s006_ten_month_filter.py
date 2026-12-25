"""Ten-month moving-average allocation

Edge: Large losses cluster below the long-run average, because volatility and forced selling do.
    Stepping aside does not raise returns much, but it removes most of the deep drawdowns.
Rules: Hold each asset at equal weight while its close is above its 210-day average, otherwise hold
    cash for that slice. Check monthly.
Breaks: Fast V-shaped recoveries. It sells low, buys back higher and lags in every strong bull
    market.
Source: classic | Faber (2007), A Quantitative Approach to Tactical Asset Allocation
"""
from quant101.sdk import Market, every, strategy


@strategy("trend", "core", effect="trend", grid={"n": [126, 168, 252]})
def signal(m: Market, n: int = 210):
    live = m.close.rolling(n).mean().notna()
    share = 1 / live.sum(axis=1).clip(lower=1)
    return every((m.close > m.close.rolling(n).mean()).astype(float).mul(share, axis=0), "M")
