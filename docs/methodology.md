# Methodology

What the numbers mean, how they are made, and where they can mislead you.

## Timing

A signal computed from the close of day `t` is filled at the open of day `t+1`, or at the close of `t+1` for close orders. The engine has no
same-bar fill. Between orders, weights drift with prices. Trades smaller than 10% of the position are skipped.

Calendar strategies need to know the schedule in advance. They use published exchange holiday rules, never the last row of the data.

## Costs

| | |
|---|---|
| Trading | 1 to 20 basis points one-way per asset, for commission, half-spread and slippage together |
| Short selling | 0.5% a year |
| Borrowed cash | bill rate plus 0.5% |
| Perpetuals | the funding rate of each day, on the position held through it |
| Options | 2.5% of premium plus 0.5 basis points of notional per leg |

Costs are constants. Market impact is not modelled, so results only hold for sizes that do not move the market.

## The controlled experiment

`quant101 lab` builds two markets from the same random shocks:

- **Planted:** contains the effect the strategy claims to use, such as slowly moving expected returns or a variance premium
- **Placebo:** identical shocks, no effect, no drift, no costs and no interest

An honest strategy earns in the first and nothing in the second. The *lift* is the paired difference in mean return over many seeds. Sharpe ratios are
pooled over seeds, because averaging per-seed Sharpes is biased for strategies that change risk after losses.

**What it proves:** the implementation matches the reasoning, and neither the engine nor the strategy leaks the future.
**What it does not prove:** that the effect exists in real markets, or its size. The planted effects are deliberately strong.

With 101 placebo tests, several t-statistics above 2 are expected by chance. We report them instead of rerunning until they disappear.

## Seven gates

`quant101 audit` grades strategies on your data.

| Gate | Passes when |
|---|---|
| profit | Net Sharpe is above zero |
| significant | The lower end of a 90% block-bootstrap interval is above zero |
| stable | Sharpe is positive in both halves of the sample |
| cost_proof | Sharpe stays positive at triple costs |
| robust | At least 80% of neighbouring parameter sets are positive |
| alpha | Newey-West t-stat against the passive benchmark is above 1.96 |
| deflated | Deflated Sharpe ratio is above 0.95, given every configuration tried |

**A** passes all seven, **B** at least five including profit, **C** makes money but fails more, **F** loses to cash.

A long-only strategy in a rising market passes several gates without skill. Look at *alpha* and *deflated* first.

The deflated Sharpe ratio counts the configurations in this run. It cannot count the ideas that were discarded by you, or by the academics who published
only what worked. Treat it as an upper bound on your confidence.

## Known limits

- Daily bars only. Intraday paths, partial fills and queues are not modelled.
- The default stock list contains firms that survived. Compare those strategies with the equal-weight benchmark of the same list, not with zero.
- Option strategies are **model-priced** from VIX with a simple skew. They show payoff shape, not tradable profit.
- Results published for famous effects often shrink after publication.
- Taxes are ignored.

## References

- Bailey & López de Prado (2014), *The Deflated Sharpe Ratio*
- Bailey, Borwein, López de Prado & Zhu (2017), *The Probability of Backtest Overfitting*
- Politis & Romano (1994), *The Stationary Bootstrap*
- Newey & West (1987), *A Simple, Positive Semi-Definite, Heteroskedasticity and Autocorrelation Consistent Covariance Matrix*
- Harvey, Liu & Zhu (2016), *... and the Cross-Section of Expected Returns*
