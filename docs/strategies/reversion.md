# Mean reversion

[All strategies](../CATALOG.md) · [How to read the numbers](../methodology.md)

<a id="s027"></a>

## 027 Two-day RSI pullback

**Why it might work.** Two or three days of selling in an uptrend are usually liquidity demand, not news. Whoever provides the liquidity gets paid when it ends.

**Rules.** Index above its 200-day average and RSI(2) below 10: buy at the next open. Sell when RSI(2) closes above 65. Equal slice per index.

**How it fails.** The first leg of a bear market looks like a pullback. There is no stop.

| | |
|---|---|
| Code | [`rsi2_pullback`](../../src/quant101/strategies/reversion/s027_rsi2_pullback.py) |
| Universe | `index`: SPY QQQ IWM DIA |
| Defaults | `low=10`, `high=65`, `trend=200` |
| Neighbours tested | `low` 5, 15, `high` 50, 80, `trend` 150, 250 |
| Origin | Well-known idea, own implementation. Connors & Alvarez (2009), Short Term Trading Strategies That Work |
| Claimed effect | `reversal`: Part of every price move is temporary and fades within days |
| Lab, effect planted | Sharpe 0.63 after costs |
| Lab, placebo | Sharpe 0.03 (t = 0.4) |
| Lab verdict | pass, lift t = 13.1 |

<a id="s028"></a>

## 028 Weekly cross-sectional reversal

**Why it might work.** Losers of the past week were often sold by someone who had to. Buying them and selling the week's winners is paid market making.

**Rules.** Every week, long the fifth of stocks with the worst 5-day return, short the fifth with the best. Equal weight.

**How it fails.** Costs. Turnover is enormous and the gross edge per trade is only a few basis points in large caps.

| | |
|---|---|
| Code | [`weekly_reversal`](../../src/quant101/strategies/reversion/s028_weekly_reversal.py) |
| Universe | `stocks`: AAPL MSFT INTC CSCO IBM ORCL QCOM TXN HPQ AMAT ADBE XRX and 72 more |
| Defaults | `n=5`, `frac=0.2` |
| Neighbours tested | `n` 3, 10, `frac` 0.1, 0.3 |
| Origin | Well-known idea, own implementation. Lehmann (1990); Jegadeesh (1990), Evidence of Predictable Behavior of Security Returns |
| Claimed effect | `reversal`: Part of every price move is temporary and fades within days |
| Lab, effect planted | Sharpe 0.11 after costs |
| Lab, placebo | Sharpe -0.04 (t = -0.5) |
| Lab verdict | pass, lift t = 35.4 |

<a id="s029"></a>

## 029 Sector-neutral residual reversal

**Why it might work.** Plain reversal is contaminated by industry moves, which continue instead of reversing. Measured against its own peers and in units of its own noise, a move is far more likely to be temporary.

**Rules.** Residual = return minus average of the peers (known sector, or the whole list). Score = -5-day residual / its volatility. Long the best fifth, short the worst. Every week.

**How it fails.** Real company news. It buys every profit warning.

| | |
|---|---|
| Code | [`residual_reversal`](../../src/quant101/strategies/reversion/s029_residual_reversal.py) |
| Universe | `stocks`: AAPL MSFT INTC CSCO IBM ORCL QCOM TXN HPQ AMAT ADBE XRX and 72 more |
| Defaults | `n=5`, `frac=0.2` |
| Neighbours tested | `n` 3, 8, `frac` 0.1, 0.3 |
| Origin | Published idea, changed as described in the rules. Da, Liu & Schaumburg (2014), A Closer Look at the Short-Term Return Reversal |
| Claimed effect | `reversal`: Part of every price move is temporary and fades within days |
| Lab, effect planted | Sharpe 0.08 after costs |
| Lab, placebo | Sharpe 0.04 (t = 0.7) |
| Lab verdict | pass, lift t = 31.8 |

<a id="s030"></a>

## 030 Bollinger band re-entry

**Why it might work.** Buying a falling market below the lower band catches falling knives. Waiting for the close back inside means that the selling has paused.

**Rules.** After a close below the 20-day mean minus 2 standard deviations, buy when price closes back inside. Leave at the mean, or after 10 sessions. Equal slice per index.

**How it fails.** Slow declines that ride the band: each re-entry fails.

| | |
|---|---|
| Code | [`band_reentry`](../../src/quant101/strategies/reversion/s030_band_reentry.py) |
| Universe | `index`: SPY QQQ IWM DIA |
| Defaults | `n=20`, `width=1.75`, `hold=10` |
| Neighbours tested | `width` 1.5, 2.25, `hold` 5, 15 |
| Origin | Published idea, changed as described in the rules. Bollinger bands, with re-entry trigger and time stop |
| Claimed effect | `reversal`: Part of every price move is temporary and fades within days |
| Lab, effect planted | Sharpe 0.63 after costs |
| Lab, placebo | Sharpe -0.05 (t = -0.7) |
| Lab verdict | pass, lift t = 17.7 |

