# Statistical learning

[All strategies](../CATALOG.md) · [How to read the numbers](../methodology.md)

<a id="s098"></a>

## 098 Ridge regression on ranked signals

**Why it might work.** Single signals are weak and overlap. A heavily regularised linear model learns how to weigh them without the freedom to memorise noise.

**Rules.** Eight price and volume features, ranked each month across stocks. Every January fit a ridge regression of next-month ranked returns on all earlier months, with the last month held out so that labels never overlap the present. Long-short fifths.

**How it fails.** The training period has to resemble the future. It learns momentum in calm years and gets a crash.

| | |
|---|---|
| Code | [`ridge_cross_section`](../../src/quant101/strategies/learning/s098_ridge_cross_section.py) |
| Universe | `stocks`: AAPL MSFT INTC CSCO IBM ORCL QCOM TXN HPQ AMAT ADBE XRX and 72 more |
| Defaults | `alpha=1.0`, `frac=0.2`, `warm=24` |
| Neighbours tested | `alpha` 0.1, 10.0, `frac` 0.1, 0.3 |
| Origin | Published idea, changed as described in the rules. Gu, Kelly & Xiu (2020), Empirical Asset Pricing via Machine Learning; linear and small on purpose |
| Claimed effect | `lead_return`: Slow-moving expected returns rank assets differently within each group |
| Lab, effect planted | Sharpe 0.60 after costs |
| Lab, placebo | Sharpe -0.07 (t = -1.1) |
| Lab verdict | pass, lift t = 9.2 |

<a id="s099"></a>

## 099 Online expert weighting

**Why it might work.** Which rule works best changes over time. Multiplicative weights are a learning rule with a proven bound: in the long run it does nearly as well as the best expert, without knowing which one that is.

**Rules.** Six experts: trend at three speeds, reversal at two speeds, and equal-risk long. Each month multiply an expert's weight by exp(rate x its risk-scaled return), then mix 5% back to equal. Hold the weighted average book. Weekly.

**How it fails.** Regimes that change as fast as it learns. It then always follows the last winner.

| | |
|---|---|
| Code | [`expert_weights`](../../src/quant101/strategies/learning/s099_expert_weights.py) |
| Universe | `multi_asset`: SPY IWM EFA EEM VNQ IEF TLT LQD HYG TIP GLD SLV and 4 more |
| Defaults | `rate=1.0`, `mix=0.05` |
| Neighbours tested | `rate` 0.5, 2.0, `mix` 0.02, 0.15 |
| Origin | Published idea, changed as described in the rules. Freund & Schapire (1997), Hedge algorithm, applied to simple trading rules |
| Claimed effect | `trend`: Expected returns wander slowly, so past returns predict future returns |
| Lab, effect planted | Sharpe 0.94 after costs |
| Lab, placebo | Sharpe -0.07 (t = -1.4) |
| Lab verdict | pass, lift t = 13.8 |
| Six-ETF check, 1999 to 2026 | grade C, 4 of 7 gates, Sharpe 0.15 (-0.12 to 0.42), max drawdown -16% |

<a id="s100"></a>

## 100 Hidden Markov market regimes

**Why it might work.** Bull and bear markets differ more in volatility than in mean, and volatility reveals the state quickly. A two-state model turns that into a probability instead of a guess.

**Rules.** Fit a two-state Gaussian hidden Markov model to all past daily returns, refitted every year. Filter forward only. Hold stocks in proportion to the probability of the calmer state, Treasuries for the rest. Trade when the weight moves by more than 10%.

**How it fails.** Sudden shocks from a calm state: the filter needs several bad days to change its mind.

| | |
|---|---|
| Code | [`hidden_markov_regimes`](../../src/quant101/strategies/learning/s100_hidden_markov_regimes.py) |
| Universe | `spy_ief`: SPY IEF |
| Defaults | `steps=10`, `smooth=3`, `warm=504` |
| Neighbours tested | `steps` 5, 20, `smooth` 1, 10 |
| Origin | Published idea, changed as described in the rules. Hamilton (1989), A New Approach to the Economic Analysis of Nonstationary Time Series |
| Claimed effect | `regime`: Calm bull markets alternate with volatile bear markets |
| Lab, effect planted | Sharpe 0.06 after costs |
| Lab, placebo | Sharpe -0.08 (t = -0.8) |
| Lab verdict | does not pass, lift t = 1.6 |
| Six-ETF check, 2001 to 2026 | grade B, 5 of 7 gates, Sharpe 0.46 (0.12 to 0.79), max drawdown -38% |

<a id="s101"></a>

## 101 The committee

**Why it might work.** The most reliable way to raise a Sharpe ratio is to add a different source of return, not to improve an existing one. Trend, carry, reversal and diversification fail at different times.

**Rules.** Four simple books on the same assets, each scaled to 8% volatility: multi-speed trend, trailing yield over cash, one-week reversal inside an uptrend, and equal-risk long. Combine them with equal-risk weights on their own past returns, then scale to 10%. Weekly.

**How it fails.** In a liquidity crisis, all four hold something that has to be sold.

| | |
|---|---|
| Code | [`the_committee`](../../src/quant101/strategies/learning/s101_the_committee.py) |
| Universe | `core`: SPY EFA EEM VNQ IEF TLT LQD TIP GLD DBC |
| Defaults | `n=252`, `target=0.1` |
| Neighbours tested | `n` 126, 504, `target` 0.07, 0.13 |
| Origin | Designed for this repository.  |
| Claimed effect | `trend`: Expected returns wander slowly, so past returns predict future returns |
| Lab, effect planted | Sharpe 0.81 after costs |
| Lab, placebo | Sharpe 0.07 (t = 1.2) |
| Lab verdict | pass, lift t = 10.7 |
| Six-ETF check, 1999 to 2026 | grade B, 5 of 7 gates, Sharpe 0.39 (0.10 to 0.69), max drawdown -33% |
