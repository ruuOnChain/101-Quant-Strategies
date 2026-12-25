"""Oil curve spread

Edge: Two funds hold the same commodity at different points of the futures curve. Their ratio drifts
    with roll yield and swings around the drift when the front contract is squeezed.
Rules: Residual of log(USO/USL) from its own 60-day linear trend, in standard deviations. Beyond 1.5
    go against it, leave at zero. Both legs equal.
Breaks: April 2020: the front of the curve collapsed and both funds changed their mandate.
Source: original | Designed for this repository
"""
import numpy as np
import pandas as pd

from quant101.sdk import Market, band_state, strategy, to_frame


@strategy("statarb", "oil", effect="spread", grid={"n": [40, 90], "enter": [1.25, 2.0]})
def signal(m: Market, n: int = 60, enter: float = 1.5):
    y = np.log(m.close["USO"] / m.close["USL"])
    x = pd.Series(np.arange(len(y), dtype=float), y.index)
    slope = y.rolling(n).cov(x) / x.rolling(n).var()
    e = y - y.rolling(n).mean() - slope * (n - 1) / 2
    sse = (y.rolling(n).var() - slope**2 * x.rolling(n).var()).clip(lower=1e-10)
    side = band_state(e / np.sqrt(sse), enter, 0.0, 5.0)
    return to_frame(m, USO=side / 2, USL=-side / 2)
