# Portfolio construction

[All strategies](../CATALOG.md) · [How to read the numbers](../methodology.md)

<a id="s083"></a>

## 083 Inverse volatility

**Why it might work.** Expected returns are hard to estimate, volatilities are easy. If Sharpe ratios are similar, weighting by one over volatility is close to optimal.

**Rules.** Weight each asset by the inverse of its volatility, fully invested, monthly.

**How it fails.** It ignores correlation, so several bond funds together can dominate.

| | |
|---|---|
| Code | [`inverse_volatility`](../../src/quant101/strategies/allocation/s083_inverse_volatility.py) |
| Universe | `core`: SPY EFA EEM VNQ IEF TLT LQD TIP GLD DBC |
| Defaults | `n=60` |
| Neighbours tested | `n` 40, 120, 252 |
| Origin | Well-known idea, own implementation. Naive risk parity; see Maillard, Roncalli & Teiletche (2010) |
| Claimed effect | `premium`: Every asset pays the same reward per unit of its long-run risk |
| Lab, effect planted | Sharpe 0.94 after costs |
| Lab, placebo | Sharpe -0.02 (t = -0.3) |
| Lab verdict | pass, lift t = 61.4 |
| Six-ETF check, 1999 to 2026 | grade B, 5 of 7 gates, Sharpe 0.29 (0.00 to 0.58), max drawdown -44% |

<a id="s084"></a>

## 084 Equal risk contribution

**Why it might work.** A 60/40 portfolio gets about 90% of its risk from stocks. Equalising risk contributions, correlations included, spreads the bet over all sources of return.

**Rules.** Solve for long-only weights with equal contributions to variance from a shrunk one-year covariance. Scale to 8% volatility with at most 1.5 times leverage. Monthly.

**How it fails.** Stocks and bonds falling together, as in 2022.

| | |
|---|---|
| Code | [`equal_risk_contribution`](../../src/quant101/strategies/allocation/s084_equal_risk_contribution.py) |
| Universe | `core`: SPY EFA EEM VNQ IEF TLT LQD TIP GLD DBC |
| Defaults | `n=252`, `target=0.08` |
| Neighbours tested | `n` 126, 378, `target` 0.06, 0.12 |
| Origin | Well-known idea, own implementation. Maillard, Roncalli & Teiletche (2010), Equally Weighted Risk Contribution Portfolios |
| Claimed effect | `premium`: Every asset pays the same reward per unit of its long-run risk |
| Lab, effect planted | Sharpe 0.99 after costs |
| Lab, placebo | Sharpe -0.03 (t = -0.6) |
| Lab verdict | pass, lift t = 57.1 |
| Six-ETF check, 2000 to 2026 | grade B, 5 of 7 gates, Sharpe 0.35 (0.03 to 0.68), max drawdown -24% |

<a id="s085"></a>

## 085 Minimum variance with a cap

**Why it might work.** The minimum-variance portfolio needs no return forecast, and in stocks it has beaten the index per unit of risk because low-risk stocks were underpriced.

**Rules.** Minimise variance over long-only weights capped at 6% per stock, with a shrunk one-year covariance. Monthly.

**How it fails.** Concentrates in defensive sectors and lags strong bull markets.

| | |
|---|---|
| Code | [`minimum_variance`](../../src/quant101/strategies/allocation/s085_minimum_variance.py) |
| Universe | `stocks`: AAPL MSFT INTC CSCO IBM ORCL QCOM TXN HPQ AMAT ADBE XRX and 72 more |
| Defaults | `n=252`, `cap=0.06` |
| Neighbours tested | `n` 126, 504, `cap` 0.04, 0.1 |
| Origin | Well-known idea, own implementation. Clarke, de Silva & Thorley (2006), Minimum-Variance Portfolios in the U.S. Equity Market |
| Claimed effect | `low_risk`: High-beta assets earn less than their beta deserves |
| Lab, effect planted | Sharpe 0.52 after costs |
| Lab, placebo | Sharpe 0.06 (t = 0.8) |
| Lab verdict | pass, lift t = 50.1 |

<a id="s086"></a>

## 086 Hierarchical risk parity

**Why it might work.** Inverting a covariance matrix amplifies its errors. Clustering assets first and splitting risk down the tree uses the correlation structure without inverting anything.