<a id="s031"></a>

## 031 Internal bar strength

**Why it might work.** A close near the low of the day shows sellers who had to finish before the bell. Their pressure is gone the next morning.

**Rules.** Bar strength = (close - low) / (high - low), averaged over two days. Below 0.2 buy, above 0.7 sell. Equal slice per index.

**How it fails.** Trending sell-offs, where every close is near the low for weeks.

| | |
|---|---|
| Code | [`closing_strength`](../../src/quant101/strategies/reversion/s031_closing_strength.py) |
| Universe | `index`: SPY QQQ IWM DIA |
| Defaults | `low=0.2`, `high=0.7` |
| Neighbours tested | `low` 0.15, 0.3, `high` 0.6, 0.8 |
| Origin | Published idea, changed as described in the rules. Internal bar strength, a practitioner indicator; two-day average |
| Claimed effect | `reversal`: Part of every price move is temporary and fades within days |
| Lab, effect planted | Sharpe 0.79 after costs |
| Lab, placebo | Sharpe -0.00 (t = -0.0) |
| Lab verdict | pass, lift t = 21.4 |

<a id="s032"></a>

## 032 Losing-streak bounce

**Why it might work.** After several down days in a row, sellers with a price target are done and those who fear further losses have already acted.

**Rules.** Buy after three lower closes in a row when the total fall exceeds one daily standard deviation times 1.5. Sell on the first higher close. Equal slice per index.

**How it fails.** Crashes begin with losing streaks.

| | |
|---|---|
| Code | [`losing_streak`](../../src/quant101/strategies/reversion/s032_losing_streak.py) |
| Universe | `index`: SPY QQQ IWM DIA |
| Defaults | `days=3`, `size=1.5` |
| Neighbours tested | `days` 2, 4, `size` 1.0, 2.0 |
| Origin | Published idea, changed as described in the rules. Run-length reversal; the size condition is ours |
| Claimed effect | `reversal`: Part of every price move is temporary and fades within days |
| Lab, effect planted | Sharpe 0.88 after costs |
| Lab, placebo | Sharpe 0.02 (t = 0.3) |
| Lab verdict | pass, lift t = 16.7 |

<a id="s033"></a>

## 033 Overnight-intraday tug of war

**Why it might work.** Some stocks are bought overnight by one group and sold intraday by another. When the gap between the two becomes extreme over a week, the losing side has overpaid for speed and price drifts back.

**Rules.** Score = 5-day overnight return minus 5-day intraday return. Go against the sum of both, but weight it by the size of the disagreement. Long-short fifths, weekly.

**How it fails.** Steady institutional accumulation during the day, which does not reverse.

| | |
|---|---|
| Code | [`tug_of_war`](../../src/quant101/strategies/reversion/s033_tug_of_war.py) |
| Universe | `stocks`: AAPL MSFT INTC CSCO IBM ORCL QCOM TXN HPQ AMAT ADBE XRX and 72 more |
| Defaults | `n=5`, `frac=0.2` |
| Neighbours tested | `n` 3, 10, `frac` 0.1, 0.3 |
| Origin | Published idea, changed as described in the rules. Inspired by Lou, Polk & Skouras (2019), A Tug of War |
| Claimed effect | `reversal`: Part of every price move is temporary and fades within days |
| Lab, effect planted | Sharpe 0.08 after costs |
| Lab, placebo | Sharpe 0.06 (t = 1.0) |
| Lab verdict | pass, lift t = 39.0 |

<a id="s034"></a>

## 034 Sector snapback

**Why it might work.** A sector that falls hard against the market within two weeks is usually hit by fund flows. Flows end faster than fundamentals change.

**Rules.** Compute each sector's 10-day return in excess of the average, as a z-score of its own history. Buy sectors below -1.5, short those above +1.5, leave when they cross 0.25. Equal risk.

**How it fails.** Real sector news such as the 2014 oil collapse, where the z-score stays extreme for months.

| | |
|---|---|
| Code | [`sector_snapback`](../../src/quant101/strategies/reversion/s034_sector_snapback.py) |
| Universe | `sectors`: XLK XLF XLV XLE XLI XLY XLP XLU XLB |
| Defaults | `n=10`, `enter=1.5` |
| Neighbours tested | `n` 5, 15, `enter` 1.25, 2.0 |
| Origin | Designed for this repository.  |
| Claimed effect | `reversal`: Part of every price move is temporary and fades within days |
| Lab, effect planted | Sharpe 2.18 after costs |
| Lab, placebo | Sharpe -0.04 (t = -0.5) |
| Lab verdict | pass, lift t = 29.9 |

<a id="s035"></a>

## 035 Reversal on normal volume

**Why it might work.** A price move on huge volume carries information and tends to continue. The same move on ordinary volume is noise that tends to revert.

