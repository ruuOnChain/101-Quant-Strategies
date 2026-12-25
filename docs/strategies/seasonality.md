# Calendar and seasonality

[All strategies](../CATALOG.md) · [How to read the numbers](../methodology.md)

<a id="s074"></a>

## 074 Turn of the month

**Why it might work.** Salaries, pension contributions and fund inflows arrive around month-end and are invested within days.

**Rules.** Hold the index on the last session of the month and the first three of the next one. Cash otherwise.

**How it fails.** A bear market does not stop for the calendar. The effect has weakened since it became famous.

| | |
|---|---|
| Code | [`turn_of_month`](../../src/quant101/strategies/seasonality/s074_turn_of_month.py) |
| Universe | `spy`: SPY |
| Defaults | `before=1`, `after=3` |
| Neighbours tested | `before` 2, 4, `after` 2, 4 |
| Origin | Well-known idea, own implementation. Lakonishok & Smidt (1988); McConnell & Xu (2008) |
| Claimed effect | `turn_of_month`: Stocks rise around the turn of the month |
| Lab, effect planted | Sharpe 1.43 after costs |
| Lab, placebo | Sharpe 0.08 (t = 1.4) |
| Lab verdict | pass, lift t = 11807.0 |
| Six-ETF check, 1999 to 2026 | grade B, 5 of 7 gates, Sharpe 0.38 (0.08 to 0.68), max drawdown -18% |

<a id="s075"></a>

## 075 Winter equities, summer bonds

**Why it might work.** Stock returns have been higher from November to April in most countries and centuries. Holidays, risk appetite and flows are the usual explanations, none is proven.

**Rules.** Stocks from November through April, 7-10 year Treasuries from May through October.

**How it fails.** One bet per year means luck dominates. Many summers were excellent.

| | |
|---|---|
| Code | [`winter_months`](../../src/quant101/strategies/seasonality/s075_winter_months.py) |
| Universe | `spy_ief`: SPY IEF |
| Defaults | `first=11`, `last=4` |
| Neighbours tested | `first` 10, 12, `last` 3, 5 |
| Origin | Well-known idea, own implementation. Bouman & Jacobsen (2002), The Halloween Indicator |
| Claimed effect | `winter`: Stocks earn their premium between November and April |
| Lab, effect planted | Sharpe 0.79 after costs |
| Lab, placebo | Sharpe -0.02 (t = -0.3) |
| Lab verdict | pass, lift t = 503.9 |
| Six-ETF check, 1999 to 2026 | grade B, 5 of 7 gates, Sharpe 0.42 (0.17 to 0.71), max drawdown -36% |

<a id="s076"></a>

## 076 Pre-holiday session

**Why it might work.** Short sellers and market makers reduce risk before a market holiday. Their covering lifts prices on light volume.

**Rules.** Hold the index only on the session before a scheduled exchange holiday.

**How it fails.** About nine trades a year. The total return is small even when the effect is real.

| | |
|---|---|
| Code | [`pre_holiday`](../../src/quant101/strategies/seasonality/s076_pre_holiday.py) |
| Universe | `spy`: SPY |
| Defaults | `days=1` |
| Neighbours tested | `days` 2, 3 |
| Origin | Well-known idea, own implementation. Ariel (1990), High Stock Returns before Holidays |
| Claimed effect | `pre_holiday`: Stocks rise on the session before a market holiday |
| Lab, effect planted | Sharpe 1.22 after costs |
| Lab, placebo | Sharpe -0.04 (t = -0.6) |
| Lab verdict | pass, lift t = 4584.3 |
| Six-ETF check, 1999 to 2026 | grade B, 5 of 7 gates, Sharpe 0.36 (0.08 to 0.64), max drawdown -6% |

<a id="s077"></a>

## 077 Overnight hold

**Why it might work.** Most of the historical equity premium was earned while the exchange was closed. Holding overnight carries gap risk that day traders refuse to take.

**Rules.** Buy at the close, sell at the next open, but only when the index closed above its 200-day average.

**How it fails.** Costs. Two trades a day need an edge of several basis points each night. Most accounts cannot get that.

| | |
|---|---|
| Code | [`overnight_hold`](../../src/quant101/strategies/seasonality/s077_overnight_hold.py) |
| Universe | `spy`: SPY |
| Defaults | `trend=200` |
| Neighbours tested | `trend` 100, 250 |
| Origin | Published idea, changed as described in the rules. Cooper, Cliff & Gulen (2008), Return Differences between Trading and Non-Trading Hours |
| Claimed effect | `overnight`: The return is earned between the close and the next open |
| Lab, effect planted | Sharpe 1.48 after costs |
| Lab, placebo | Sharpe 0.09 (t = 1.3) |
| Lab verdict | pass, lift t = 27.6 |
| Six-ETF check, 1999 to 2026 | grade C, 4 of 7 gates, Sharpe 0.32 (0.02 to 0.62), max drawdown -18% |

<a id="s078"></a>

## 078 Option-expiry week

**Why it might work.** As monthly options expire, dealers who are short stock as a hedge buy it back. Large caps with active options have drifted up in that week.

**Rules.** Hold the index during the week of the third Friday. Cash otherwise.

**How it fails.** Weekly and daily options have spread expiry flows over the whole month.