**Rules.** Cluster on correlation distance, order the assets by the tree, then split capital recursively by inverse cluster variance. Monthly.

**How it fails.** Small data changes can flip the tree and cause turnover.

| | |
|---|---|
| Code | [`hierarchical_risk_parity`](../../src/quant101/strategies/allocation/s086_hierarchical_risk_parity.py) |
| Universe | `multi_asset`: SPY IWM EFA EEM VNQ IEF TLT LQD HYG TIP GLD SLV and 4 more |
| Defaults | `n=252`, `method=single` |
| Neighbours tested | `n` 126, 378, `method` average, ward |
| Origin | Well-known idea, own implementation. López de Prado (2016), Building Diversified Portfolios that Outperform Out of Sample |
| Claimed effect | `premium`: Every asset pays the same reward per unit of its long-run risk |
| Lab, effect planted | Sharpe 1.14 after costs |
| Lab, placebo | Sharpe 0.07 (t = 1.0) |
| Lab verdict | pass, lift t = 37.2 |
| Six-ETF check, 2000 to 2026 | grade C, 4 of 7 gates, Sharpe 0.15 (-0.14 to 0.48), max drawdown -47% |

<a id="s087"></a>

## 087 Maximum diversification

**Why it might work.** If every asset pays the same reward per unit of risk, the portfolio with the highest ratio of average volatility to portfolio volatility is the best one.

**Rules.** Maximise the diversification ratio over long-only weights: minimum variance on the correlation matrix, then divide by volatility. Cap each asset at 30% before rescaling. Monthly.

**How it fails.** Loads on the oddest asset, whether or not it earns anything.

| | |
|---|---|
| Code | [`maximum_diversification`](../../src/quant101/strategies/allocation/s087_maximum_diversification.py) |
| Universe | `multi_asset`: SPY IWM EFA EEM VNQ IEF TLT LQD HYG TIP GLD SLV and 4 more |
| Defaults | `n=252`, `cap=0.3` |
| Neighbours tested | `n` 126, 378, `cap` 0.2, 0.5 |
| Origin | Well-known idea, own implementation. Choueifaty & Coignard (2008), Toward Maximum Diversification |
| Claimed effect | `premium`: Every asset pays the same reward per unit of its long-run risk |
| Lab, effect planted | Sharpe 1.25 after costs |
| Lab, placebo | Sharpe 0.05 (t = 0.6) |
| Lab verdict | pass, lift t = 40.0 |
| Six-ETF check, 2000 to 2026 | grade C, 4 of 7 gates, Sharpe 0.25 (-0.04 to 0.56), max drawdown -46% |

<a id="s088"></a>

## 088 Risk parity with a trend filter

**Why it might work.** Risk parity diversifies but never sells. A trend filter on each asset removes the ones in a bear market, which is where risk parity loses most.

**Rules.** Equal-risk weights. An asset keeps its share if its 10-month trend is positive, otherwise the share goes to cash. 8% volatility. Monthly.

**How it fails.** Whipsaws in every asset at once.

| | |
|---|---|
| Code | [`trend_filtered_risk_parity`](../../src/quant101/strategies/allocation/s088_trend_filtered_risk_parity.py) |
| Universe | `core`: SPY EFA EEM VNQ IEF TLT LQD TIP GLD DBC |
| Defaults | `trend=210`, `target=0.08`, `n=252` |
| Neighbours tested | `trend` 126, 252, `target` 0.06, 0.12 |
| Origin | Published idea, changed as described in the rules. Clare, Seaton, Smith & Thomas (2016), The Trend Is Our Friend |
| Claimed effect | `trend`: Expected returns wander slowly, so past returns predict future returns |
| Lab, effect planted | Sharpe 0.65 after costs |
| Lab, placebo | Sharpe -0.24 (t = -4.3) |
| Lab verdict | does not pass, lift t = 8.2 |
| Six-ETF check, 2000 to 2026 | grade B, 6 of 7 gates, Sharpe 0.48 (0.20 to 0.76), max drawdown -12% |

<a id="s089"></a>

## 089 Minimum expected shortfall

**Why it might work.** Variance treats a gain like a loss. Minimising the average of the worst 5% of days targets what hurts and reacts to fat tails that a covariance matrix cannot see.

