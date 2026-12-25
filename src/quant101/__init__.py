"""101 quantitative strategies, tested honestly. Bring your own data and broker."""
from .data import CSVFolder, DataError, Frames, Rename, Source, load_market, register_source
from .engine import Orders, Result, run
from .market import Market
from .registry import FAMILIES, Strategy, get, load_all
from .universe import UNIVERSES, Universe

__version__ = "1.0.0"
__all__ = ["CSVFolder", "DataError", "FAMILIES", "Frames", "Market", "Orders", "Rename", "Result", "Source",
           "Strategy", "UNIVERSES", "Universe", "backtest", "get", "load_all", "load_market", "register_source",
           "run"]


def backtest(key, source=None, start: str | None = None, end: str | None = None, cost_mult: float = 1.0,
             symbols: list[str] | None = None, cash_rate: float = 0.0, **params) -> Result:
    """Run one strategy on your data, or on the built-in synthetic market.

    >>> import quant101
    >>> r = quant101.backtest("vol_scaled_tsmom", lookback=126)
    >>> r = quant101.backtest(17, source="csv:my_prices")  # doctest: +SKIP
    """
    s = get(key)
    m = load_market(s.universe, source, start, end, symbols, cash_rate)
    return run(s.orders(m, **params), m, UNIVERSES[s.universe], cost_mult)
