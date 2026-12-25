"""Barbell against bullet

Edge: A barbell of short and long bonds has more convexity than a duration-matched bullet and pays
    for it with yield. When yields are expected to move a lot convexity is cheap, when they are calm
    the bullet wins.
Rules: Match volatility of a SHY+TLT barbell to IEF. Own the barbell and short the bullet when bond
    volatility is rising, the reverse when it is falling. Weekly, 100% gross.
Breaks: Parallel moves without volatility changes give it nothing to earn, and costs remain.
Source: original | Designed for this repository
"""
import numpy as np

from quant101.sdk import Market, every, strategy, to_frame, zscore


@strategy("rates", "treasuries", effect="spread", grid={"fast": [10, 30], "slow": [90, 180]})
def signal(m: Market, fast: int = 20, slow: int = 126):
    r = m.ret
    v = r.ewm(halflife=60, min_periods=60).std()
    wing = (0.5 * v["IEF"] / v["TLT"]).clip(0.1, 0.9)
    body = r["IEF"]
    barbell = 0.5 * v["IEF"] / v["SHY"].clip(lower=1e-5)
    short_leg = barbell.clip(0.1, 1.0)
    spread = np.log1p(wing.shift(1) * r["TLT"] + short_leg.shift(1) * r["SHY"] - body).cumsum()
    rich = zscore(spread, slow)
    rising = np.sign(body.rolling(fast).std() - body.rolling(slow).std())
    side = (0.25 * rising - 0.75 * rich.clip(-2, 2) / 2).fillna(0.0)
    k = side / (wing + short_leg + 1)
    return every(to_frame(m, SHY=k * short_leg, TLT=k * wing, IEF=-k), "W")
