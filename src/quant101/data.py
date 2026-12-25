"""Bring your own data. This module defines the plug, never the vendor.

quant101 makes no network calls and names no provider. A *source* is any object with

    prices(symbol) -> DataFrame   index: session dates (naive, one row per session)
                                  columns: open, high, low, close, volume
                                  optional: adj, div, funding
    series(name)   -> Series      a helper level such as VIX or UST10Y, or None

`close` is split-adjusted, `adj` also reinvests dividends, `div` is cash per share on the
ex-date, `funding` is the sum of perpetual funding rates paid that day. If `adj` is
missing it is computed from `div`; if both are missing, returns are price returns.
"""
from __future__ import annotations

import importlib
import os
import warnings
from collections.abc import Mapping
from pathlib import Path
from typing import Protocol, runtime_checkable

import numpy as np
import pandas as pd

from .market import DataError, Market, build_market
from .universe import AUX, UNIVERSES, Universe

REQUIRED = ("open", "high", "low", "close", "volume")
OPTIONAL = {"adj": None, "div": 0.0, "funding": 0.0}
SOURCES: dict[str, object] = {}


@runtime_checkable
class Source(Protocol):
    def prices(self, symbol: str) -> pd.DataFrame: ...

    def series(self, name: str) -> pd.Series | None: ...


def register_source(name: str):
    """Class or factory decorator: `@register_source("mine")` makes `--source mine:arg` work."""

    def wrap(factory):
        SOURCES[name] = factory
        return factory

    return wrap


@register_source("csv")
class CSVFolder:
    """One file per symbol: `<folder>/<SYMBOL>.csv` (or .csv.gz, .parquet).

    The first column is the date. Header case and a few common spellings are accepted.
    Helper series live beside the prices, e.g. `VIX.csv` with a `close` or `value` column.
    """

    ALIASES = {"adj close": "adj", "adj_close": "adj", "adjclose": "adj", "adjusted_close": "adj",
               "dividend": "div", "dividends": "div", "vol": "volume", "funding_rate": "funding"}

    def __init__(self, folder: str = "data"):
        self.folder = Path(folder).expanduser()
        if not self.folder.is_dir():
            raise DataError(f"no such data folder: {self.folder}")

    def _read(self, name: str) -> pd.DataFrame | None:
        for ext in (".csv", ".csv.gz", ".parquet"):
            path = self.folder / f"{name}{ext}"
            if path.exists():
                df = pd.read_parquet(path) if ext == ".parquet" else pd.read_csv(path, index_col=0)
                df.index = pd.to_datetime(df.index)
                return df.rename(columns=lambda c: self.ALIASES.get(str(c).strip().lower(), str(c).strip().lower()))
        return None

    def prices(self, symbol: str) -> pd.DataFrame:
        df = self._read(symbol)
        if df is None:
            raise KeyError(symbol)
        return df

    def series(self, name: str) -> pd.Series | None:
        df = self._read(name)
        if df is None:
            return None
        return df["close"] if "close" in df else df.iloc[:, 0]


class Frames:
    """In-memory source, for notebooks, databases and tests."""

    def __init__(self, prices: Mapping[str, pd.DataFrame], series: Mapping[str, pd.Series] | None = None):
        self._prices, self._series = dict(prices), dict(series or {})

    def prices(self, symbol: str) -> pd.DataFrame:
        return self._prices[symbol]

    def series(self, name: str) -> pd.Series | None:
        return self._series.get(name)


class Rename:
    """Wrap a source whose tickers differ: `Rename(src, {"GLD": "XAUUSD", "BTC": "BTC-PERP"})`."""

    def __init__(self, source: Source, names: Mapping[str, str]):
        self.source, self.names = source, dict(names)

    def prices(self, symbol: str) -> pd.DataFrame:
        return self.source.prices(self.names.get(symbol, symbol))

    def series(self, name: str) -> pd.Series | None:
        return self.source.series(self.names.get(name, name))


def check_prices(df: pd.DataFrame, symbol: str = "?") -> pd.DataFrame:
    """Validate and normalise one price frame. Fails loudly instead of repairing quietly."""
    df = df.rename(columns=str.lower)
    missing = [c for c in REQUIRED if c not in df]
    if missing:
        raise DataError(f"{symbol}: missing columns {missing}")
    if len(df) == 0:
        raise DataError(f"{symbol}: no rows")
    if not isinstance(df.index, pd.DatetimeIndex):
        raise DataError(f"{symbol}: the index must be dates")
    if df.index.tz is not None:
        raise DataError(f"{symbol}: timestamps carry a timezone; convert to naive session dates first")
    if (df.index != df.index.normalize()).any():
        raise DataError(f"{symbol}: intraday timestamps found; quant101 expects one row per session")
    if df.index.has_duplicates or not df.index.is_monotonic_increasing:
        raise DataError(f"{symbol}: dates must be unique and increasing")
    df = df.copy()
    if (df["close"] <= 0).any():
        raise DataError(f"{symbol}: non-positive close on {df.index[(df['close'] <= 0).argmax()].date()}")
    for c, default in OPTIONAL.items():
        if c not in df and default is not None:
            df[c] = default
    df["div"] = df["div"].fillna(0.0)
    if "adj" not in df:
        # Standard back-adjustment: reinvest each dividend at the previous close.
        k = (1 - df["div"] / df["close"].shift(1)).fillna(1.0)
        df["adj"] = df["close"] * (k[::-1].cumprod()[::-1].shift(-1).fillna(1.0))
    return df


