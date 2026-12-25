"""The accounting, checked against numbers worked out by hand."""
import numpy as np
import pandas as pd
import pytest

from quant101.engine import BORROW, MARGIN_SPREAD, Orders, run
from quant101.universe import Universe

FREE = Universe(["A"], "A", 0.0)


def weights(m, rows):
    return pd.DataFrame(rows, m.index, m.symbols, dtype=float)


def test_order_fills_at_next_open_not_at_the_signal_close(tiny):
    m = tiny({"A": [100, 110, 121]}, {"A": [100, 120, 121]})
    r = run(weights(m, [[1], [1], [1]]), m, FREE)
    # Decided at close 0 (100), filled at open 1 (110), so the gap from 100 to 110 is not earned.
    assert r.net.iloc[0] == 0
    assert r.net.iloc[1] == pytest.approx(120 / 110 - 1)
    assert r.net.iloc[2] == pytest.approx(121 / 120 - 1)


def test_close_order_fills_at_next_close(tiny):
    m = tiny({"A": [100, 110, 130]}, {"A": [100, 120, 132]})
    hold = weights(m, [[np.nan]] * 3)
    r = run(Orders(hold, weights(m, [[1], [1], [1]])), m, FREE)
    assert r.net.iloc[1] == 0
    assert r.net.iloc[2] == pytest.approx(132 / 120 - 1)


def test_nan_row_lets_the_position_drift(tiny):
    m = tiny({"A": [100, 100, 100, 100], "B": [100] * 4}, {"A": [100, 200, 200, 200], "B": [100] * 4})
    w = weights(m, [[0.5, 0.5], [np.nan, np.nan], [np.nan, np.nan], [np.nan, np.nan]])
    r = run(w, m, Universe(["A", "B"], "EW", 0.0))
    assert r.net.iloc[1] == pytest.approx(0.5)
    assert r.turnover.iloc[2:].sum() == 0


def test_costs_are_charged_on_traded_notional(tiny):
    m = tiny({"A": [100] * 4}, {"A": [100] * 4})
    u = Universe(["A"], "A", 10.0)
    r = run(weights(m, [[1], [0], [0], [0]]), m, u)
    assert r.net.iloc[1] == pytest.approx(-0.001)
    assert r.net.iloc[2] == pytest.approx(-0.001)
    assert run(weights(m, [[1], [0], [0], [0]]), m, u, cost_mult=3).net.iloc[1] == pytest.approx(-0.003)


def test_cash_short_and_margin_financing(tiny):
    m = tiny({"A": [100] * 4}, {"A": [100] * 4}, rf=0.0001)
    assert run(weights(m, [[0]] * 4), m, FREE).net.to_numpy() == pytest.approx(0.0001)
    long2 = run(weights(m, [[2]] * 4), m, FREE).net.iloc[3]
    assert long2 == pytest.approx(-0.0001 - MARGIN_SPREAD / 252)
    short = run(weights(m, [[-1]] * 4), m, FREE).net.iloc[3]
    assert short == pytest.approx(0.0002 - BORROW / 252)


def test_funding_is_paid_from_the_day_of_entry(tiny):
    m = tiny({"A": [100] * 4}, {"A": [100] * 4}, funding={"A": 0.001}, ann=365)
    r = run(weights(m, [[1], [0], [0], [0]]), m, Universe(["A"], "A", 0.0, perp=True))
    assert r.net.to_numpy() == pytest.approx([0, -0.001, 0, 0])
    r = run(weights(m, [[-1], [0], [0], [0]]), m, Universe(["A"], "A", 0.0, perp=True))
    assert r.net.iloc[1] == pytest.approx(0.001)


def test_loss_cannot_exceed_the_account(tiny):
    m = tiny({"A": [100] * 4}, {"A": [100, 100, 40, 400]})
    r = run(weights(m, [[3]] * 4), m, FREE)
    assert r.net.min() >= -1
    assert r.net.iloc[3] == 0  # wiped out accounts do not come back


def test_position_in_a_dead_series_is_closed(tiny):
    nan = np.nan
    m = tiny({"A": [100] * 5, "B": [100] * 5}, {"A": [100, 100, nan, nan, nan], "B": [100] * 5})
    r = run(weights(m, [[0.5, 0.5]] * 2 + [[0, 1.0]] * 3), m, Universe(["A", "B"], "EW", 0.0))
    assert r.gross_exposure.iloc[-1] == pytest.approx(1.0)


def test_small_trades_are_skipped(tiny):
    m = tiny({"A": [100] * 4}, {"A": [100] * 4})
    r = run(weights(m, [[1.0], [0.95], [0.5], [0.5]]), m, FREE)
    assert r.turnover.iloc[2] == 0 and r.turnover.iloc[3] == pytest.approx(0.5)
