"""NYSE sessions from published holiday rules.

Month-end and pre-holiday signals must know the schedule *in advance*. Reading "the
last row of the month" off the price index is a classic silent look-ahead: on the day
itself you cannot see that no further row will follow. Rules avoid the problem.
"""
from __future__ import annotations

from functools import lru_cache

import numpy as np
import pandas as pd
from pandas.tseries.holiday import (
    AbstractHolidayCalendar,
    GoodFriday,
    Holiday,
    USLaborDay,
    USMartinLutherKingJr,
    USMemorialDay,
    USPresidentsDay,
    USThanksgivingDay,
    nearest_workday,
    sunday_to_monday,
)


class _NYSE(AbstractHolidayCalendar):
    rules = [
        Holiday("NewYear", month=1, day=1, observance=sunday_to_monday),
        USMartinLutherKingJr, USPresidentsDay, GoodFriday, USMemorialDay,
        Holiday("Juneteenth", month=6, day=19, start_date="2022-01-01", observance=nearest_workday),
        Holiday("Independence", month=7, day=4, observance=nearest_workday),
        USLaborDay, USThanksgivingDay,
        Holiday("Christmas", month=12, day=25, observance=nearest_workday),
    ]


@lru_cache(maxsize=1)
def _schedule() -> pd.DatetimeIndex:
    days = pd.bdate_range("1995-01-01", "2035-12-31")
    return days.difference(_NYSE().holidays(days[0], days[-1]))


def trading_days(start, end) -> pd.DatetimeIndex:
    s = _schedule()
    return s[(s >= pd.Timestamp(start)) & (s <= pd.Timestamp(end))]


def _pos(index: pd.DatetimeIndex) -> np.ndarray:
    return _schedule().searchsorted(index)


def day_of_month(index: pd.DatetimeIndex) -> np.ndarray:
    """1 for the first session of the month, 2 for the second, ..."""
    first = _schedule().searchsorted(index.to_period("M").to_timestamp())
    return _pos(index) - first + 1


def days_left_in_month(index: pd.DatetimeIndex) -> np.ndarray:
    """0 on the last scheduled session of the month."""
    nxt = _schedule().searchsorted((index.to_period("M") + 1).to_timestamp())
    return nxt - 1 - _pos(index)


def sessions_to_holiday(index: pd.DatetimeIndex) -> np.ndarray:
    """0 when the exchange is closed on the next weekday, 1 the session before that, ..."""
    s = _schedule()
    nxt = np.append(s[1:].values, np.datetime64("2036-01-01"))
    gap = np.busday_count(s.values.astype("M8[D]"), nxt.astype("M8[D]")) > 1
    where = np.flatnonzero(gap)
    pos = np.minimum(_pos(index), len(s) - 2)
    return where[np.minimum(np.searchsorted(where, pos), len(where) - 1)] - pos


def is_opex_week(index: pd.DatetimeIndex) -> np.ndarray:
    """True in the week containing the third Friday of the month."""
    friday = index + pd.to_timedelta(4 - index.day_of_week, unit="D")
    return ((friday.day >= 15) & (friday.day <= 21)).astype(bool)


def next_session(index: pd.DatetimeIndex) -> pd.DatetimeIndex:
    """The session on which an order decided at each close is filled."""
    return _schedule()[_schedule().searchsorted(index, side="right")]


def starts_period(index: pd.DatetimeIndex, freq: str) -> np.ndarray:
    """True on the first row of each new W/M/Q/Y period. Knowable on the day itself."""
    p = index.to_period(freq).asi8
    return np.append(False, p[1:] != p[:-1])
