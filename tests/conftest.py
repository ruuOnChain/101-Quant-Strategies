import pandas as pd
import pytest

from quant101.calendar import trading_days
from quant101.market import build_market


@pytest.fixture
def tiny():
    """Build a market from explicit open and close paths."""

    def make(opens, closes, rf=0.0, funding=None, ann=252, start="2024-01-02"):
        first = next(iter(closes.values()))
        cal = trading_days(start, "2030-01-01")[: len(first)]
        frames = {}
        for s in closes:
            o, c = pd.Series(opens[s], cal, dtype=float), pd.Series(closes[s], cal, dtype=float)
            f = pd.DataFrame({"open": o, "close": c, "adj": c, "volume": 1.0, "div": 0.0})
            f["high"], f["low"] = f[["open", "close"]].max(axis=1), f[["open", "close"]].min(axis=1)
            f["funding"] = funding[s] if funding else 0.0
            frames[s] = f
        return build_market(frames, pd.DataFrame(index=cal), cal, ann, pd.Series(rf, cal))

    return make