**Rules.** Minimise historical 95% expected shortfall over two years of daily returns, long-only, 35% cap, solved as a linear programme. Scale to a 1% daily shortfall, at most 1.5 times. Monthly.

**How it fails.** Uses about 25 observations per solve. The next tail event is usually a different one.

| | |
|---|---|
| Code | [`minimum_cvar`](../../src/quant101/strategies/allocation/s089_minimum_cvar.py) |
| Universe | `core`: SPY EFA EEM VNQ IEF TLT LQD TIP GLD DBC |
| Defaults | `cap=0.35`, `limit=0.01`, `n=504`, `tail=0.05` |
| Neighbours tested | `cap` 0.25, 0.5, `limit` 0.007, 0.014 |
| Origin | Well-known idea, own implementation. Rockafellar & Uryasev (2000), Optimization of Conditional Value-at-Risk |
| Claimed effect | `premium`: Every asset pays the same reward per unit of its long-run risk |
| Lab, effect planted | Sharpe 0.95 after costs |
| Lab, placebo | Sharpe 0.00 (t = 0.0) |
| Lab verdict | pass, lift t = 39.0 |
| Six-ETF check, 2001 to 2026 | grade B, 5 of 7 gates, Sharpe 0.32 (0.02 to 0.66), max drawdown -22% |

<a id="s090"></a>

## 090 Adaptive asset allocation

**Why it might work.** Momentum says what to own, covariance says how much. Each corrects the other's typical mistake: a concentrated momentum book and a minimum-variance portfolio full of falling assets.

**Rules.** Take the better half of assets by 6-month return, keep those with a positive return, then minimise variance among them with a 50% cap. Monthly.

**How it fails.** Correlation shifts right after a rebalance.

| | |
|---|---|
| Code | [`adaptive_allocation`](../../src/quant101/strategies/allocation/s090_adaptive_allocation.py) |
| Universe | `core`: SPY EFA EEM VNQ IEF TLT LQD TIP GLD DBC |
| Defaults | `look=126`, `n=60` |
| Neighbours tested | `look` 63, 189, 252, `n` 40, 120 |
| Origin | Published idea, changed as described in the rules. Butler, Philbrick & Gordillo (2012), Adaptive Asset Allocation |
| Claimed effect | `trend`: Expected returns wander slowly, so past returns predict future returns |
| Lab, effect planted | Sharpe 0.56 after costs |
| Lab, placebo | Sharpe 0.02 (t = 0.3) |
| Lab verdict | pass, lift t = 8.0 |
| Six-ETF check, 1999 to 2026 | grade B, 6 of 7 gates, Sharpe 0.55 (0.29 to 0.85), max drawdown -20% |

<a id="s091"></a>

## 091 Mean-variance with heavy shrinkage

**Why it might work.** Plain mean-variance optimisation maximises estimation error. Shrinking expected returns most of the way to equal Sharpe ratios keeps a small, honest amount of information from the data.

**Rules.** Expected Sharpe of each asset = 80% common value + 20% own 12-month trend score. Solve long-only mean-variance with a shrunk covariance and a 35% cap. Monthly.

**How it fails.** With shrinkage it behaves like risk parity, without it like a momentum fund. There is no free middle.

| | |
|---|---|
| Code | [`shrunk_mean_variance`](../../src/quant101/strategies/allocation/s091_shrunk_mean_variance.py) |
| Universe | `core`: SPY EFA EEM VNQ IEF TLT LQD TIP GLD DBC |
| Defaults | `own=0.2`, `cap=0.35`, `n=252` |
| Neighbours tested | `own` 0.1, 0.4, `cap` 0.25, 0.5 |
| Origin | Published idea, changed as described in the rules. Jorion (1986); DeMiguel, Garlappi & Uppal (2009); trend prior is ours |
| Claimed effect | `premium`: Every asset pays the same reward per unit of its long-run risk |
| Lab, effect planted | Sharpe 0.90 after costs |
| Lab, placebo | Sharpe -0.09 (t = -1.6) |
| Lab verdict | pass, lift t = 38.1 |
| Six-ETF check, 2000 to 2026 | grade C, 4 of 7 gates, Sharpe 0.28 (-0.01 to 0.59), max drawdown -48% |
