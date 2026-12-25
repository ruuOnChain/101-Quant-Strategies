<div align="center">

# 101 Quant Strategies

### 101 trading strategies in one tested framework. Your data, your broker, no API lock-in.

Every strategy explains why it might work, shows the rules, and says how it fails.<br>
Every one is checked for look-ahead, tested against a placebo, and graded without mercy.

[![CI](https://github.com/ruuOnChain/101-Quant-Strategies/actions/workflows/ci.yml/badge.svg)](https://github.com/ruuOnChain/101-Quant-Strategies/actions/workflows/ci.yml)
[![Strategies](https://img.shields.io/badge/strategies-101-257DE0)](docs/CATALOG.md)
[![Python](https://img.shields.io/badge/python-3.10+-14161A?logo=python&logoColor=white)](pyproject.toml)
[![License](https://img.shields.io/badge/license-MIT-14161A)](LICENSE)
[![Follow on X](https://img.shields.io/badge/follow-%40RuuOnChain-000000?logo=x)](https://x.com/RuuOnChain)

**[Catalogue](docs/CATALOG.md)** · **[Results](docs/results.md)** · **[Plug in your data](docs/data.md)** · **[Write a strategy](docs/write-a-strategy.md)** · **[Methodology](docs/methodology.md)** · **[Contribute](CONTRIBUTING.md)**

</div>

![99 of 101 strategies earn when their effect exists and nothing when it does not](docs/assets/evidence.svg)

Most strategy collections show you a backtest. This one asks a harder question first: **does the strategy earn from the effect it
claims to use, and does it stop earning when that effect is removed?**

Each strategy runs in two synthetic markets built from the same random shocks. One contains its effect, the other is a placebo. 99 of 101
pass, with no look-ahead violations. [The two that do not are listed too.](docs/results.md#what-did-not-pass)

## Start in one minute

Needs Python 3.10 or newer. No keys and no data are required for the first run.

```bash
git clone https://github.com/ruuOnChain/101-Quant-Strategies.git && cd 101-Quant-Strategies
pip install -e .
quant101 list                       # browse all 101
quant101 show vol_scaled_tsmom      # why, rules, how it fails
quant101 lab vol_scaled_tsmom       # planted effect against placebo
```

Then use your own prices. Put one CSV per symbol in a folder, with `date, open, high, low, close, volume`:

```bash
quant101 doctor --source csv:my_data                                # check the data first
quant101 run vol_scaled_tsmom --source csv:my_data --html report.html
quant101 audit --source csv:my_data                                 # grade everything that can run
```

Or from Python:

```python
import quant101

r = quant101.backtest("vol_scaled_tsmom", source="csv:my_data", lookback=126)
print(r.net.add(1).prod(), r.turnover.mean() * 252)
```

## What is inside

| Family | Strategies | Examples |
|---|--:|---|
| [Trend following](docs/strategies/trend.md) | 14 | time-series momentum, Kalman slope, volatility-clocked trend |
| [Cross-sectional momentum](docs/strategies/momentum.md) | 12 | residual momentum, quiet momentum, betting against beta |
| [Mean reversion](docs/strategies/reversion.md) | 12 | RSI(2), sector-neutral reversal, shock absorber |
| [Pairs and statistical arbitrage](docs/strategies/statarb.md) | 9 | cointegration, eigenportfolio residuals, credit-equity gap |
| [Carry, yield and rates](docs/strategies/rates.md) | 9 | curve carry, duration timing, barbell against bullet |
| [Volatility](docs/strategies/volatility.md) | 9 | VIX curve carry, variance premium, correlation brake |
| [Options](docs/strategies/options.md) | 8 | put writing, delta-hedged strangle, risk reversal (model-priced) |
| [Calendar and seasonality](docs/strategies/seasonality.md) | 9 | turn of month, overnight hold, month-end rebalancing |
| [Portfolio construction](docs/strategies/allocation.md) | 9 | risk parity, HRP, minimum CVaR, shrunk mean-variance |
| [Crypto perpetuals](docs/strategies/crypto.md) | 6 | funding carry, coin momentum, liquidation bounce |
| [Statistical learning](docs/strategies/learning.md) | 4 | ridge cross-section, expert weighting, hidden Markov regimes |

32 are classics, 51 are published ideas adapted for this repository, and 18 are original designs. All code is written from scratch, and
every published idea names its source.

And the parts around them:

- **Engine.** Signals from today's close fill at tomorrow's open. There is no option to do otherwise. Costs, short borrow, margin and perpetual
  funding are included.
- **Look-ahead audit.** Hides the future, recomputes the signals and fails if the past changes.
- **Seven gates.** Profit, significance, stability, triple costs, neighbouring parameters, alpha, and a Sharpe ratio deflated for every configuration tried.
- **Walk-forward and overfitting probability** for every parameter grid: `quant101 walk`.
- **Portfolios of strategies** with causal weights: `quant101 combine`.
- **Order tickets** for any broker you connect: [docs/live.md](docs/live.md).

## Bring your own everything

The package makes no network calls and names no vendor. A test fails if anyone adds one. You connect what you like:

```python
from quant101 import backtest, register_source

@register_source("mine")
class MySource:
    def prices(self, symbol):  # a DataFrame: open, high, low, close, volume
        return my_database.load(symbol)

    def series(self, name):    # VIX, UST10Y ... or None
        return None

backtest("dual_momentum", source="mine")
```

Different tickers? Wrap the source in `Rename`. A different universe? Pass `symbols=[...]`. The full guide is [docs/data.md](docs/data.md).

## Do these strategies make money?

Nobody can promise that, and you should close any repository that does. This is what is known:

- **In the lab, 99 of 101 do what they claim.** That tests the code and the logic. It does not prove that the effect exists in your market.
- **On real prices, 37 strategies were checked** on the six ETFs that were available (1999 to 2026, after costs, published defaults). 36 beat
  cash, 20 earned grade B, **none earned grade A**. After correcting for the number of configurations tried, luck cannot be ruled out for any of them.
- **The other 64 have no real-data result here yet.** Run `quant101 audit` on your data and [share the table](https://github.com/ruuOnChain/101-Quant-Strategies/issues/new?template=results.yml).

All numbers, including the bad ones, are in [docs/results.md](docs/results.md).

## Add number 102

```bash
quant101 new my_idea --family trend
quant101 lab my_idea
```

One file, one docstring, one function. The test suite finds it and checks it automatically. Start with
[Write a strategy](docs/write-a-strategy.md), then see [what is most needed](CONTRIBUTING.md#most-wanted).

## Disclaimer

For education and research only. Nothing here is investment advice or a recommendation. Trading can lose all of your money, and leverage, short
selling, options and perpetuals can lose it fast. Past and simulated results do not predict future results. You are responsible for what you trade.

[MIT License](LICENSE) · Built by [RuuOnChain](https://x.com/RuuOnChain)
