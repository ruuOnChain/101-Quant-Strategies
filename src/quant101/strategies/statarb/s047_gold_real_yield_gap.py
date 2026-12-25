"""Gold against real yields

Edge: Gold competes with inflation-linked bonds: both protect purchasing power, only one pays
    interest. When gold moves without the linkers, the move is often speculative.
Rules: Regress log gold on log TIP and log IEF over one year. Buy gold when the residual is below
    -1.5 standard deviations, leave at the mean. Long or cash, never short.
Breaks: The relation broke after 2022, when central banks bought gold regardless of real yields.
Source: adapted | Erb & Harvey (2013), The Golden Dilemma; residual trading rule is ours
"""
import numpy as np

from quant101.sdk import Market, band_state, strategy, to_frame


@strategy("statarb", "gold_tips", effect="spread", grid={"n": [180, 378], "enter": [1.0, 2.0]})
def signal(m: Market, n: int = 252, enter: float = 1.5):
    y, a, b = (np.log(m.close[s]) for s in ("GLD", "TIP", "IEF"))
    va, vb, ab = a.rolling(n).var(), b.rolling(n).var(), a.rolling(n).cov(b)
    ya, yb = y.rolling(n).cov(a), y.rolling(n).cov(b)
    det = (va * vb - ab**2).replace(0, np.nan)
    ba, bb = (ya * vb - yb * ab) / det, (yb * va - ya * ab) / det
    e = (y - y.rolling(n).mean()) - ba * (a - a.rolling(n).mean()) - bb * (b - b.rolling(n).mean())
    sse = (y.rolling(n).var() - ba * ya - bb * yb).clip(lower=1e-8)
    return to_frame(m, GLD=np.maximum(band_state(e / np.sqrt(sse), enter, 0.0), 0.0))
