"""Backtest engine: two fills a day, drifting weights, costs, financing, funding.

Timing contract
---------------
Row `t` of a target frame may use information up to the close of session `t`.
It is filled at the *open of t+1* (or at the close of t+1 for close orders). There is
no option to fill on the same bar, so a strategy cannot trade at a price it used.

A row that is entirely NaN means "no order today": positions drift with prices.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .calendar import starts_period
from .market import Market
from .universe import Universe

BORROW = 0.005  # annual fee on shorts
MARGIN_SPREAD = 0.005  # annual spread over T-bills on borrowed cash
BAND = 0.10  # skip trades smaller than 10% of the position


@dataclass(frozen=True)
class Orders:
    """Target weights filled at the next open and, optionally, at the next close."""

    open: pd.DataFrame
    close: pd.DataFrame | None = None


@dataclass(frozen=True)
class PnL:
    """Daily returns from a self-contained simulator (the option strategies)."""

    gross: pd.Series
    cost: pd.Series
    exposure: pd.Series


@dataclass(frozen=True)
class Result:
    net: pd.Series  # total return after all costs
    rf: pd.Series
    cost: pd.Series  # drag from trading costs, in return units
    turnover: pd.Series  # one-way notional traded / NAV
    gross_exposure: pd.Series
    net_exposure: pd.Series
    ann: int

    @property
    def excess(self) -> pd.Series:
        """Return above T-bills, from the first day the strategy holds a position."""
        x = self.net - self.rf
        on = self.gross_exposure.to_numpy() > 1e-9
        return x.iloc[int(on.argmax()):] if on.any() else x.iloc[:0]


def _clean(w: pd.DataFrame, m: Market) -> np.ndarray:
    w = w.reindex(index=m.index, columns=m.symbols).to_numpy(float).copy()
    hold = np.isnan(w).all(axis=1)
    w[~hold] = np.nan_to_num(w[~hold], nan=0.0, posinf=0.0, neginf=0.0)
    return w


def run(orders: Orders | PnL | pd.DataFrame, m: Market, u: Universe, cost_mult: float = 1.0,
        band: float = BAND) -> Result:
    if isinstance(orders, PnL):
        zero = pd.Series(0.0, m.index)
        net = (orders.gross - cost_mult * orders.cost).reindex(m.index).fillna(m.rf)
        exp = orders.exposure.reindex(m.index).fillna(0.0)
        return Result(net, m.rf, (cost_mult * orders.cost).reindex(m.index).fillna(0.0), zero, exp, exp, m.ann)
    if isinstance(orders, pd.DataFrame):
        orders = Orders(orders)

    legs = [_clean(orders.open, m), None if orders.close is None else _clean(orders.close, m)]
    o, c = m.open.to_numpy(), m.close.to_numpy()
    T, N = c.shape
    with np.errstate(divide="ignore", invalid="ignore"):
        night = np.nan_to_num(o[1:] / c[:-1] - 1)
        day = np.nan_to_num(c[1:] / o[1:] - 1)
    tradable = np.isfinite(o) & np.isfinite(c)
    bps = np.array([u.cost(s) for s in m.symbols]) * 1e-4 * cost_mult
    rf, fund = m.rf.to_numpy(), np.nan_to_num(m.funding.to_numpy())
    # cost_mult=0 means a frictionless world, so borrow fees and margin spreads vanish as well.
    borrow, spread = (BORROW / m.ann, MARGIN_SPREAD / m.ann) if cost_mult > 0 else (0.0, 0.0)

    h = np.zeros(N)  # position value / NAV
    out = np.zeros((T, 5))
    out[0, 0] = 0.0 if u.perp else rf[0]

    def trade(h, target, ok):
        d = target - h
        small = np.abs(d) <= band * np.maximum(np.abs(target), np.abs(h))
        d[small | ~ok] = 0.0
        return h + d, float(np.abs(d) @ bps), float(np.abs(d).sum())

    for t in range(1, T):
        nav, cost, turn = 1.0, 0.0, 0.0
        held = 0.0
        # Financing accrues on the position carried overnight.
        if u.perp:
            carry = 0.0  # funding is charged below, on the position held through the day
        else:
            cash = 1.0 - h.sum()
            carry = cash * rf[t] - (spread * -cash if cash < 0 else 0.0) + borrow * float(h[h < 0].sum())
        for seg, order in ((night, legs[0]), (day, legs[1])):
            gone = ~tradable[t] & (h != 0)
            if gone.any():  # the series ended: settle at the last price instead of holding a ghost
                k, q = float(np.abs(h[gone]) @ bps[gone]), float(np.abs(h[gone]).sum())
                h = np.where(gone, 0.0, h)
                nav *= 1 - k
                cost, turn = cost + k, turn + q
            g = h * seg[t - 1]
            r = float(g.sum())
            if 1 + r <= 0.0:  # wiped out: stay in cash forever
                out[t:, 0] = 0.0
                out[t, 0] = nav * (1 + r) - 1 if r > -1 else -1.0
                return _pack(out, m)
            h = (h + g) / (1 + r)
            nav *= 1 + r
            held = max(held, float(np.abs(h).sum()))
            if order is not None and not np.isnan(order[t - 1, 0]):
                h, k, q = trade(h, order[t - 1], tradable[t])
                nav *= 1 - k
                cost, turn = cost + k, turn + q
                held = max(held, float(np.abs(h).sum()))
            if u.perp and seg is night:
                carry = -float(h @ fund[t])
        out[t] = nav * (1 + carry) - 1, cost, turn, held, h.sum()
    return _pack(out, m)


def _pack(out: np.ndarray, m: Market) -> Result:
    s = [pd.Series(out[:, i], m.index) for i in range(5)]
    return Result(s[0], m.rf, s[1], s[2], s[3], s[4], m.ann)


def benchmark(m: Market, u: Universe) -> pd.Series:
    """Excess return of the universe's own passive benchmark (monthly equal weight or one ticker)."""
    if u.benchmark == "EW" or u.benchmark not in m.symbols:
        live = m.close.notna()
        w = live.div(live.sum(axis=1).replace(0, np.nan), axis=0)
        w[~starts_period(m.index, "M")] = np.nan
    else:
        w = pd.DataFrame(0.0, m.index, m.symbols)
        w[u.benchmark] = 1.0
    r = run(w, m, u)
    return r.net - r.rf
