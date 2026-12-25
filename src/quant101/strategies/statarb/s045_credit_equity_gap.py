"""Credit against its equity hedge

Edge: High-yield bonds are a mix of duration and equity risk. When the bond fund departs from that
    mix it is usually fund flow, which reverses within weeks.
Rules: Regress HYG returns on SPY and IEF over 120 days. Sum the residuals over 20 days and
    standardise. Beyond 1.5 trade HYG against the hedge portfolio, leave inside 0.25.
Breaks: Default cycles, when credit leads equity and the gap is information.
Source: original | Designed for this repository
"""
import numpy as np

from quant101.sdk import Market, band_state, strategy, to_frame


@strategy("statarb", "credit", effect="spread", grid={"n": [90, 180], "enter": [1.25, 2.0]})
def signal(m: Market, n: int = 120, enter: float = 1.5):
    r = m.ret
    y, a, b = r["HYG"], r["SPY"], r["IEF"]
    va, vb, ab = a.rolling(n).var(), b.rolling(n).var(), a.rolling(n).cov(b)
    ya, yb = y.rolling(n).cov(a), y.rolling(n).cov(b)
    det = (va * vb - ab**2).replace(0, np.nan)
    ba, bb = ((ya * vb - yb * ab) / det).clip(-1, 1.5), ((yb * va - ya * ab) / det).clip(-1, 1.5)
    e = (y - ba.shift(1) * a - bb.shift(1) * b).rolling(20).sum()
    side = band_state(e / e.rolling(252, min_periods=126).std(), enter, 0.25, 5.0)
    return to_frame(m, HYG=side / 2, SPY=-side * ba / 2, IEF=-side * bb / 2)
