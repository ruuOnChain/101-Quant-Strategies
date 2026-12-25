import numpy as np
import pandas as pd
import pytest

from quant101 import calendar as cal
from quant101.options import Leg, bs, simulate, strike_for_delta
from quant101.synthetic import synthetic_market


def test_known_holidays():
    d = cal.trading_days("2024-01-01", "2024-12-31")
    assert len(d) == 252
    for day in ("2024-01-01", "2024-03-29", "2024-06-19", "2024-07-04", "2024-11-28", "2024-12-25"):
        assert pd.Timestamp(day) not in d


def test_month_counters():
    d = pd.DatetimeIndex(["2024-05-31", "2024-05-30", "2024-06-03", "2024-03-28"])
    assert cal.days_left_in_month(d).tolist() == [0, 1, 19 - 1, 0]
    assert cal.day_of_month(d)[2] == 1


def test_pre_holiday_and_expiry():
    d = pd.DatetimeIndex(["2024-07-03", "2024-07-02", "2024-11-27"])
    assert cal.sessions_to_holiday(d).tolist() == [0, 1, 0]
    assert cal.is_opex_week(pd.DatetimeIndex(["2024-06-20", "2024-06-24"])).tolist() == [True, False]


def test_put_call_parity_and_textbook_value():
    c, dc = bs("C", 100.0, 100.0, 1.0, 0.05, 0.0, 0.2)
    p, dp = bs("P", 100.0, 100.0, 1.0, 0.05, 0.0, 0.2)
    assert c == pytest.approx(10.4506, abs=1e-4) and p == pytest.approx(5.5735, abs=1e-4)
    assert c - p == pytest.approx(100 - 100 * np.exp(-0.05)) and dc - dp == pytest.approx(1)


def test_strike_for_delta():
    k = strike_for_delta("P", 0.25, 100.0, 21 / 252, 0.02, 0.0, 0.2)
    assert 90 < k < 100


def test_long_and_short_option_books_are_mirror_images():
    m = synthetic_market("spy", 4, 0, rf=0.0)
    a, b = (simulate(m, [Leg("P", q, delta=0.3)]) for q in (1.0, -1.0))
    assert (a.gross + b.gross).abs().max() < 1e-12 and (a.cost - b.cost).abs().max() < 1e-12


def test_hedging_removes_direction():
    m = synthetic_market("spy", 6, 1, rf=0.0)
    legs = [Leg("P", -1.0, delta=0.5), Leg("C", -1.0, delta=0.4)]
    raw, hedged = (simulate(m, legs, hedge=h).gross for h in (False, True))
    r = m.ret["SPY"].fillna(0)
    assert abs(np.corrcoef(hedged, r)[0, 1]) < 0.15 and hedged.std() < raw.std()
