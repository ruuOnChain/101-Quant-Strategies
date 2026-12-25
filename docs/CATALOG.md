# The 101 strategies

**Lab** is the Sharpe ratio after costs in a synthetic market where the claimed effect was planted. **Placebo** is the
same without the effect. Neither is a performance forecast. **Real** is the net Sharpe ratio on six ETFs for the
strategies that can run on them ([details](results.md)).

## Trend following

| # | Strategy | Origin | Needs | Lab | Placebo | Real |
|--:|---|---|---|--:|--:|--:|
| 1 | [Volatility-scaled time-series momentum](strategies/trend.md#s001) | classic | `multi_asset` | 1.15 | -0.03 | 0.31 |
| 2 | [Four-horizon trend vote](strategies/trend.md#s002) | classic | `multi_asset` | 1.33 | 0.01 | 0.29 |
| 3 | [EWMA crossover ladder](strategies/trend.md#s003) | adapted | `multi_asset` | 1.27 | 0.03 | 0.38 |
| 4 | [Donchian channel ensemble](strategies/trend.md#s004) | adapted | `multi_asset` | 1.39 | 0.12 | 0.19 |
| 5 | [Trend weighted by path efficiency](strategies/trend.md#s005) | adapted | `multi_asset` | 1.45 | -0.03 | 0.12 |
| 6 | [Ten-month moving-average allocation](strategies/trend.md#s006) | classic | `core` | 0.55 | -0.03 | 0.47 |
| 7 | [Market timer with a dead zone](strategies/trend.md#s007) | adapted | `spy` | 0.52 | -0.02 | 0.55 |
| 8 | [Regression-slope trend with a significance filter](strategies/trend.md#s008) | adapted | `multi_asset` | 1.33 | -0.11 | 0.23 |
| 9 | [Breakout with a chandelier stop](strategies/trend.md#s009) | adapted | `multi_asset` | 1.33 | -0.09 | 0.19 |
| 10 | [Drawdown ladder](strategies/trend.md#s010) | original | `core` | 0.53 | -0.13 | 0.29 |
| 11 | [Local-linear-trend Kalman filter](strategies/trend.md#s011) | adapted | `multi_asset` | 1.35 | -0.05 | 0.22 |
| 12 | [Trend confirmed by acceleration](strategies/trend.md#s012) | adapted | `multi_asset` | 1.41 | 0.02 | 0.39 |
| 13 | [Trend on a volatility clock](strategies/trend.md#s013) | original | `multi_asset` | 1.27 | -0.01 | 0.18 |
| 14 | [Trend gated by cross-asset agreement](strategies/trend.md#s014) | original | `multi_asset` | 1.30 | -0.03 | 0.20 |

## Cross-sectional momentum

| # | Strategy | Origin | Needs | Lab | Placebo | Real |
|--:|---|---|---|--:|--:|--:|
| 15 | [Twelve-minus-one momentum](strategies/momentum.md#s015) | classic | `stocks` | 1.01 | 0.04 |  |
| 16 | [Residual momentum](strategies/momentum.md#s016) | adapted | `stocks` | 1.26 | 0.01 |  |
| 17 | [Sector rotation with an absolute filter](strategies/momentum.md#s017) | adapted | `sectors` | 0.58 | -0.03 |  |
| 18 | [Country momentum](strategies/momentum.md#s018) | adapted | `countries` | 1.89 | -0.09 |  |
| 19 | [Distance to the 52-week high](strategies/momentum.md#s019) | classic | `stocks` | 0.84 | -0.05 |  |
| 20 | [Quiet momentum](strategies/momentum.md#s020) | adapted | `stocks` | 0.88 | 0.08 |  |
| 21 | [Dual momentum](strategies/momentum.md#s021) | adapted | `core` | 0.70 | -0.01 | 0.47 |
| 22 | [Momentum with crash control](strategies/momentum.md#s022) | classic | `stocks` | 0.97 | 0.08 |  |
| 23 | [Betting against beta](strategies/momentum.md#s023) | adapted | `stocks` | 0.68 | -0.06 |  |
| 24 | [Style momentum](strategies/momentum.md#s024) | adapted | `styles` | 2.03 | -0.02 |  |
| 25 | [Intermediate-horizon momentum](strategies/momentum.md#s025) | classic | `stocks` | 0.31 | -0.20 |  |
| 26 | [Rank-stability momentum](strategies/momentum.md#s026) | original | `stocks` | 1.01 | 0.01 |  |

## Mean reversion

| # | Strategy | Origin | Needs | Lab | Placebo | Real |
|--:|---|---|---|--:|--:|--:|
| 27 | [Two-day RSI pullback](strategies/reversion.md#s027) | classic | `index` | 0.63 | 0.03 |  |
| 28 | [Weekly cross-sectional reversal](strategies/reversion.md#s028) | classic | `stocks` | 0.11 | -0.04 |  |
| 29 | [Sector-neutral residual reversal](strategies/reversion.md#s029) | adapted | `stocks` | 0.08 | 0.04 |  |
| 30 | [Bollinger band re-entry](strategies/reversion.md#s030) | adapted | `index` | 0.63 | -0.05 |  |
| 31 | [Internal bar strength](strategies/reversion.md#s031) | adapted | `index` | 0.79 | -0.00 |  |
| 32 | [Losing-streak bounce](strategies/reversion.md#s032) | adapted | `index` | 0.88 | 0.02 |  |
| 33 | [Overnight-intraday tug of war](strategies/reversion.md#s033) | adapted | `stocks` | 0.08 | 0.06 |  |
| 34 | [Sector snapback](strategies/reversion.md#s034) | original | `sectors` | 2.18 | -0.04 |  |
| 35 | [Reversal on normal volume](strategies/reversion.md#s035) | adapted | `stocks` | 0.08 | 0.04 |  |
| 36 | [Lottery-stock fade](strategies/reversion.md#s036) | adapted | `stocks` | 0.49 | 0.04 |  |
| 37 | [Volatility-normalised shock absorber](strategies/reversion.md#s037) | original | `multi_asset` | 1.02 | 0.05 | 0.01 |
| 38 | [Long-horizon country reversal](strategies/reversion.md#s038) | adapted | `countries` | 0.61 | 0.10 |  |

## Pairs and statistical arbitrage

| # | Strategy | Origin | Needs | Lab | Placebo | Real |
|--:|---|---|---|--:|--:|--:|
| 39 | [Gold-silver ratio](strategies/statarb.md#s039) | classic | `gold_silver` | 1.31 | -0.05 |  |
| 40 | [Distance pairs](strategies/statarb.md#s040) | classic | `stocks` | 5.05 | 0.05 |  |
| 41 | [Cointegrated country pairs](strategies/statarb.md#s041) | adapted | `countries` | 2.75 | -0.05 |  |
| 42 | [Kalman-filtered size spread](strategies/statarb.md#s042) | adapted | `index` | 1.17 | 0.06 |  |
| 43 | [Eigenportfolio residual reversion](strategies/statarb.md#s043) | classic | `stocks` | 5.82 | 0.10 |  |
| 44 | [Oil curve spread](strategies/statarb.md#s044) | original | `oil` | 0.58 | 0.04 |  |
| 45 | [Credit against its equity hedge](strategies/statarb.md#s045) | original | `credit` | 0.95 | 0.16 |  |
| 46 | [Index triangle](strategies/statarb.md#s046) | original | `index` | 2.38 | 0.01 |  |
| 47 | [Gold against real yields](strategies/statarb.md#s047) | adapted | `gold_tips` | 0.88 | 0.03 |  |

## Carry, yield and rates

| # | Strategy | Origin | Needs | Lab | Placebo | Real |
|--:|---|---|---|--:|--:|--:|
| 48 | [Carry along the Treasury curve](strategies/rates.md#s048) | adapted | `treasuries` + UST3M, UST5Y, UST10Y, UST30Y | 0.36 | -0.02 |  |
| 49 | [Bond trend](strategies/rates.md#s049) | classic | `bonds` | 1.26 | -0.02 |  |
| 50 | [Duration timing](strategies/rates.md#s050) | adapted | `tlt` + UST3M, UST30Y | 0.35 | -0.00 |  |
| 51 | [Credit carry with a trend gate](strategies/rates.md#s051) | adapted | `credit` | 0.28 | -0.02 |  |
| 52 | [Breakeven inflation momentum](strategies/rates.md#s052) | original | `inflation` | 0.44 | -0.03 |  |
| 53 | [Barbell against bullet](strategies/rates.md#s053) | original | `treasuries` | 1.20 | -0.12 |  |
| 54 | [Country dividend carry](strategies/rates.md#s054) | adapted | `countries` | 0.44 | -0.10 |  |
| 55 | [Bond value and trend](strategies/rates.md#s055) | adapted | `tlt` + UST10Y | 0.61 | -0.09 |  |
| 56 | [Income per unit of risk](strategies/rates.md#s056) | original | `bonds` | 0.10 | 0.01 |  |

## Volatility

| # | Strategy | Origin | Needs | Lab | Placebo | Real |
|--:|---|---|---|--:|--:|--:|
| 57 | [Volatility-managed equity](strategies/volatility.md#s057) | classic | `spy` | 0.76 | 0.02 | 0.46 |
| 58 | [VIX curve carry](strategies/volatility.md#s058) | adapted | `vix_etp` + VIX, VIX3M | 0.91 | -0.08 |  |
| 59 | [Fear-spike buyer](strategies/volatility.md#s059) | adapted | `spy` + VIX | 1.12 | 0.06 |  |
| 60 | [Variance-premium timer](strategies/volatility.md#s060) | adapted | `spy` + VIX | 1.03 | 0.00 |  |
| 61 | [Semivariance scaling](strategies/volatility.md#s061) | original | `core` | 1.00 | -0.02 | 0.38 |
| 62 | [Calm sectors](strategies/volatility.md#s062) | adapted | `sectors` | 0.46 | 0.03 |  |
| 63 | [Range-compression breakout](strategies/volatility.md#s063) | adapted | `multi_asset` | 0.35 | 0.10 | -0.23 |
| 64 | [Volatility carry with its own insurance](strategies/volatility.md#s064) | original | `vix_etp` + VIX, VIX3M | 1.09 | 0.06 |  |
| 65 | [Correlation brake](strategies/volatility.md#s065) | original | `core` | 0.92 | -0.12 | 0.25 |

## Options (model-priced)

| # | Strategy | Origin | Needs | Lab | Placebo | Real |
|--:|---|---|---|--:|--:|--:|
| 66 | [Cash-secured put writing](strategies/options.md#s066) | classic | `spy` + VIX | 1.07 | 0.13 |  |
| 67 | [Covered calls](strategies/options.md#s067) | classic | `spy` + VIX | 0.02 | -0.13 |  |
| 68 | [Iron condor](strategies/options.md#s068) | classic | `spy` + VIX | 0.71 | -0.10 |  |
| 69 | [Put spreads only when premium is rich](strategies/options.md#s069) | adapted | `spy` + VIX, VIX3M | 0.43 | 0.07 |  |
| 70 | [Delta-hedged strangle](strategies/options.md#s070) | classic | `spy` + VIX | 1.79 | 0.04 |  |
| 71 | [Zero-cost style collar](strategies/options.md#s071) | classic | `spy` + VIX | 0.34 | -0.23 |  |
| 72 | [Put ratio spread](strategies/options.md#s072) | classic | `spy` + VIX | 1.27 | 0.01 |  |
| 73 | [Skew-harvesting risk reversal](strategies/options.md#s073) | adapted | `spy` + VIX | 0.44 | 0.11 |  |

## Calendar and seasonality

| # | Strategy | Origin | Needs | Lab | Placebo | Real |
|--:|---|---|---|--:|--:|--:|
| 74 | [Turn of the month](strategies/seasonality.md#s074) | classic | `spy` | 1.43 | 0.08 | 0.38 |
| 75 | [Winter equities, summer bonds](strategies/seasonality.md#s075) | classic | `spy_ief` | 0.79 | -0.02 | 0.42 |
| 76 | [Pre-holiday session](strategies/seasonality.md#s076) | classic | `spy` | 1.22 | -0.04 | 0.36 |
| 77 | [Overnight hold](strategies/seasonality.md#s077) | adapted | `spy` | 1.48 | 0.09 | 0.32 |
| 78 | [Option-expiry week](strategies/seasonality.md#s078) | classic | `spy` | 1.18 | -0.06 | 0.05 |
| 79 | [Same-calendar-month seasonality](strategies/seasonality.md#s079) | classic | `stocks` | 1.76 | -0.03 |  |
| 80 | [Front-running the monthly rebalance](strategies/seasonality.md#s080) | adapted | `stock_bond` | 2.08 | 0.03 |  |
| 81 | [Turnaround Tuesday](strategies/seasonality.md#s081) | adapted | `spy` | 1.33 | -0.03 | 0.28 |
| 82 | [Month-end duration demand](strategies/seasonality.md#s082) | adapted | `tlt` | 0.91 | 0.11 |  |

## Portfolio construction

| # | Strategy | Origin | Needs | Lab | Placebo | Real |
|--:|---|---|---|--:|--:|--:|
| 83 | [Inverse volatility](strategies/allocation.md#s083) | classic | `core` | 0.94 | -0.02 | 0.29 |
| 84 | [Equal risk contribution](strategies/allocation.md#s084) | classic | `core` | 0.99 | -0.03 | 0.35 |
| 85 | [Minimum variance with a cap](strategies/allocation.md#s085) | classic | `stocks` | 0.52 | 0.06 |  |
| 86 | [Hierarchical risk parity](strategies/allocation.md#s086) | classic | `multi_asset` | 1.14 | 0.07 | 0.15 |
| 87 | [Maximum diversification](strategies/allocation.md#s087) | classic | `multi_asset` | 1.25 | 0.05 | 0.25 |
| 88 | [Risk parity with a trend filter](strategies/allocation.md#s088) | adapted | `core` | 0.65 ✗ | -0.24 | 0.48 |
| 89 | [Minimum expected shortfall](strategies/allocation.md#s089) | classic | `core` | 0.95 | 0.00 | 0.32 |
| 90 | [Adaptive asset allocation](strategies/allocation.md#s090) | adapted | `core` | 0.56 | 0.02 | 0.55 |
| 91 | [Mean-variance with heavy shrinkage](strategies/allocation.md#s091) | adapted | `core` | 0.90 | -0.09 | 0.28 |

## Crypto perpetuals

| # | Strategy | Origin | Needs | Lab | Placebo | Real |
|--:|---|---|---|--:|--:|--:|
| 92 | [Funding carry across coins](strategies/crypto.md#s092) | adapted | `crypto` | 0.64 | 0.00 |  |
| 93 | [Bitcoin trend](strategies/crypto.md#s093) | adapted | `btc` | 0.22 | -0.09 |  |
| 94 | [Cross-sectional coin momentum](strategies/crypto.md#s094) | adapted | `crypto` | 1.43 | -0.03 |  |
| 95 | [ETH/BTC ratio reversion](strategies/crypto.md#s095) | classic | `btc_eth` | 1.73 | -0.01 |  |
| 96 | [Liquidation bounce](strategies/crypto.md#s096) | original | `crypto` | 2.42 | 0.03 |  |
| 97 | [Trend that refuses crowded funding](strategies/crypto.md#s097) | original | `crypto` | 1.10 | -0.00 |  |

## Statistical learning

| # | Strategy | Origin | Needs | Lab | Placebo | Real |
|--:|---|---|---|--:|--:|--:|
| 98 | [Ridge regression on ranked signals](strategies/learning.md#s098) | adapted | `stocks` | 0.60 | -0.07 |  |
| 99 | [Online expert weighting](strategies/learning.md#s099) | adapted | `multi_asset` | 0.94 | -0.07 | 0.15 |
| 100 | [Hidden Markov market regimes](strategies/learning.md#s100) | adapted | `spy_ief` | 0.06 ✗ | -0.08 | 0.46 |
| 101 | [The committee](strategies/learning.md#s101) | original | `core` | 0.81 | 0.07 | 0.39 |

✗ did not pass the lab. The reasons are in the [results](results.md#what-did-not-pass).
