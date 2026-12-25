# Trend following

[All strategies](../CATALOG.md) · [How to read the numbers](../methodology.md)

<a id="s001"></a>

## 001 Volatility-scaled time-series momentum

**Why it might work.** Assets that rose over the past year tend to keep rising for months, because investors react slowly to news and then chase it. Trading each asset on its own trend also pays in long crises.

**Rules.** Long when the 12-month return is positive, short when negative. Size every asset to the same volatility and the book to 10%. Rebalance monthly.

**How it fails.** Sharp reversals (March 2009, late 2018) and long sideways markets, where every signal is late.

| | |
|---|---|
| Code | [`vol_scaled_tsmom`](../../src/quant101/strategies/trend/s001_vol_scaled_tsmom.py) |
| Universe | `multi_asset`: SPY IWM EFA EEM VNQ IEF TLT LQD HYG TIP GLD SLV and 4 more |
| Defaults | `lookback=252`, `target=0.1` |
| Neighbours tested | `lookback` 126, 189, 315, `target` 0.05, 0.15 |
| Origin | Well-known idea, own implementation. Moskowitz, Ooi & Pedersen (2012), Time Series Momentum |
| Claimed effect | `trend`: Expected returns wander slowly, so past returns predict future returns |
| Lab, effect planted | Sharpe 1.15 after costs |
| Lab, placebo | Sharpe -0.03 (t = -0.6) |
| Lab verdict | pass, lift t = 12.8 |
| Six-ETF check, 2000 to 2026 | grade B, 5 of 7 gates, Sharpe 0.31 (0.05 to 0.59), max drawdown -38% |

<a id="s002"></a>

## 002 Four-horizon trend vote

**Why it might work.** No one knows the right trend speed in advance. Averaging several horizons removes that bet and turns the binary signal into a graded one, which cuts turnover and timing luck.

**Rules.** Average the sign of the 1, 3, 6 and 12-month returns. Position is proportional to the vote, equal risk per asset, 10% book volatility. Rebalance weekly.

**How it fails.** When all horizons agree just before a reversal, the position is at its largest at the worst time.

| | |
|---|---|
| Code | [`multi_horizon_vote`](../../src/quant101/strategies/trend/s002_multi_horizon_vote.py) |
| Universe | `multi_asset`: SPY IWM EFA EEM VNQ IEF TLT LQD HYG TIP GLD SLV and 4 more |
| Defaults | `base=21`, `steps=4` |
| Neighbours tested | `base` 15, 28, `steps` 3, 5 |
| Origin | Well-known idea, own implementation. Hurst, Ooi & Pedersen (2017), A Century of Evidence on Trend-Following Investing |
| Claimed effect | `trend`: Expected returns wander slowly, so past returns predict future returns |
| Lab, effect planted | Sharpe 1.33 after costs |
| Lab, placebo | Sharpe 0.01 (t = 0.1) |
| Lab verdict | pass, lift t = 16.8 |
| Six-ETF check, 2000 to 2026 | grade B, 5 of 7 gates, Sharpe 0.29 (0.03 to 0.55), max drawdown -13% |

<a id="s003"></a>

## 003 EWMA crossover ladder

**Why it might work.** A crossover measures how far price has moved from its own slow average. Measured in units of volatility and passed through a response that fades at extremes, it is a trend signal that takes profit when a move is overextended.

**Rules.** For three speed pairs, (fast EWMA - slow EWMA) / price volatility, normalised by its one-year standard deviation, then x*exp(-x*x/4). Average the three, equal risk, weekly.

**How it fails.** Fades exactly the parabolic moves that a pure trend follower lives for.

