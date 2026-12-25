"""Breakeven inflation momentum

Edge: Inflation surprises come in runs, because prices are sticky and forecasters anchor. The ratio
    of linkers to nominal bonds therefore trends.
Rules: Average sign of the 1, 3 and 6-month change of log(TIP/IEF). Long the winner and short the
    other in proportion, scaled to 4% volatility. Weekly.
Breaks: Liquidity crises: linkers sell off for reasons unrelated to inflation (2008, 2020).
Source: original | Designed for this repository
"""
import numpy as np
import pandas as pd

from quant101.sdk import Market, every, strategy, target_vol, to_frame


@strategy("rates", "inflation", effect="trend", grid={"scale": [0.7, 1.5], "target": [0.03, 0.05]})
def signal(m: Market, scale: float = 1.0, target: float = 0.04):
    x = np.log(m.close["TIP"] / m.close["IEF"])
    v = sum(np.sign(x - x.shift(int(n * scale))) for n in (21, 63, 126)) / 3
    pair = to_frame(m, TIP=pd.Series(0.5, m.index), IEF=pd.Series(-0.5, m.index))
    return every(target_vol(m, pair, target).mul(v, axis=0).fillna(0.0), "W")
