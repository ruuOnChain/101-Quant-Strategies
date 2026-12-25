# Pairs and statistical arbitrage

[All strategies](../CATALOG.md) · [How to read the numbers](../methodology.md)

<a id="s039"></a>

## 039 Gold-silver ratio

**Why it might work.** Both metals share monetary demand, silver adds an industrial part. The ratio stretches in panics and recoveries and usually comes back.

**Rules.** z-score of log(gold/silver) over 120 days. Beyond 1.75, short the rich metal and buy the cheap one. Leave inside 0.25, give up beyond 4. Legs sized by inverse volatility.

**How it fails.** The ratio can re-base for years, as after 2011.

| | |
|---|---|
| Code | [`gold_silver_ratio`](../../src/quant101/strategies/statarb/s039_gold_silver_ratio.py) |
| Universe | `gold_silver`: GLD SLV |
| Defaults | `n=120`, `enter=1.75` |
| Neighbours tested | `n` 80, 180, `enter` 1.25, 2.25 |
| Origin | Well-known idea, own implementation. Ratio trading; band exits and volatility-matched legs are ours |
| Claimed effect | `spread`: Related assets share a random walk and deviate from it for weeks |
| Lab, effect planted | Sharpe 1.31 after costs |
| Lab, placebo | Sharpe -0.05 (t = -0.9) |
| Lab verdict | pass, lift t = 21.4 |

<a id="s040"></a>

## 040 Distance pairs

**Why it might work.** Two stocks that moved together for a year share drivers. When they separate without a common cause, arbitrageurs close the gap.

**Rules.** Every quarter pick the 20 pairs with the smallest squared distance between normalised prices over the past year. Trade a pair when its gap exceeds 2 formation standard deviations, close it when the gap is gone.

**How it fails.** Mergers, spin-offs and real divergence. Crowding has shrunk the edge since the early 2000s.

| | |
|---|---|
| Code | [`distance_pairs`](../../src/quant101/strategies/statarb/s040_distance_pairs.py) |
| Universe | `stocks`: AAPL MSFT INTC CSCO IBM ORCL QCOM TXN HPQ AMAT ADBE XRX and 72 more |
| Defaults | `pairs=20`, `enter=2.0`, `n=252` |
| Neighbours tested | `pairs` 10, 40, `enter` 1.5, 2.5 |
| Origin | Well-known idea, own implementation. Gatev, Goetzmann & Rouwenhorst (2006), Pairs Trading |
| Claimed effect | `spread`: Related assets share a random walk and deviate from it for weeks |
| Lab, effect planted | Sharpe 5.05 after costs |
| Lab, placebo | Sharpe 0.05 (t = 0.8) |
| Lab verdict | pass, lift t = 68.4 |

<a id="s041"></a>

## 041 Cointegrated country pairs

**Why it might work.** Economies with the same exports or the same central bank are priced off the same factors. A stationary spread between them is a tradable long-run relation.

**Rules.** Every quarter test all pairs over two years: regress one log price on the other, then run a Dickey-Fuller regression on the residual. Keep the 8 most stationary pairs with a hedge ratio between 0.4 and 2.5. Enter at 1.75 standard deviations, exit at 0.25, stop at 4.

**How it fails.** Testing 190 pairs always finds some. Many formed pairs are luck and drift apart.

| | |
|---|---|
| Code | [`cointegrated_countries`](../../src/quant101/strategies/statarb/s041_cointegrated_countries.py) |
| Universe | `countries`: EWJ EWG EWU EWC EWA EWH EWS EWZ EWY EWT EWW EWP and 8 more |
| Defaults | `pairs=8`, `enter=1.75`, `n=504` |
| Neighbours tested | `pairs` 5, 12, `enter` 1.5, 2.25 |
| Origin | Published idea, changed as described in the rules. Engle & Granger (1987); Vidyamurthy (2004), Pairs Trading |
| Claimed effect | `spread`: Related assets share a random walk and deviate from it for weeks |
| Lab, effect planted | Sharpe 2.75 after costs |
| Lab, placebo | Sharpe -0.05 (t = -0.8) |
| Lab verdict | pass, lift t = 39.4 |

<a id="s042"></a>

## 042 Kalman-filtered size spread

**Why it might work.** Large and small caps share the market factor, but the hedge ratio drifts. A filter that tracks the ratio separates temporary deviations from slow changes.

**Rules.** Model log(IWM) = a + b*log(SPY) with random-walk coefficients. The one-step forecast error, scaled by its own forecast deviation and smoothed over 5 days, is the signal. Enter at 1, leave at 0.

**How it fails.** A filter that adapts too fast explains the signal away. One that adapts too slowly is a static regression.

| | |
|---|---|
| Code | [`kalman_hedge_pair`](../../src/quant101/strategies/statarb/s042_kalman_hedge_pair.py) |
| Universe | `index`: SPY QQQ IWM DIA |
| Defaults | `q=1e-05`, `enter=1.0` |
| Neighbours tested | `q` 3e-06, 3e-05, `enter` 0.75, 1.25 |
| Origin | Published idea, changed as described in the rules. Elliott, van der Hoek & Malcolm (2005), Pairs Trading; time-varying hedge ratio |
| Claimed effect | `spread`: Related assets share a random walk and deviate from it for weeks |
| Lab, effect planted | Sharpe 1.17 after costs |
| Lab, placebo | Sharpe 0.06 (t = 0.9) |
| Lab verdict | pass, lift t = 19.8 |

<a id="s043"></a>

## 043 Eigenportfolio residual reversion

**Why it might work.** A few principal components explain most common stock moves. What remains is mostly order flow, and order flow mean-reverts.