| | |
|---|---|
| Code | [`ewma_crossover_ladder`](../../src/quant101/strategies/trend/s003_ewma_crossover_ladder.py) |
| Universe | `multi_asset`: SPY IWM EFA EEM VNQ IEF TLT LQD HYG TIP GLD SLV and 4 more |
| Defaults | `fast=8`, `ratio=3` |
| Neighbours tested | `fast` 6, 12, `ratio` 2.5, 4 |
| Origin | Published idea, changed as described in the rules. Baz et al. (2015), Dissecting Investment Strategies in the Cross Section and Time Series |
| Claimed effect | `trend`: Expected returns wander slowly, so past returns predict future returns |
| Lab, effect planted | Sharpe 1.27 after costs |
| Lab, placebo | Sharpe 0.03 (t = 0.5) |
| Lab verdict | pass, lift t = 11.7 |
| Six-ETF check, 1999 to 2026 | grade B, 5 of 7 gates, Sharpe 0.38 (0.09 to 0.63), max drawdown -10% |

<a id="s004"></a>

## 004 Donchian channel ensemble

**Why it might work.** A new high means every holder of the last N days is in profit and nobody is waiting to sell at break-even. Using several channel lengths avoids depending on one lucky N.

**Rules.** For each channel, go long on a close at the N-day high and short at the N-day low. Leave when price closes beyond the midpoint of the channel. Average the channels, equal risk.

**How it fails.** False breakouts in ranges. Losses are small and frequent, gains rare and large.

| | |
|---|---|
| Code | [`donchian_ensemble`](../../src/quant101/strategies/trend/s004_donchian_ensemble.py) |
| Universe | `multi_asset`: SPY IWM EFA EEM VNQ IEF TLT LQD HYG TIP GLD SLV and 4 more |
| Defaults | `scale=1.0` |
| Neighbours tested | `scale` 0.75, 1.5 |
| Origin | Published idea, changed as described in the rules. Donchian channel rule; ensemble as in Zarattini, Pagani & Barbon (2025) |
| Claimed effect | `trend`: Expected returns wander slowly, so past returns predict future returns |
| Lab, effect planted | Sharpe 1.39 after costs |
| Lab, placebo | Sharpe 0.12 (t = 2.3) |
| Lab verdict | pass, lift t = 14.0 |
| Six-ETF check, 1999 to 2026 | grade C, 4 of 7 gates, Sharpe 0.19 (-0.08 to 0.43), max drawdown -15% |

<a id="s005"></a>

## 005 Trend weighted by path efficiency

**Why it might work.** The same 6-month gain can come from a straight line or from noise. Straight paths point to steady order flow, noisy paths to luck. Efficiency separates the two.

**Rules.** Efficiency = |net move| / sum of |daily moves| over 126 days. Position = sign of the move times efficiency relative to what a random walk would show, capped at 1. Weekly.

**How it fails.** Smooth trends attract crowds. When they end, they gap.

| | |
|---|---|
| Code | [`efficiency_trend`](../../src/quant101/strategies/trend/s005_efficiency_trend.py) |
| Universe | `multi_asset`: SPY IWM EFA EEM VNQ IEF TLT LQD HYG TIP GLD SLV and 4 more |
| Defaults | `n=126`, `full=2.0` |
| Neighbours tested | `n` 63, 189, `full` 1.5, 2.5 |
| Origin | Published idea, changed as described in the rules. Kaufman (1995) efficiency ratio, here as position size and scaled by the random-walk level |
| Claimed effect | `trend`: Expected returns wander slowly, so past returns predict future returns |
| Lab, effect planted | Sharpe 1.45 after costs |
| Lab, placebo | Sharpe -0.03 (t = -0.4) |
| Lab verdict | pass, lift t = 18.5 |
| Six-ETF check, 1999 to 2026 | grade C, 4 of 7 gates, Sharpe 0.12 (-0.13 to 0.40), max drawdown -14% |

<a id="s006"></a>

## 006 Ten-month moving-average allocation

**Why it might work.** Large losses cluster below the long-run average, because volatility and forced selling do. Stepping aside does not raise returns much, but it removes most of the deep drawdowns.

**Rules.** Hold each asset at equal weight while its close is above its 210-day average, otherwise hold cash for that slice. Check monthly.

**How it fails.** Fast V-shaped recoveries. It sells low, buys back higher and lags in every strong bull market.

