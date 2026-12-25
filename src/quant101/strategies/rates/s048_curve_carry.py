"""Carry along the Treasury curve

Edge: A bond earns its yield plus the price gain from rolling down the curve. If yields follow a
    random walk, which they nearly do, that carry is the expected return.
Rules: Estimate carry and roll per unit of duration for 5, 10 and 30-year points from the slope
    against bills. Hold the bucket with the best positive carry per unit of risk. Full size is 6%
    volatility, reached when carry pays 0.5 per unit of risk. The rest sits in short notes. Monthly.
Breaks: Hiking cycles. In 2022 carry was positive at the start and every bucket lost.
Source: adapted | Koijen, Moskowitz, Pedersen & Vrugt (2018), Carry
"""
import pandas as pd

from quant101.sdk import Market, every, strategy, to_frame, top, vol


@strategy("rates", "treasuries", effect="curve", grid={"target": [0.04, 0.09], "full": [0.3, 0.8]})
def signal(m: Market, target: float = 0.06, full: float = 0.5, smooth: int = 21):
    y = m.aux[["UST3M", "UST5Y", "UST10Y", "UST30Y"]].rolling(smooth).mean()
    v = vol(m, 60)
    slope = pd.DataFrame({"IEI": y["UST5Y"] - y["UST3M"], "IEF": y["UST10Y"] - y["UST3M"],
                          "TLT": y["UST30Y"] - y["UST3M"]}) / 100
    per_risk = (slope / v[slope.columns]).where(slope > 0)
    pick = top(per_risk, 1, need=1)
    w = (target / v[slope.columns] * (per_risk / full).clip(0, 1.5)).clip(upper=1.5).where(pick, 0.0)
    idle = 1 - w.sum(axis=1).clip(upper=1)
    return every(to_frame(m, SHY=idle, **{c: w[c] for c in w}), "M")
