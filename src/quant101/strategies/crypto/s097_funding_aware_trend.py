"""Trend that refuses crowded funding

Edge: A trend with modest funding is driven by spot buyers. The same trend with extreme funding
    rests on leverage and tends to end in a liquidation.
Rules: Four-horizon trend vote per coin at equal risk, 20% volatility. Cut a position in proportion
    to how much funding it pays, to zero at an annual 40%. Every week.
Breaks: The final phase of a mania, which it leaves early.
Source: original | Designed for this repository
"""
import numpy as np

from quant101.sdk import Market, by_risk, every, strategy, vote


@strategy("crypto", "crypto", effect="trend", grid={"limit": [0.2, 0.8], "base": [7, 21]})
def signal(m: Market, limit: float = 0.4, base: int = 14):
    v = vote(m, [base, 2 * base, 4 * base, 8 * base])
    paid = m.funding.rolling(7).mean() * m.ann * np.sign(v)
    keep = (1 - paid.clip(lower=0) / limit).clip(0, 1)
    return every(by_risk(m, v * keep, 0.20, cap=1.5), "W")
