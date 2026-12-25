"""Overnight-intraday tug of war

Edge: Some stocks are bought overnight by one group and sold intraday by another. When the gap
    between the two becomes extreme over a week, the losing side has overpaid for speed and price
    drifts back.
Rules: Score = 5-day overnight return minus 5-day intraday return. Go against the sum of both, but
    weight it by the size of the disagreement. Long-short fifths, weekly.
Breaks: Steady institutional accumulation during the day, which does not reverse.
Source: adapted | Inspired by Lou, Polk & Skouras (2019), A Tug of War
"""
import numpy as np

from quant101.sdk import Market, every, long_short, strategy


@strategy("reversion", "stocks", effect="reversal", grid={"n": [3, 10], "frac": [0.1, 0.3]})
def signal(m: Market, n: int = 5, frac: float = 0.2):
    night = np.log(m.open / m.close.shift(1)).rolling(n).sum()
    day = np.log(m.close / m.open).rolling(n).sum()
    sd = m.ret.rolling(60).std() * np.sqrt(n)
    fight = 1 + (night - day).abs() / sd
    return every(long_short(-(night + day) / sd * fight, frac), "W")
