"""The `Market` object: every input a strategy is allowed to see."""
from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np
import pandas as pd


class DataError(ValueError):
    """The input is something a backtest must not be run on."""


@dataclass(frozen=True)
class Market:
    """Aligned daily data. Rows are sessions, columns are symbols.

    open/high/low/close are adjusted for splits and dividends, so returns computed
    from them are total returns. `raw` is split-adjusted only. `divs` is the cash
    dividend divided by that day's raw close. `aux` holds index levels (VIX, yields).
    `funding` is the daily sum of perpetual funding rates (crypto only).
    """

    open: pd.DataFrame
    high: pd.DataFrame
    low: pd.DataFrame
    close: pd.DataFrame
    volume: pd.DataFrame
    raw: pd.DataFrame
    divs: pd.DataFrame
    aux: pd.DataFrame
    funding: pd.DataFrame
    rf: pd.Series
    ann: int = 252

    @property
    def index(self) -> pd.DatetimeIndex:
        return self.close.index

    @property
    def symbols(self) -> list[str]:
        return list(self.close.columns)

    @property
    def ret(self) -> pd.DataFrame:
        return self.close.pct_change(fill_method=None)

    def _map(self, fn) -> Market:
        frames = ("open high low close volume raw divs aux funding rf").split()
        return replace(self, **{k: fn(getattr(self, k)) for k in frames})

    def until(self, date) -> Market:
        """Everything known at the close of `date`. The look-ahead audit uses this."""
        return self._map(lambda x: x.loc[:date])

    def since(self, date) -> Market:
        return self._map(lambda x: x.loc[date:])

    def select(self, symbols: list[str]) -> Market:
        px = "open high low close volume raw divs funding".split()
        return replace(self, **{k: getattr(self, k)[symbols] for k in px})


def build_market(frames: dict[str, pd.DataFrame], aux: pd.DataFrame, calendar, ann=252,
                 rf: pd.Series | None = None) -> Market:
    """Align per-symbol frames (open, high, low, close, adj, volume, div, funding)."""

    def panel(col: str) -> pd.DataFrame:
        return pd.DataFrame({s: f[col] for s, f in frames.items()}).reindex(calendar)

    raw = panel("close").where(lambda x: x > 0)
    # Bridge short data gaps only; never extend a series past its last print.
    last = raw.apply(lambda s: s.last_valid_index())
    raw_f = raw.ffill(limit=5)
    adj = panel("adj").where(lambda x: x > 0).ffill(limit=5)
    for s, end in last.items():
        if end is not None:
            raw_f.loc[raw_f.index > end, s] = np.nan
            adj.loc[adj.index > end, s] = np.nan
    k = adj / raw_f
    prev = raw_f.shift(1)
    hi, lo, op = (panel(c).where(lambda x: x > 0) for c in ("high", "low", "open"))
    op = op.fillna(prev).fillna(raw_f)
    hi = np.fmax(hi.fillna(raw_f), raw_f)
    lo = np.fmin(lo.fillna(raw_f), raw_f)
    op = op.clip(lower=lo, upper=hi)  # a print outside the day's range is a bad tick
    div = panel("div").fillna(0.0) / raw_f
    fund = panel("funding").fillna(0.0) if all("funding" in f for f in frames.values()) else raw * 0.0
    aux = aux.reindex(aux.index.union(calendar)).ffill(limit=5).reindex(calendar)
    if rf is None:
        rf = (aux["UST3M"] / 100 / ann).ffill().fillna(0.0) if "UST3M" in aux else pd.Series(0.0, calendar)
    return Market(op * k, hi * k, lo * k, adj, panel("volume").fillna(0.0), raw_f,
                  div.fillna(0.0), aux, fund.fillna(0.0), rf, ann)
