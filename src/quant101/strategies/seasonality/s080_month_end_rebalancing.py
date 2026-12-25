"""Front-running the monthly rebalance

Edge: Balanced funds must sell what went up and buy what went down to get back to 60/40. They do it
    in the last days of the month, whatever the price.
Rules: Five sessions before month-end compare month-to-date returns of stocks and long bonds. If the
    gap exceeds 1%, short the winner and buy the loser for the last four sessions.
Breaks: Funds have started to rebalance earlier, and trending months overpower the flow.
Source: adapted | Etula, Rinne, Suominen & Vaittinen (2020), Dash for Cash; Harvey, Mazzoleni &
    Melone (2025)
"""
import numpy as np
import pandas as pd

from quant101.sdk import Market, Orders, day_of_month, days_left_in_month, strategy


@strategy("seasonality", "stock_bond", effect="month_end_rebalance", grid={"gap": [0.005, 0.02], "days": [3, 5]})
def signal(m: Market, gap: float = 0.01, days: int = 4):
    left, day = days_left_in_month(m.index), day_of_month(m.index)
    ends = m.close.where(pd.Series(left == 0, m.index)).ffill().shift(1)
    mtd = m.close / ends - 1
    diff = (mtd["SPY"] - mtd["TLT"]).where(day > 3)
    side = -np.sign(diff).where(diff.abs() > gap, 0.0).fillna(0.0)
    go = side.where(left == days)
    w = pd.DataFrame({"SPY": go * 0.5, "TLT": -go * 0.5})
    out = pd.DataFrame(np.nan, m.index, m.symbols)
    out[left == 1] = 0.0  # filled at the close of the last session
    return Orders(w, out)
