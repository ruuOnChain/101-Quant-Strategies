"""Gold-silver ratio

Edge: Both metals share monetary demand, silver adds an industrial part. The ratio stretches in
    panics and recoveries and usually comes back.
Rules: z-score of log(gold/silver) over 120 days. Beyond 1.75, short the rich metal and buy the
    cheap one. Leave inside 0.25, give up beyond 4. Legs sized by inverse volatility.
Breaks: The ratio can re-base for years, as after 2011.
Source: classic | Ratio trading; band exits and volatility-matched legs are ours
"""
import numpy as np

from quant101.sdk import Market, band_state, invvol, strategy, to_frame, vol, zscore


@strategy("statarb", "gold_silver", effect="spread", grid={"n": [80, 180], "enter": [1.25, 2.25]})
def signal(m: Market, n: int = 120, enter: float = 1.75):
    z = zscore(np.log(m.close["GLD"] / m.close["SLV"]), n)
    side = band_state(z, enter, 0.25, 4.0)
    size = invvol(m.close.notna(), vol(m, 60))
    return to_frame(m, GLD=side * size["GLD"], SLV=-side * size["SLV"])
