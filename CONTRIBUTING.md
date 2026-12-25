# Contributing

Good strategies, better tests and clearer explanations are all welcome. You do not need a finance degree, and you do not need a winning backtest.

## Set up

```bash
git clone https://github.com/ruuOnChain/101-Quant-Strategies.git && cd 101-Quant-Strategies
pip install -e ".[dev]"
pytest -n auto
```

## Most wanted

- **Real-data audits.** 64 strategies have no real-data result yet. Run `quant101 audit --source ...` and [share the table](https://github.com/ruuOnChain/101-Quant-Strategies/issues/new?template=results.yml).
- **Data adapters**, as separate packages. Open an issue and we will link to yours.
- **Attempts to break things.** A strategy that leaks, a cost that is too low, a claim that is too strong.
- **Strategies for thin areas:** crypto, statistical learning, commodities, foreign exchange.
- **Markets outside the US:** calendars, universes and cost tables.

## Adding a strategy

Read [Write a strategy](docs/write-a-strategy.md). A pull request needs:

1. One file in `src/quant101/strategies/<family>/` with all four docstring fields
2. A reason why someone keeps losing money to it, or keeps paying for the service it provides
3. `quant101 lab your_slug --seeds 24` in the description, whatever it says
4. Its lab row, added with `--out research/results/lab.csv`, and regenerated docs (`python research/build_docs.py`)
5. Your own code. Do not paste from other repositories, books or paid courses. Name the source of the idea.

New strategies start at 102 and keep their number for good.

## What will not be merged

- Network calls, vendor SDKs or API keys in the package
- Raw market data
- Performance claims without the command that reproduces them
- Defaults that were tuned on the data they are reported on
- Paid signals, referral links or promotions

## Changing the engine or the gates

Open an issue first. A change that moves results needs a test with numbers worked out by hand and a new run of the result files in the same pull request.

## Style

`ruff check .` must pass. Prefer short functions, plain names and comments that explain *why*. Write docs in simple English, because many readers are not
native speakers.
