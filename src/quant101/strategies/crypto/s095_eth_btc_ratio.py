"""ETH/BTC ratio reversion

Edge: The two largest coins share most of their drivers. Rotation between them overshoots within
    weeks and is corrected by large holders who rebalance.
Rules: z-score of log(ETH/BTC) over 45 days. Beyond 1.75 trade against it with both legs at 50%.
    Leave inside 0.25, stop beyond 3.5.
Breaks: Structural changes such as the Merge or ETF launches, when the ratio trends for months.
Source: classic | Ratio reversion with a stop
"""
import numpy as np

from quant101.sdk import Market, band_state, strategy, to_frame, zscore


@strategy("crypto", "btc_eth", effect="spread", grid={"n": [30, 75], "enter": [1.25, 2.0]})
def signal(m: Market, n: int = 45, enter: float = 1.75):
    side = band_state(zscore(np.log(m.close["ETH"] / m.close["BTC"]), n), enter, 0.25, 3.5)
    return to_frame(m, ETH=side / 2, BTC=-side / 2)