**Rules.** Each month extract 5 eigenportfolios from a year of standardised returns. Each day regress the last 60 returns of every stock on them, fit an Ornstein-Uhlenbeck process to the cumulative residual and trade its s-score: enter beyond 1.25, leave inside 0.5. Only names with a half-life under 25 days.

**How it fails.** Quant deleveraging, August 2007. Everyone holds the same residuals.

| | |
|---|---|
| Code | [`eigenportfolio_residuals`](../../src/quant101/strategies/statarb/s043_eigenportfolio_residuals.py) |
| Universe | `stocks`: AAPL MSFT INTC CSCO IBM ORCL QCOM TXN HPQ AMAT ADBE XRX and 72 more |
| Defaults | `factors=5`, `enter=1.25`, `n=252`, `win=60` |
| Neighbours tested | `factors` 3, 8, `enter` 1.0, 1.5 |
| Origin | Well-known idea, own implementation. Avellaneda & Lee (2010), Statistical Arbitrage in the U.S. Equities Market |
| Claimed effect | `spread`: Related assets share a random walk and deviate from it for weeks |
| Lab, effect planted | Sharpe 5.82 after costs |
| Lab, placebo | Sharpe 0.10 (t = 1.4) |
| Lab verdict | pass, lift t = 94.3 |

<a id="s044"></a>

## 044 Oil curve spread

**Why it might work.** Two funds hold the same commodity at different points of the futures curve. Their ratio drifts with roll yield and swings around the drift when the front contract is squeezed.

**Rules.** Residual of log(USO/USL) from its own 60-day linear trend, in standard deviations. Beyond 1.5 go against it, leave at zero. Both legs equal.

**How it fails.** April 2020: the front of the curve collapsed and both funds changed their mandate.

| | |
|---|---|
| Code | [`oil_curve_spread`](../../src/quant101/strategies/statarb/s044_oil_curve_spread.py) |
| Universe | `oil`: USO USL |
| Defaults | `n=60`, `enter=1.5` |
| Neighbours tested | `n` 40, 90, `enter` 1.25, 2.0 |
| Origin | Designed for this repository.  |
| Claimed effect | `spread`: Related assets share a random walk and deviate from it for weeks |
| Lab, effect planted | Sharpe 0.58 after costs |
| Lab, placebo | Sharpe 0.04 (t = 0.8) |
| Lab verdict | pass, lift t = 10.6 |

<a id="s045"></a>

## 045 Credit against its equity hedge

**Why it might work.** High-yield bonds are a mix of duration and equity risk. When the bond fund departs from that mix it is usually fund flow, which reverses within weeks.

**Rules.** Regress HYG returns on SPY and IEF over 120 days. Sum the residuals over 20 days and standardise. Beyond 1.5 trade HYG against the hedge portfolio, leave inside 0.25.

**How it fails.** Default cycles, when credit leads equity and the gap is information.

| | |
|---|---|
| Code | [`credit_equity_gap`](../../src/quant101/strategies/statarb/s045_credit_equity_gap.py) |
| Universe | `credit`: HYG LQD IEF SPY |
| Defaults | `n=120`, `enter=1.5` |
| Neighbours tested | `n` 90, 180, `enter` 1.25, 2.0 |
| Origin | Designed for this repository.  |
| Claimed effect | `spread`: Related assets share a random walk and deviate from it for weeks |
| Lab, effect planted | Sharpe 0.95 after costs |
| Lab, placebo | Sharpe 0.16 (t = 2.6) |
| Lab verdict | pass, lift t = 12.4 |

<a id="s046"></a>

## 046 Index triangle

**Why it might work.** The major US indices overlap heavily. When one runs ahead of the average of the others within a month, rotation flows are usually behind it, and they mean-revert.

**Rules.** For each index, log price minus the average log price of the group, as a 40-day z-score. Weight = -z clipped to 2, demeaned, 100% gross. Trade weekly.

**How it fails.** A long one-way leadership, such as growth in 2020.

| | |
|---|---|
| Code | [`index_triangle`](../../src/quant101/strategies/statarb/s046_index_triangle.py) |
| Universe | `index`: SPY QQQ IWM DIA |
| Defaults | `n=40`, `clip=2.0` |
| Neighbours tested | `n` 25, 60, `clip` 1.5, 3.0 |
| Origin | Designed for this repository.  |
| Claimed effect | `spread`: Related assets share a random walk and deviate from it for weeks |
| Lab, effect planted | Sharpe 2.38 after costs |
| Lab, placebo | Sharpe 0.01 (t = 0.2) |
| Lab verdict | pass, lift t = 42.0 |

<a id="s047"></a>

## 047 Gold against real yields

**Why it might work.** Gold competes with inflation-linked bonds: both protect purchasing power, only one pays interest. When gold moves without the linkers, the move is often speculative.

**Rules.** Regress log gold on log TIP and log IEF over one year. Buy gold when the residual is below -1.5 standard deviations, leave at the mean. Long or cash, never short.

**How it fails.** The relation broke after 2022, when central banks bought gold regardless of real yields.

| | |
|---|---|
| Code | [`gold_real_yield_gap`](../../src/quant101/strategies/statarb/s047_gold_real_yield_gap.py) |
| Universe | `gold_tips`: GLD TIP IEF |
| Defaults | `n=252`, `enter=1.5` |
| Neighbours tested | `n` 180, 378, `enter` 1.0, 2.0 |
| Origin | Published idea, changed as described in the rules. Erb & Harvey (2013), The Golden Dilemma; residual trading rule is ours |
| Claimed effect | `spread`: Related assets share a random walk and deviate from it for weeks |
| Lab, effect planted | Sharpe 0.88 after costs |
| Lab, placebo | Sharpe 0.03 (t = 0.6) |
| Lab verdict | pass, lift t = 13.6 |
