# Plug in your data

quant101 has no built-in vendor. You give it a *source*: any object with two methods.

| Method | Returns |
|---|---|
| `prices(symbol)` | DataFrame indexed by session date. Raise `KeyError` if you do not have the symbol. |
| `series(name)` | Series for a helper level such as `VIX`, or `None` if you do not have it. |

## Price columns

| Column | Required | Meaning |
|---|---|---|
| `open` `high` `low` `close` | yes | Adjusted for splits, **not** for dividends |
| `volume` | yes | Any consistent unit |
| `adj` | no | Close adjusted for splits and dividends. Signals and returns use it. |
| `div` | no | Cash dividend per share on the ex-date. Used to build `adj` if that is missing. |
| `funding` | no | Perpetuals only: sum of the funding rates paid during that day |

Without `adj` and `div` you get price returns. That understates bonds and high-dividend funds a lot.

Dates are naive session dates, one row per session, in increasing order. Data that breaks these rules raises a `DataError` with the
symbol and the reason. Nothing is repaired silently.

## Four ways to connect

**1. A folder of files.** `my_data/SPY.csv`, `my_data/VIX.csv` and so on. `.csv.gz` and `.parquet` also work (`parquet` needs pyarrow).

```bash
quant101 run 1 --source csv:my_data
```

**2. DataFrames in memory.**

```python
from quant101 import Frames, backtest
backtest(1, source=Frames({"SPY": spy, "IEF": ief, "GLD": gld, "EEM": eem}, series={"VIX": vix}))
```

**3. Your own class,** registered by name. See [`examples/custom_source.py`](../examples/custom_source.py).

**4. A package others can install.** Expose an entry point and `--source yourname:argument` works for everyone who installs it:

```toml
[project.entry-points."quant101.sources"]
yourname = "your_package:YourSource"
```

Set `QUANT101_SOURCE` to avoid repeating `--source`.

Please publish vendor adapters as separate packages. We are happy to link to them, but this repository stays vendor-neutral.

## Symbols

Default tickers are US funds, large US stocks and coin names. They are listed in
[`universe.py`](../src/quant101/universe.py).

- **Other tickers for the same thing:** `Rename(source, {"GLD": "XAUUSD", "BTC": "BTC-PERP"})`
- **Another universe:** `--symbols AAA,BBB,CCC,DDD`, or `symbols=[...]`. This works for every strategy that ranks or weights a list.
- **Fixed roles:** pairs, curve and index strategies refer to symbols by name, so use `Rename` for them.
- **Missing symbols:** list strategies run on what you have (at least four) and warn you. Fixed-role strategies stop.

Costs come from the universe definition. Unknown symbols use its default rate. Check that this rate is realistic for your market.

## Helper series

| Name | Unit | Used by |
|---|---|---|
| `VIX` `VIX3M` | index points | volatility and options |
| `UST3M` `UST5Y` `UST10Y` `UST30Y` | percent, 4.25 means 4.25% | rates; `UST3M` is also the cash rate |
| `IV_SKEW` `IV_SMILE` | see `options.py` | optional, improves option pricing |

Without `UST3M`, cash earns `--cash` (0 by default). That makes every Sharpe ratio look better than it is, so set it.

## Before you trust a result

Run `quant101 doctor --source ...`. It looks for missed splits, gaps, stale prices and missing dividends. It cannot find:

- **Survivorship bias.** If your stock list contains only companies that still exist, long-only results are flattered.
- **Backfilled or restated data** that was not known at the time.
- **Session mismatch**, for example closes taken at different hours in different markets.