| | |
|---|---|
| Code | [`ten_month_filter`](../../src/quant101/strategies/trend/s006_ten_month_filter.py) |
| Universe | `core`: SPY EFA EEM VNQ IEF TLT LQD TIP GLD DBC |
| Defaults | `n=210` |
| Neighbours tested | `n` 126, 168, 252 |
| Origin | Well-known idea, own implementation. Faber (2007), A Quantitative Approach to Tactical Asset Allocation |
| Claimed effect | `trend`: Expected returns wander slowly, so past returns predict future returns |
| Lab, effect planted | Sharpe 0.55 after costs |
| Lab, placebo | Sharpe -0.03 (t = -0.5) |
| Lab verdict | pass, lift t = 6.1 |
| Six-ETF check, 1999 to 2026 | grade B, 6 of 7 gates, Sharpe 0.47 (0.21 to 0.72), max drawdown -17% |

<a id="s007"></a>

## 007 Market timer with a dead zone

**Why it might work.** Most of the cost of a moving-average timer comes from crossing back and forth around the line. A dead zone scaled to current volatility ignores crossings that are just noise.

**Rules.** Own the market after a close above the 200-day average plus half a monthly standard deviation. Move to cash after a close the same distance below it. In between, keep the current position.

**How it fails.** A slow grind around the average. Exits come later than with the plain rule.

| | |
|---|---|
| Code | [`hysteresis_market_timer`](../../src/quant101/strategies/trend/s007_hysteresis_market_timer.py) |
| Universe | `spy`: SPY |
| Defaults | `n=200`, `width=0.5` |
| Neighbours tested | `n` 120, 250, `width` 0.25, 1.0 |
| Origin | Published idea, changed as described in the rules. Moving-average timing with a volatility-scaled band |
| Claimed effect | `trend`: Expected returns wander slowly, so past returns predict future returns |
| Lab, effect planted | Sharpe 0.52 after costs |
| Lab, placebo | Sharpe -0.02 (t = -0.3) |
| Lab verdict | pass, lift t = 5.8 |
| Six-ETF check, 1999 to 2026 | grade B, 6 of 7 gates, Sharpe 0.55 (0.27 to 0.84), max drawdown -21% |

<a id="s008"></a>

## 008 Regression-slope trend with a significance filter

**Why it might work.** A trend that explains most of the price path is different from a start and end point that happen to be far apart. The t-statistic of the slope measures that in one number.

**Rules.** Regress log price on time over 120 days. Position = clip(t / 40, -1, 1), zero when |t| < 10. Residuals are autocorrelated, so t is a score here, not a p-value. Weekly.

**How it fails.** Regime changes: the regression still sees the old trend for weeks.

| | |
|---|---|
| Code | [`slope_significance`](../../src/quant101/strategies/trend/s008_slope_significance.py) |
| Universe | `multi_asset`: SPY IWM EFA EEM VNQ IEF TLT LQD HYG TIP GLD SLV and 4 more |
| Defaults | `n=120`, `floor=10` |
| Neighbours tested | `n` 90, 180, `floor` 5, 15 |
| Origin | Published idea, changed as described in the rules. Linear-regression trend signals; thresholds chosen for overlapping daily prices |
| Claimed effect | `trend`: Expected returns wander slowly, so past returns predict future returns |
| Lab, effect planted | Sharpe 1.33 after costs |
| Lab, placebo | Sharpe -0.11 (t = -1.5) |
| Lab verdict | pass, lift t = 14.0 |
| Six-ETF check, 1999 to 2026 | grade C, 4 of 7 gates, Sharpe 0.23 (-0.03 to 0.54), max drawdown -12% |

<a id="s009"></a>

## 009 Breakout with a chandelier stop

**Why it might work.** Entries matter less than exits. A stop that trails the highest close by a multiple of the average range lets winners run for as long as they behave and gets out when they stop behaving.

**Rules.** Long at a 100-day high, short at a 100-day low. Leave when price retraces 4 average true ranges from its best close since entry. Equal risk per position.

**How it fails.** Volatility shocks widen the stop just when it is needed. Overnight gaps jump over it.

