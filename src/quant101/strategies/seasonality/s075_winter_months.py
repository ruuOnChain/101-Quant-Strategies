"""Winter equities, summer bonds

Edge: Stock returns have been higher from November to April in most countries and centuries.
    Holidays, risk appetite and flows are the usual explanations, none is proven.
Rules: Stocks from November through April, 7-10 year Treasuries from May through October.
Breaks: One bet per year means luck dominates. Many summers were excellent.
Source: classic | Bouman & Jacobsen (2002), The Halloween Indicator
"""
import pandas as pd

from quant101.sdk import Market, next_session, strategy, to_frame


@strategy("seasonality", "spy_ief", effect="winter", grid={"first": [10, 12], "last": [3, 5]})
def signal(m: Market, first: int = 11, last: int = 4):
    month = next_session(m.index).month
    winter = pd.Series(((month >= first) | (month <= last)).astype(float), m.index)
    return to_frame(m, SPY=winter, IEF=1 - winter)
