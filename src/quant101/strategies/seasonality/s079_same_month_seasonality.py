"""Same-calendar-month seasonality

Edge: Stocks that did well in a given calendar month in the past tend to do well in that month
    again. Dividends, reporting seasons and industry cycles repeat every year.
Rules: At month-end, average each stock's excess return in the coming calendar month over all
    earlier years (at least 3). Long the top fifth, short the bottom fifth for that month.
Breaks: Averages over few years are noisy, and turnover is close to 100% a month.
Source: classic | Heston & Sadka (2008), Seasonality in the Cross-Section of Stock Returns
"""
import numpy as np
import pandas as pd

from quant101.sdk import Market, days_left_in_month, long_short, strategy


@strategy("seasonality", "stocks", effect="same_month", grid={"years": [2, 5], "frac": [0.1, 0.3]})
def signal(m: Market, years: int = 3, frac: float = 0.2):
    ends = np.flatnonzero(days_left_in_month(m.index) == 0)
    p = m.close.iloc[ends]
    r = p.pct_change(fill_method=None)
    r = r.sub(r.mean(axis=1), axis=0)
    score = pd.DataFrame(np.nan, p.index, p.columns)
    for i in range(len(p)):
        coming = p.index[i].month % 12 + 1
        past = r.iloc[: i + 1][r.index[: i + 1].month == coming]
        score.iloc[i] = past.mean().where(past.count() >= years)
    return long_short(score, frac).reindex(m.index)
