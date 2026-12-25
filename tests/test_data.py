import ast
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import quant101
from quant101 import CSVFolder, DataError, Frames, Rename, backtest, load_market, register_source
from quant101.calendar import trading_days
from quant101.data import check_prices, diagnose


def frame(n=700, seed=0, start="2018-01-02", **extra):
    cal = trading_days(start, "2030-01-01")[:n]
    c = 50 * np.exp(np.random.default_rng(seed).normal(0, 0.01, n).cumsum())
    return pd.DataFrame({"open": c, "high": c * 1.01, "low": c * 0.99, "close": c, "volume": 1e6, **extra}, cal)


def test_package_never_touches_the_network():
    banned = {"requests", "urllib", "http", "socket", "aiohttp", "httpx", "websocket", "websockets", "ftplib", "ccxt",
              "yfinance"}
    for path in Path(quant101.__file__).parent.rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            names = [a.name for a in node.names] if isinstance(node, ast.Import) else (
                [node.module or ""] if isinstance(node, ast.ImportFrom) else [])
            assert not {n.split(".")[0] for n in names} & banned, path


def test_csv_folder_round_trip(tmp_path):
    f = frame().rename(columns={"close": "Close", "open": "Open"})
    f["Adj Close"] = f["Close"] * 0.9
    f.to_csv(tmp_path / "SPY.csv", index_label="Date")
    frame(seed=2)["close"].to_frame("value").to_csv(tmp_path / "VIX.csv")
    m = load_market("spy", CSVFolder(tmp_path))
    assert m.close["SPY"].iloc[5] == pytest.approx(f["Close"].iloc[5] * 0.9)
    assert m.aux["VIX"].notna().all()
    r = backtest("hysteresis_market_timer", source=f"csv:{tmp_path}")
    assert len(r.net) == 700


def test_adjusted_close_is_built_from_dividends():
    f = frame(n=5)
    f["close"] = [100.0, 99, 99, 99, 99]
    f["div"] = [0, 1.0, 0, 0, 0]
    adj = check_prices(f, "X")["adj"]
    assert adj.iloc[1] / adj.iloc[0] == pytest.approx(1.0)  # price fell by exactly the dividend


@pytest.mark.parametrize("break_it, message", [
    (lambda f: f.drop(columns="low"), "missing columns"),
    (lambda f: f.iloc[::-1], "increasing"),
    (lambda f: f.tz_localize("UTC"), "timezone"),
    (lambda f: f.assign(close=-1.0), "non-positive"),
    (lambda f: f.set_index(f.index + pd.Timedelta(hours=9)), "intraday"),
    (lambda f: f.iloc[:0], "no rows"),
])
def test_bad_data_is_refused(break_it, message):
    with pytest.raises(DataError, match=message):
        check_prices(break_it(frame()), "X")


def test_diagnose_finds_a_missed_split():
    f = frame()
    f.iloc[300:, :4] /= 4
    assert any("split" in x for x in diagnose(f, "X"))


def test_missing_symbols():
    some = Frames({s: frame(seed=i) for i, s in enumerate(["SPY", "IEF", "GLD", "TLT", "EEM"])})
    with pytest.warns(UserWarning, match="without"):
        assert load_market("multi_asset", some).symbols == ["SPY", "EEM", "IEF", "TLT", "GLD"]
    with pytest.raises(DataError, match="VIXY"):
        load_market("vix_etp", some)
    with pytest.raises(DataError, match="fixed role"):
        load_market("gold_silver", some, symbols=["SPY", "IEF"])


def test_custom_symbols_and_rename():
    src = Frames({s: frame(seed=i) for i, s in enumerate("ABCDEFGH")})
    r = backtest("vol_scaled_tsmom", source=src, symbols=list("ABCDEFGH"))
    assert r.gross_exposure.max() > 0
    m = load_market("gold_silver", Rename(src, {"GLD": "A", "SLV": "B"}))
    assert m.symbols == ["GLD", "SLV"]


def test_register_source_by_name():
    @register_source("mine")
    def factory(arg="0"):
        return Frames({"SPY": frame(seed=int(arg))})

    assert load_market("spy", "mine:3").close["SPY"].iloc[-1] == pytest.approx(frame(seed=3)["close"].iloc[-1])
    with pytest.raises(DataError, match="unknown source"):
        load_market("spy", "nobody")


def test_series_never_extends_past_its_last_print():
    short = frame().iloc[:400]
    src = Frames({"A": short, **{s: frame(seed=i) for i, s in enumerate("BCDE", 1)}})
    m = load_market("multi_asset", src, symbols=list("ABCDE"))
    assert m.close["A"].iloc[400:].isna().all()


def test_missing_helper_series_is_named():
    src = Frames({"SPY": frame()})
    with pytest.raises(DataError, match="fear_spike_buyer needs the helper series VIX"):
        backtest("fear_spike_buyer", source=src)