| | |
|---|---|
| Code | [`chandelier_breakout`](../../src/quant101/strategies/trend/s009_chandelier_breakout.py) |
| Universe | `multi_asset`: SPY IWM EFA EEM VNQ IEF TLT LQD HYG TIP GLD SLV and 4 more |
| Defaults | `n=100`, `mult=4.0` |
| Neighbours tested | `n` 60, 150, `mult` 3.0, 5.0 |
| Origin | Published idea, changed as described in the rules. Chandelier exit (C. LeBeau) on a channel breakout, both directions |
| Claimed effect | `trend`: Expected returns wander slowly, so past returns predict future returns |
| Lab, effect planted | Sharpe 1.33 after costs |
| Lab, placebo | Sharpe -0.09 (t = -1.7) |
| Lab verdict | pass, lift t = 19.2 |
| Six-ETF check, 1999 to 2026 | grade C, 4 of 7 gates, Sharpe 0.19 (-0.08 to 0.47), max drawdown -18% |

<a id="s010"></a>

## 010 Drawdown ladder

**Why it might work.** Distance from the peak is a trend signal that every investor watches and that forces some of them to act. Cutting in steps converts one timing decision into several small ones.

**Rules.** Start fully invested at equal weight. Measure each asset's drawdown from its one-year high in units of its own monthly volatility. Scale out linearly between 1 and 3 units, back in on the same scale. Weekly.

**How it fails.** Quick dips that recover: each one costs a round trip.

| | |
|---|---|
| Code | [`drawdown_ladder`](../../src/quant101/strategies/trend/s010_drawdown_ladder.py) |
| Universe | `core`: SPY EFA EEM VNQ IEF TLT LQD TIP GLD DBC |
| Defaults | `near=1.0`, `far=3.0` |
| Neighbours tested | `near` 0.5, 1.5, `far` 2.5, 4.0 |
| Origin | Designed for this repository.  |
| Claimed effect | `trend`: Expected returns wander slowly, so past returns predict future returns |
| Lab, effect planted | Sharpe 0.53 after costs |
| Lab, placebo | Sharpe -0.13 (t = -2.1) |
| Lab verdict | pass, lift t = 9.2 |
| Six-ETF check, 1999 to 2026 | grade B, 5 of 7 gates, Sharpe 0.29 (0.02 to 0.57), max drawdown -30% |

<a id="s011"></a>

## 011 Local-linear-trend Kalman filter

**Why it might work.** Moving averages have a fixed lag. A state-space model estimates level and slope together and updates more when price is informative relative to noise.

**Rules.** Filter each log price with a level-plus-slope model whose noise ratio is fixed. Position = filtered slope over its own standard error, capped. Equal risk, weekly.

**How it fails.** The noise ratio is a trend-speed choice in disguise. A wrong one is just a wrong moving average.

| | |
|---|---|
| Code | [`kalman_slope`](../../src/quant101/strategies/trend/s011_kalman_slope.py) |
| Universe | `multi_asset`: SPY IWM EFA EEM VNQ IEF TLT LQD HYG TIP GLD SLV and 4 more |
| Defaults | `q=0.0001`, `full=1.0` |
| Neighbours tested | `q` 3e-05, 0.0003, `full` 0.75, 1.5 |
| Origin | Published idea, changed as described in the rules. Harvey (1989), Forecasting, Structural Time Series Models and the Kalman Filter |
| Claimed effect | `trend`: Expected returns wander slowly, so past returns predict future returns |
| Lab, effect planted | Sharpe 1.35 after costs |
| Lab, placebo | Sharpe -0.05 (t = -1.0) |
| Lab verdict | pass, lift t = 25.8 |
| Six-ETF check, 1999 to 2026 | grade C, 4 of 7 gates, Sharpe 0.22 (-0.06 to 0.48), max drawdown -12% |

<a id="s012"></a>

## 012 Trend confirmed by acceleration

**Why it might work.** Trends are born with rising momentum and die with fading momentum. Asking the 3-month pace to be at least the 12-month pace skips the last part of old trends.

