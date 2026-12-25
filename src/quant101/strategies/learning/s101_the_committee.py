"""The committee

Edge: The most reliable way to raise a Sharpe ratio is to add a different source of return, not to
    improve an existing one. Trend, carry, reversal and diversification fail at different times.
Rules: Four simple books on the same assets, each scaled to 8% volatility: multi-speed trend,
    trailing yield over cash, one-week reversal inside an uptrend, and equal-risk long. Combine them
    with equal-risk weights on their own past returns, then scale to 10%. Weekly.
Breaks: In a liquidity crisis, all four hold something that has to be sold.
Source: original | Designed for this repository
"""
import numpy as np
import pandas as pd

from quant101.sdk import Market, erc_weights, every, gross, lookback, starts_period, strategy, target_vol, vol, vote


@strategy("learning", "core", effect="trend", grid={"n": [126, 504], "target": [0.07, 0.13]})
def signal(m: Market, n: int = 252, target: float = 0.10):
    v = vol(m).clip(lower=0.02)
    up = m.close > m.close.rolling(200).mean()
    income = m.divs.rolling(252).sum().where(m.close.shift(252).notna()).sub(m.rf * m.ann, axis=0)
    dip = -(lookback(m, 5) / (v / np.sqrt(m.ann / 5)))
    raw = [
        vote(m, (21, 63, 126, 252)) / v,
        income.sub(income.mean(axis=1), axis=0).rank(axis=1, pct=True).sub(0.5) / v,
        dip.clip(0, 2).where(up, 0.0) / v,
        1 / v.where(m.close.notna()),
    ]
    books = [every(target_vol(m, gross(x), 0.08, cap=1.5), "W").ffill().fillna(0.0) for x in raw]
    r = m.ret.fillna(0.0)
    pay = pd.DataFrame({i: (b.shift(2) * r).sum(axis=1) for i, b in enumerate(books)}).to_numpy()
    active = np.stack([b.abs().sum(axis=1).to_numpy() > 0 for b in books], axis=1)
    out, k = np.zeros(pay.shape), np.full(4, 0.25)
    for t in np.flatnonzero(starts_period(m.index, "M")):
        x = pay[max(0, t - n + 1): t + 1]
        ready = active[max(0, t - 60): t + 1].all(axis=0) & (x.std(axis=0) > 1e-6)
        k = np.zeros(4)
        if ready.any():
            C = np.cov(x[:, ready].T).reshape(ready.sum(), -1) + np.eye(ready.sum()) * 1e-8
            k[ready] = erc_weights(C)
        out[t:] = k
    book = sum(b.mul(out[:, i], axis=0) for i, b in enumerate(books))
    return every(target_vol(m, book, target, cap=1.5), "W")
