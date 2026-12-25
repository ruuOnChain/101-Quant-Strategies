# Research

| File | What it is |
|---|---|
| `results/lab.csv` | The controlled experiment for all 101 strategies |
| `results/etf6_audit.csv` | The seven-gate audit on six ETFs |
| `build_docs.py` | Turns both files and the docstrings into the catalogue, the results page and the chart |

Reproduce the lab (about 15 minutes of CPU time, no data needed):

```bash
quant101 lab --seeds 24 --out research/results/lab.csv
```

Reproduce the six-ETF audit with your own copy of SPY, IWM, EFA, EEM, VNQ and IEF. Numbers will differ slightly between vendors:

```bash
quant101 audit --source csv:my_data --start 1999-01-01 --cash 0.02 --out research/results/etf6_audit.csv
```

Then run `python research/build_docs.py`. Raw prices never belong in this repository.
