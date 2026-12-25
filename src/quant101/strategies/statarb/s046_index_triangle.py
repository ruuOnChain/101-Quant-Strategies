"""Index triangle

Edge: The major US indices overlap heavily. When one runs ahead of the average of the others within
    a month, rotation flows are usually behind it, and they mean-revert.
Rules: For each index, log price minus the average log price of the group, as a 40-day z-score.
    Weight = -z clipped to 2, demeaned, 100% gross. Trade weekly.
Breaks: A long one-way leadership, such as growth in 2020.
Source: original | Designed for this repository
"""
import numpy as np

from quant101.sdk import Market, every, strategy, zscore


@strategy("statarb", "index", effect="spread", grid={"n": [25, 60], "clip": [1.5, 3.0]})
def signal(m: Market, n: int = 40, clip: float = 2.0):
    p = np.log(m.close)
    z = zscore(p.sub(p.mean(axis=1), axis=0), n).clip(-clip, clip)
    w = -z.sub(z.mean(axis=1), axis=0)
    return every((w / (clip * len(m.symbols) / 2)).fillna(0.0), "W")
