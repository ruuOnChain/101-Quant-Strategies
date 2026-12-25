"""Quiet momentum

Edge: Big jumps get attention and are priced quickly. A long run of small moves in one direction
    goes unnoticed, so the drift that follows is stronger.
Rules: Among stocks with 12-1 momentum in the top or bottom 40%, prefer those whose return came from
    many small days: information discreteness = sign(momentum) x (share of down days - share of up
    days). Trade the quieter half. Monthly.
Breaks: Quiet winners are often low-volatility stocks, so the strategy lags in speculative rallies.
Source: adapted | Da, Gurun & Warachka (2014), Frog in the Pan
"""
import numpy as np

from quant101.sdk import Market, equal, every, strategy


@strategy("momentum", "stocks", effect="lead_return", grid={"n": [189, 315], "pool": [0.3, 0.5]})
def signal(m: Market, n: int = 252, pool: float = 0.4):
    r = m.ret.shift(21)
    mom = m.close.shift(21) / m.close.shift(n) - 1
    downs = (r < 0).rolling(n - 21).mean() - (r > 0).rolling(n - 21).mean()
    quiet = -(np.sign(mom) * downs).where(mom.notna())
    rank = mom.rank(axis=1, pct=True)
    longs, shorts = rank > 1 - pool, rank <= pool
    q_long, q_short = quiet.where(longs), quiet.where(shorts)
    longs &= q_long.ge(q_long.median(axis=1), axis=0)
    shorts &= q_short.ge(q_short.median(axis=1), axis=0)
    return every((equal(longs) - equal(shorts)) / 2, "M")