def diagnose(df: pd.DataFrame, symbol: str = "?") -> list[str]:
    """Things that are legal but suspicious. `quant101 doctor` prints these."""
    df, out = check_prices(df, symbol), []
    r = df["close"].pct_change(fill_method=None)
    jump = r[(r > 0.8) | (r < -0.45)]
    if len(jump):
        out.append(f"{len(jump)} jumps that look like unadjusted splits, first on {jump.index[0].date()}")
    gap = df.index.to_series().diff().dt.days
    if (gap > 10).any():
        out.append(f"gap of {int(gap.max())} days ending {gap.idxmax().date()}")
    stale = int((r == 0).astype(int).groupby((r != 0).cumsum()).sum().max())
    if stale >= 10:
        out.append(f"{stale} unchanged closes in a row")
    bad = ((df["high"] < df[["open", "close"]].max(axis=1) * 0.9999)
           | (df["low"] > df[["open", "close"]].min(axis=1) * 1.0001)).mean()
    if bad > 0.01:
        out.append(f"{bad:.1%} of sessions have open or close outside high/low")
    if (df["volume"].fillna(0) == 0).mean() > 0.2:
        out.append("volume is missing on more than 20% of sessions")
    if (df["div"] == 0).all() and np.allclose(df["adj"], df["close"]):
        out.append("no dividends: returns are price returns")
    return out


def open_source(spec) -> Source | None:
    """Turn `synthetic`, `csv:folder`, `name:arg` or `package.module:Factory` into a source.

    `None` means the built-in synthetic market. Installed packages can add names through the
    `quant101.sources` entry-point group.
    """
    if spec is None:
        spec = os.environ.get("QUANT101_SOURCE", "synthetic")
    if not isinstance(spec, str):
        if not isinstance(spec, Source):
            raise TypeError("a source needs prices(symbol) and series(name)")
        return spec
    if spec == "synthetic":
        return None
    name, _, arg = spec.partition(":")
    if name not in SOURCES:
        from importlib.metadata import entry_points

        for ep in entry_points(group="quant101.sources"):
            if ep.name == name:
                SOURCES[name] = ep.load()
    if name in SOURCES:
        return SOURCES[name](arg) if arg else SOURCES[name]()
    if "." in name or arg:
        try:
            return getattr(importlib.import_module(name), arg)()
        except ModuleNotFoundError as e:
            raise DataError(f"unknown source '{spec}': {e}") from None
    raise DataError(f"unknown source '{spec}'. Known: synthetic, {', '.join(sorted(SOURCES))}")


def load_market(universe: str | Universe, source=None, start: str | None = None, end: str | None = None,
                symbols: list[str] | None = None, cash_rate: float = 0.0) -> Market:
    """Build the aligned `Market` a strategy sees.

    `symbols` replaces the default list, except for strategies whose symbols have fixed roles
    (use `Rename` for those). `cash_rate` is only used when the source has no UST3M series.
    """
    u = UNIVERSES[universe] if isinstance(universe, str) else universe
    src = open_source(source)
    if src is None:
        from .synthetic import synthetic_market

        if symbols:
            raise DataError("the synthetic market has its own symbols; pass a source to choose others")
        m = synthetic_market(universe)
        return m.since(start).until(end) if start or end else m
    if symbols and u.roles:
        raise DataError("this universe gives each symbol a fixed role; map your tickers with Rename instead")
    frames, absent = {}, []
    for s in symbols or u.symbols:
        try:
            frames[s] = check_prices(src.prices(s), s)
        except (KeyError, FileNotFoundError):
            absent.append(s)
    if absent and (u.roles or symbols or len(frames) < 4):
        raise DataError(f"the source has no prices for: {', '.join(absent)}")
    if absent:
        warnings.warn(f"running without {len(absent)} of {len(absent) + len(frames)} symbols: "
                      f"{', '.join(absent[:8])}{' ...' if len(absent) > 8 else ''}", stacklevel=2)
    if not u.perp:
        for f in frames.values():
            f.drop(columns="funding", inplace=True)
    # A session is a date on which at least half of the symbols alive at the time printed.
    prints = pd.DataFrame({s: pd.Series(1.0, f.index) for s, f in frames.items()}).sort_index()
    alive = prints.ffill().notna() & prints.bfill().notna()
    cal = prints.index[(prints.notna().sum(axis=1) >= 0.5 * alive.sum(axis=1)).to_numpy()]
    cal = cal[(cal >= (start or cal[0])) & (cal <= (end or cal[-1]))]
    if len(cal) == 0:
        raise DataError("no sessions in the requested window")
    aux = {}
    for name in [] if u.perp else [*AUX, "IV_SKEW", "IV_SMILE"]:
        x = src.series(name)
        if x is not None:
            aux[name] = x[~x.index.duplicated(keep="last")].sort_index()
    aux = pd.DataFrame(aux) if aux else pd.DataFrame(index=cal)
    rf = None if "UST3M" in aux else pd.Series(0.0 if u.perp else cash_rate / u.ann, cal)
    return build_market(frames, aux.loc[:cal[-1]], cal, u.ann, rf)