**Rules.** Take the weekly reversal score and multiply it by one minus the percentile of this week's volume against its own past year. Long-short fifths, weekly.

**How it fails.** Index and month-end flows raise volume without information and switch the filter off.

| | |
|---|---|
| Code | [`volume_aware_reversal`](../../src/quant101/strategies/reversion/s035_volume_aware_reversal.py) |
| Universe | `stocks`: AAPL MSFT INTC CSCO IBM ORCL QCOM TXN HPQ AMAT ADBE XRX and 72 more |
| Defaults | `n=5`, `frac=0.2` |
| Neighbours tested | `n` 3, 10, `frac` 0.1, 0.3 |
| Origin | Published idea, changed as described in the rules. Volume conditioning as in Campbell, Grossman & Wang (1993), sign chosen for news-driven volume |
| Claimed effect | `reversal`: Part of every price move is temporary and fades within days |
| Lab, effect planted | Sharpe 0.08 after costs |
| Lab, placebo | Sharpe 0.04 (t = 1.0) |
| Lab verdict | pass, lift t = 31.4 |

<a id="s036"></a>

## 036 Lottery-stock fade

**Why it might work.** Investors overpay for stocks that recently had one spectacular day, as for a lottery ticket. The premium leaks out over the next month.

**Rules.** Score = average of the five largest daily returns of the past quarter. Long the lowest fifth, short the highest, dollar-neutral. Monthly.

**How it fails.** Speculative manias, when lottery stocks keep winning (early 2021).

| | |
|---|---|
| Code | [`lottery_fade`](../../src/quant101/strategies/reversion/s036_lottery_fade.py) |
| Universe | `stocks`: AAPL MSFT INTC CSCO IBM ORCL QCOM TXN HPQ AMAT ADBE XRX and 72 more |
| Defaults | `n=63`, `k=5`, `frac=0.2` |
| Neighbours tested | `n` 21, 126, `k` 3, 10 |
| Origin | Published idea, changed as described in the rules. Bali, Cakici & Whitelaw (2011), Maxing Out; quarterly window |
| Claimed effect | `low_risk`: High-beta assets earn less than their beta deserves |
| Lab, effect planted | Sharpe 0.49 after costs |
| Lab, placebo | Sharpe 0.04 (t = 0.5) |
| Lab verdict | pass, lift t = 39.9 |

<a id="s037"></a>

## 037 Volatility-normalised shock absorber

**Why it might work.** Moves of several standard deviations trigger stops, margin calls and rebalancing in every asset class. Those trades are not price-sensitive, so price overshoots.

**Rules.** When an asset moves more than 2 of its own standard deviations in 3 days, take the other side at equal risk and hold for 5 sessions.

**How it fails.** The start of a genuine repricing: February 2020 or October 2008.

| | |
|---|---|
| Code | [`shock_absorber`](../../src/quant101/strategies/reversion/s037_shock_absorber.py) |
| Universe | `multi_asset`: SPY IWM EFA EEM VNQ IEF TLT LQD HYG TIP GLD SLV and 4 more |
| Defaults | `size=2.0`, `hold=5`, `n=3` |
| Neighbours tested | `size` 1.5, 2.5, `hold` 3, 8 |
| Origin | Designed for this repository.  |
| Claimed effect | `reversal`: Part of every price move is temporary and fades within days |
| Lab, effect planted | Sharpe 1.02 after costs |
| Lab, placebo | Sharpe 0.05 (t = 0.8) |
| Lab verdict | pass, lift t = 25.8 |
| Six-ETF check, 1999 to 2026 | grade C, 1 of 7 gates, Sharpe 0.01 (-0.24 to 0.28), max drawdown -12% |

<a id="s038"></a>

## 038 Long-horizon country reversal

**Why it might work.** Years of outperformance pull in money until valuations are stretched. Over three to five years, country winners and losers trade places.

**Rules.** Score = -(return from 48 months to 12 months ago). Long the top quarter, short the bottom quarter. Rebalance quarterly.

**How it fails.** Structural winners. Being short the US for the decade after 2010 was expensive.

| | |
|---|---|
| Code | [`long_horizon_reversal`](../../src/quant101/strategies/reversion/s038_long_horizon_reversal.py) |
| Universe | `countries`: EWJ EWG EWU EWC EWA EWH EWS EWZ EWY EWT EWW EWP and 8 more |
| Defaults | `far=1008`, `near=252`, `frac=0.25` |
| Neighbours tested | `far` 756, 1260, `frac` 0.15, 0.35 |
| Origin | Published idea, changed as described in the rules. De Bondt & Thaler (1985); Richards (1997) for countries |
| Claimed effect | `slow_reversal`: Prices overshoot value and come back over years |
| Lab, effect planted | Sharpe 0.61 after costs |
| Lab, placebo | Sharpe 0.10 (t = 1.2) |
| Lab verdict | pass, lift t = 10.9 |
