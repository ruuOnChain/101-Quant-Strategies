"""From signal to order tickets. Bring your own broker: this module never connects to one.

Implement `Broker` for your venue in your own package. `PaperBroker` is a complete in-memory
example and is what the tests use.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Protocol, runtime_checkable

import numpy as np
import pandas as pd

from .data import load_market
from .engine import BAND, Orders, PnL
from .registry import get


@dataclass(frozen=True)
class Ticket:
    symbol: str
    quantity: float  # negative = sell
    price: float  # reference price used for sizing, not a limit

    @property
    def notional(self) -> float:
        return abs(self.quantity * self.price)


@runtime_checkable
class Broker(Protocol):
    def equity(self) -> float: ...

    def positions(self) -> Mapping[str, float]: ...

    def price(self, symbol: str) -> float: ...

    def submit(self, ticket: Ticket) -> None: ...


@dataclass(frozen=True)
class Signal:
    """Targets decided at the close of `asof`. `None` for a leg means: do not trade it."""

    strategy: str
    asof: pd.Timestamp
    at_open: pd.Series | None
    at_close: pd.Series | None


def latest_signal(key, source=None, symbols: list[str] | None = None, **params) -> Signal:
    """What the strategy wants to do in the next session, from the last row of your data."""
    s = get(key)
    m = load_market(s.universe, source, symbols=symbols)
    o = s.orders(m, **params)
    if isinstance(o, PnL):
        raise NotImplementedError(f"{s.slug} is an option strategy; it is simulated and has no share targets")
    o = o if isinstance(o, Orders) else Orders(o)

    def leg(w):
        if w is None or w.iloc[-1].isna().all():
            return None
        return w.iloc[-1].fillna(0.0)

    return Signal(s.slug, m.index[-1], leg(o.open), leg(o.close))


def plan(weights: Mapping[str, float] | pd.Series, broker: Broker, max_gross: float = 1.0, band: float = BAND,
         lot: float = 1.0, min_notional: float = 0.0) -> list[Ticket]:
    """Tickets that move the account to `weights`. Sells come first, so cash is free for buys.

    Refuses targets above `max_gross` instead of scaling them, because silent scaling hides bugs.
    Positions in symbols that `weights` does not mention are left alone.
    """
    w = pd.Series(weights, dtype=float)
    if not np.isfinite(w).all():
        raise ValueError("weights must be finite")
    if w.abs().sum() > max_gross + 1e-9:
        raise ValueError(f"gross exposure {w.abs().sum():.2f} is above max_gross={max_gross}")
    equity, held = broker.equity(), broker.positions()
    if not np.isfinite(equity) or equity <= 0:
        raise ValueError(f"cannot size against equity {equity}")
    out = []
    for symbol, target in w.items():
        px = broker.price(symbol)
        if not np.isfinite(px) or px <= 0:
            raise ValueError(f"no usable price for {symbol}: {px}")
        now = held.get(symbol, 0.0) * px / equity
        if abs(target - now) <= band * max(abs(target), abs(now)):
            continue
        have = held.get(symbol, 0.0)
        qty = np.trunc(target * equity / px / lot + 1e-9 * np.sign(target)) * lot - have
        if target == 0:
            qty = -have  # leave no odd lots behind
        if qty and abs(qty) * px >= min_notional:
            out.append(Ticket(str(symbol), float(qty), float(px)))
    return sorted(out, key=lambda t: t.quantity * t.price)


@dataclass
class PaperBroker:
    """In-memory account with a proportional cost. For tests and dry runs."""

    cash: float
    prices: dict[str, float]
    cost_bps: float = 2.0
    held: dict[str, float] = field(default_factory=dict)
    log: list[Ticket] = field(default_factory=list)

    def equity(self) -> float:
        return self.cash + sum(q * self.prices[s] for s, q in self.held.items())

    def positions(self) -> Mapping[str, float]:
        return dict(self.held)

    def price(self, symbol: str) -> float:
        return self.prices[symbol]

    def submit(self, t: Ticket) -> None:
        px = self.prices[t.symbol]
        self.cash -= t.quantity * px + abs(t.quantity) * px * self.cost_bps * 1e-4
        q = self.held.get(t.symbol, 0.0) + t.quantity
        self.held.pop(t.symbol, None)
        if abs(q) > 1e-9:
            self.held[t.symbol] = q
        self.log.append(t)
