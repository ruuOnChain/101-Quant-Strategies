"""Risk parity with a trend filter

Edge: Risk parity diversifies but never sells. A trend filter on each asset removes the ones in a
    bear market, which is where risk parity loses most.
Rules: Equal-risk weights. An asset keeps its share if its 10-month trend is positive, otherwise the
    share goes to cash. 8% volatility. Monthly.
Breaks: Whipsaws in every asset at once.
Source: adapted | Clare, Seaton, Smith & Thomas (2016), The Trend Is Our Friend
"""
import numpy as np

from quant101.sdk import Market, cov_at, erc_weights, expanding_months, strategy


@strategy("allocation", "core", effect="trend", grid={"trend": [126, 252], "target": [0.06, 0.12]})
def signal(m: Market, trend: int = 210, target: float = 0.08, n: int = 252):
    up = m.close > m.close.rolling(trend).mean()

    def solve(t, cols):
        C = cov_at(m, t, n, cols)
        w = erc_weights(C)
        w = w * min(1.5, target / np.sqrt(w @ C @ w))
        return w * up.iloc[t][cols].to_numpy(float)

    return expanding_months(m, solve, n)
