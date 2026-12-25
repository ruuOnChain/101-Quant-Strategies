"""Two-day RSI pullback

Edge: Two or three days of selling in an uptrend are usually liquidity demand, not news. Whoever
    provides the liquidity gets paid when it ends.
Rules: Index above its 200-day average and RSI(2) below 10: buy at the next open. Sell when RSI(2)
    closes above 65. Equal slice per index.
Breaks: The first leg of a bear market looks like a pullback. There is no stop.
Source: classic | Connors & Alvarez (2009), Short Term Trading Strategies That Work
"""
from quant101.sdk import Market, latch, rsi, strategy


@strategy("reversion", "index", effect="reversal", grid={"low": [5, 15], "high": [50, 80], "trend": [150, 250]})
def signal(m: Market, low: float = 10, high: float = 65, trend: int = 200):
    r = rsi(m.close, 2)
    return latch((r < low) & (m.close > m.close.rolling(trend).mean()), r > high) / len(m.symbols)
