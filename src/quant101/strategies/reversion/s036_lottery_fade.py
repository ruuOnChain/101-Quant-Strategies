"""Lottery-stock fade

Edge: Investors overpay for stocks that recently had one spectacular day, as for a lottery ticket.
    The premium leaks out over the next month.
Rules: Score = average of the five largest daily returns of the past quarter. Long the lowest fifth,
    short the highest, dollar-neutral. Monthly.
Breaks: Speculative manias, when lottery stocks keep winning (early 2021).
Source: adapted | Bali, Cakici & Whitelaw (2011), Maxing Out; quarterly window
"""
import numpy as np
import pandas as pd

from quant101.sdk import Market, every, long_short, starts_period, strategy


@strategy("reversion", "stocks", effect="low_risk", grid={"n": [21, 126], "k": [3, 10]})
def signal(m: Market, n: int = 63, k: int = 5, frac: float = 0.2):
    r = m.ret.fillna(0.0).to_numpy()
    out = np.full(r.shape, np.nan)
    for t in np.flatnonzero(starts_period(m.index, "M")):
        if t >= n:
            out[t] = np.partition(r[t - n + 1: t + 1], n - k, axis=0)[n - k:].mean(axis=0)
    score = pd.DataFrame(out, m.index, m.symbols).where(m.close.shift(n).notna())
    return every(long_short(-score, frac), "M")
