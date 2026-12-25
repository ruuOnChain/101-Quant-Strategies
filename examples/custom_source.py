"""Connect your own data. Replace the body of `prices` with your database, files or vendor SDK."""
import numpy as np
import pandas as pd

from quant101 import backtest, register_source
from quant101.calendar import trading_days
from quant101.stats import sharpe


@register_source("demo")
class DemoSource:
    """Random walks, so that the example runs without data."""

    def prices(self, symbol: str) -> pd.DataFrame:
        days = trading_days("2015-01-01", "2024-12-31")
        rng = np.random.default_rng(sum(map(ord, symbol)))
        close = 100 * np.exp(rng.normal(0.0002, 0.01, len(days)).cumsum())
        open_ = close * np.exp(rng.normal(0, 0.003, len(days)))
        return pd.DataFrame({"open": open_, "high": np.maximum(open_, close) * 1.002,
                             "low": np.minimum(open_, close) * 0.998, "close": close, "volume": 1e6}, index=days)

    def series(self, name: str) -> pd.Series | None:
        return None


if __name__ == "__main__":
    r = backtest("dual_momentum", source="demo", cash_rate=0.02)
    print(f"Sharpe {sharpe(r.excess):.2f}, turnover {r.turnover.mean() * 252:.1f}x a year")