**Rules.** Take the sign of the 12-month return. Full size when the last 3 months ran at the same sign and a faster pace, half size when only the sign agrees, flat when it does not. Weekly.

**How it fails.** Skips slow and steady trends that never accelerate.

| | |
|---|---|
| Code | [`trend_with_acceleration`](../../src/quant101/strategies/trend/s012_trend_with_acceleration.py) |
| Universe | `multi_asset`: SPY IWM EFA EEM VNQ IEF TLT LQD HYG TIP GLD SLV and 4 more |
| Defaults | `slow=252`, `fast=63` |
| Neighbours tested | `slow` 189, 315, `fast` 42, 84 |
| Origin | Published idea, changed as described in the rules. Trend-acceleration idea, e.g. Chen & Yu (2013), with volatility-neutral grading |
| Claimed effect | `trend`: Expected returns wander slowly, so past returns predict future returns |
| Lab, effect planted | Sharpe 1.41 after costs |
| Lab, placebo | Sharpe 0.02 (t = 0.3) |
| Lab verdict | pass, lift t = 17.8 |
| Six-ETF check, 2000 to 2026 | grade B, 6 of 7 gates, Sharpe 0.39 (0.11 to 0.63), max drawdown -14% |

<a id="s013"></a>

## 013 Trend on a volatility clock

**Why it might work.** Information arrives in bursts. A 6-month window holds little news in quiet markets and years of it in a crisis. Counting time in units of variance makes the trend window adapt to it.

**Rules.** Speed up the lookback when volatility is above its two-year median and slow it down when it is below, by blending a 60-day and a 240-day signal. Equal risk, weekly.

**How it fails.** Volatility spikes without news flow, such as the 2010 flash crash, speed it up for nothing.

| | |
|---|---|
| Code | [`volatility_clocked_trend`](../../src/quant101/strategies/trend/s013_volatility_clocked_trend.py) |
| Universe | `multi_asset`: SPY IWM EFA EEM VNQ IEF TLT LQD HYG TIP GLD SLV and 4 more |
| Defaults | `fast=60`, `slow=240` |
| Neighbours tested | `fast` 40, 90, `slow` 180, 300 |
| Origin | Designed for this repository.  |
| Claimed effect | `trend`: Expected returns wander slowly, so past returns predict future returns |
| Lab, effect planted | Sharpe 1.27 after costs |
| Lab, placebo | Sharpe -0.01 (t = -0.1) |
| Lab verdict | pass, lift t = 14.1 |
| Six-ETF check, 2000 to 2026 | grade C, 4 of 7 gates, Sharpe 0.18 (-0.11 to 0.46), max drawdown -16% |

<a id="s014"></a>

## 014 Trend gated by cross-asset agreement

**Why it might work.** Trend following earns most when many markets move on one macro theme. If assets trend but their trends are weak and scattered, the signals are mostly noise.

**Rules.** Compute the four-horizon vote per asset. Scale the whole book by the average absolute vote across assets, ranked against its own last three years. Weekly.

**How it fails.** Agreement also means concentration. When the theme ends, everything reverses together.

| | |
|---|---|
| Code | [`consensus_gated_trend`](../../src/quant101/strategies/trend/s014_consensus_gated_trend.py) |
| Universe | `multi_asset`: SPY IWM EFA EEM VNQ IEF TLT LQD HYG TIP GLD SLV and 4 more |
| Defaults | `window=756`, `floor=0.25` |
| Neighbours tested | `window` 504, 1000, `floor` 0.0, 0.5 |
| Origin | Designed for this repository.  |
| Claimed effect | `trend`: Expected returns wander slowly, so past returns predict future returns |
| Lab, effect planted | Sharpe 1.30 after costs |
| Lab, placebo | Sharpe -0.03 (t = -0.6) |
| Lab verdict | pass, lift t = 14.3 |
| Six-ETF check, 2001 to 2026 | grade C, 4 of 7 gates, Sharpe 0.20 (-0.06 to 0.47), max drawdown -12% |