| | |
|---|---|
| Code | [`expiry_week`](../../src/quant101/strategies/seasonality/s078_expiry_week.py) |
| Universe | `spy`: SPY |
| Defaults | `skip_monday=False` |
| Neighbours tested | `skip_monday` True |
| Origin | Well-known idea, own implementation. Stivers & Sun (2013), Returns and Option Activity over the Option-Expiration Week |
| Claimed effect | `opex`: Stocks rise in the week of monthly option expiry |
| Lab, effect planted | Sharpe 1.18 after costs |
| Lab, placebo | Sharpe -0.06 (t = -0.8) |
| Lab verdict | pass, lift t = 9127.7 |
| Six-ETF check, 1999 to 2026 | grade C, 2 of 7 gates, Sharpe 0.05 (-0.22 to 0.35), max drawdown -29% |

<a id="s079"></a>

## 079 Same-calendar-month seasonality

**Why it might work.** Stocks that did well in a given calendar month in the past tend to do well in that month again. Dividends, reporting seasons and industry cycles repeat every year.

**Rules.** At month-end, average each stock's excess return in the coming calendar month over all earlier years (at least 3). Long the top fifth, short the bottom fifth for that month.

**How it fails.** Averages over few years are noisy, and turnover is close to 100% a month.

| | |
|---|---|
| Code | [`same_month_seasonality`](../../src/quant101/strategies/seasonality/s079_same_month_seasonality.py) |
| Universe | `stocks`: AAPL MSFT INTC CSCO IBM ORCL QCOM TXN HPQ AMAT ADBE XRX and 72 more |
| Defaults | `years=3`, `frac=0.2` |
| Neighbours tested | `years` 2, 5, `frac` 0.1, 0.3 |
| Origin | Well-known idea, own implementation. Heston & Sadka (2008), Seasonality in the Cross-Section of Stock Returns |
| Claimed effect | `same_month`: Each asset has its own strong and weak calendar months |
| Lab, effect planted | Sharpe 1.76 after costs |
| Lab, placebo | Sharpe -0.03 (t = -0.3) |
| Lab verdict | pass, lift t = 31.4 |

<a id="s080"></a>

## 080 Front-running the monthly rebalance

**Why it might work.** Balanced funds must sell what went up and buy what went down to get back to 60/40. They do it in the last days of the month, whatever the price.

**Rules.** Five sessions before month-end compare month-to-date returns of stocks and long bonds. If the gap exceeds 1%, short the winner and buy the loser for the last four sessions.

**How it fails.** Funds have started to rebalance earlier, and trending months overpower the flow.

| | |
|---|---|
| Code | [`month_end_rebalancing`](../../src/quant101/strategies/seasonality/s080_month_end_rebalancing.py) |
| Universe | `stock_bond`: SPY TLT |
| Defaults | `gap=0.01`, `days=4` |
| Neighbours tested | `gap` 0.005, 0.02, `days` 3, 5 |
| Origin | Published idea, changed as described in the rules. Etula, Rinne, Suominen & Vaittinen (2020), Dash for Cash; Harvey, Mazzoleni & Melone (2025) |
| Claimed effect | `month_end_rebalance`: The month's winner between stocks and bonds gives back at month-end |
| Lab, effect planted | Sharpe 2.08 after costs |
| Lab, placebo | Sharpe 0.03 (t = 0.4) |
| Lab verdict | pass, lift t = 15.0 |

<a id="s081"></a>

## 081 Turnaround Tuesday

**Why it might work.** Bad weekend news and margin calls are concentrated on Monday. When the forced selling is over, Tuesday often recovers part of it.

**Rules.** If Monday closed down by more than half a daily standard deviation, buy at Tuesday's open and sell at Tuesday's close.

**How it fails.** Crisis weeks in which Tuesday is worse.

| | |
|---|---|
| Code | [`turnaround_tuesday`](../../src/quant101/strategies/seasonality/s081_turnaround_tuesday.py) |
| Universe | `spy`: SPY |
| Defaults | `size=0.5` |
| Neighbours tested | `size` 0.0, 1.0 |
| Origin | Published idea, changed as described in the rules. Folklore, related to French (1980), Stock Returns and the Weekend Effect |
| Claimed effect | `tuesday`: Stocks bounce on Tuesday after a weak Monday |
| Lab, effect planted | Sharpe 1.33 after costs |
| Lab, placebo | Sharpe -0.03 (t = -0.4) |
| Lab verdict | pass, lift t = 41.6 |
| Six-ETF check, 1999 to 2026 | grade C, 4 of 7 gates, Sharpe 0.28 (-0.03 to 0.58), max drawdown -12% |

<a id="s082"></a>

## 082 Month-end duration demand

**Why it might work.** Bond indices lengthen at month-end when new issues enter and old ones drop out. Index funds buy long bonds on the same days.

**Rules.** Hold long Treasuries during the last five sessions of the month. Cash otherwise.

**How it fails.** Heavy issuance or a policy meeting in the window.

| | |
|---|---|
| Code | [`month_end_duration`](../../src/quant101/strategies/seasonality/s082_month_end_duration.py) |
| Universe | `tlt`: TLT |
| Defaults | `days=5` |
| Neighbours tested | `days` 3, 7 |
| Origin | Published idea, changed as described in the rules. Hartley & Schwarz (2019), Predictable End-of-Month Treasury Returns |
| Claimed effect | `month_end_bonds`: Long bonds rise in the last sessions of the month |
| Lab, effect planted | Sharpe 0.91 after costs |
| Lab, placebo | Sharpe 0.11 (t = 1.7) |
| Lab verdict | pass, lift t = 9421.1 |
