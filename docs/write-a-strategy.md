# Write a strategy

A strategy is one file: a docstring that explains it and a function that returns target weights.

```bash
quant101 new my_idea --family trend --universe multi_asset --effect trend
```

## The file

```python
"""Trend weighted by path efficiency

Edge: Who is on the other side, and why do they keep paying?
Rules: What to hold and when to change it, in plain words.
Breaks: The market in which this loses money.
Source: original | Designed for this repository
"""
from quant101.sdk import Market, by_risk, every, lookback, np, strategy


@strategy("trend", "multi_asset", effect="trend", grid={"n": [63, 252]})
def signal(m: Market, n: int = 126):
    return every(by_risk(m, np.sign(lookback(m, n))), "M")
```

- All four docstring fields are required. `Source` starts with `classic`, `adapted` or `original`.
- `effect` names the anomaly you claim to use. The lab plants it. If yours is missing, add it to
  [`synthetic.py`](../src/quant101/synthetic.py).
- `grid` lists neighbouring values for your parameters. They are used to test robustness and they count as trials.

## The one rule

**Row `t` may use data up to the close of session `t`.** It is filled at the open of `t+1`.

| You return | Meaning |
|---|---|
| A number | Target weight as a fraction of equity. Negative is short. |
| A row of NaN | No order today, the position drifts |
| `Orders(open, close)` | Separate targets for the next open and the next close |
| `simulate(...)` | A model-priced option book |

`m` gives you `open high low close volume` (adjusted), `raw`, `divs`, `funding`, `aux`, `rf` and `ret`.

## Useful blocks

| Block | Does |
|---|---|
| `by_risk(m, signal)` | Turns signals in [-1, 1] into equal-risk weights with a volatility target |
| `long_short(score)` | Dollar-neutral top against bottom |
| `every(w, "W")` | Trades only on the first session of each week, month (`"M"`) or quarter (`"Q"`) |
| `latch(enter, leave)` | Holds from entry until exit |
| `band_state(z, enter, leave, stop)` | Mean-reversion positions from a z-score |
| `on_sessions(m, rule)` | Holds calendar sessions without peeking at the schedule |
| `expanding_months(m, solve, warmup)` | Calls an optimiser once a month with past data only |
| `cov_at` `erc_weights` `qp_weights` | Shrunk covariance and optimisers |

## Check it

```bash
quant101 lab my_idea --seeds 16         # does it earn from its effect and only from it?
quant101 audit my_idea --source ...     # the seven gates on real data
pytest -k "102"                         # look-ahead, sanity, neighbours, late listings
```

If the placebo Sharpe is clearly above zero, you have a leak or a bias. If the planted Sharpe is near zero, the rule does not capture what
the docstring says. Both are worth knowing before you look at real prices.

**Do not tune on real data until it looks good.** Set defaults from the reasoning, run once, and report what you got. A grade C with an honest
story is welcome here.
