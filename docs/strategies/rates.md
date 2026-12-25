# Carry, yield and rates

[All strategies](../CATALOG.md) · [How to read the numbers](../methodology.md)

<a id="s048"></a>

## 048 Carry along the Treasury curve

**Why it might work.** A bond earns its yield plus the price gain from rolling down the curve. If yields follow a random walk, which they nearly do, that carry is the expected return.

**Rules.** Estimate carry and roll per unit of duration for 5, 10 and 30-year points from the slope against bills. Hold the bucket with the best positive carry per unit of risk. Full size is 6% volatility, reached when carry pays 0.5 per unit of risk. The rest sits in short notes. Monthly.

**How it fails.** Hiking cycles. In 2022 carry was positive at the start and every bucket lost.

| | |
|---|---|
| Code | [`curve_carry`](../../src/quant101/strategies/rates/s048_curve_carry.py) |
| Universe | `treasuries`: SHY IEI IEF TLT |
| Helper series | UST3M, UST5Y, UST10Y, UST30Y |
| Defaults | `target=0.06`, `full=0.5`, `smooth=21` |
| Neighbours tested | `target` 0.04, 0.09, `full` 0.3, 0.8 |
| Origin | Published idea, changed as described in the rules. Koijen, Moskowitz, Pedersen & Vrugt (2018), Carry |
| Claimed effect | `curve`: Bonds earn more when the yield curve is steep and yields are above normal |
| Lab, effect planted | Sharpe 0.36 after costs |
| Lab, placebo | Sharpe -0.02 (t = -0.4) |
| Lab verdict | pass, lift t = 3.6 |

<a id="s049"></a>

## 049 Bond trend

**Why it might work.** Central banks move in small steps in one direction. Yields therefore trend for quarters, and inflation expectations adjust slowly.

**Rules.** Four-horizon trend vote on each bond fund, equal risk, 5% book volatility, weekly.

**How it fails.** Policy pivots, and years when rates are pinned.

| | |
|---|---|
| Code | [`bond_trend`](../../src/quant101/strategies/rates/s049_bond_trend.py) |
| Universe | `bonds`: SHY IEI IEF TLT LQD HYG TIP MBB EMB AGG |
| Defaults | `base=21`, `target=0.05` |
| Neighbours tested | `base` 14, 28, `target` 0.03, 0.07 |
| Origin | Well-known idea, own implementation. Durham (2015), Momentum and the Term Structure of Interest Rates |
| Claimed effect | `trend`: Expected returns wander slowly, so past returns predict future returns |
| Lab, effect planted | Sharpe 1.26 after costs |
| Lab, placebo | Sharpe -0.02 (t = -0.2) |
| Lab verdict | pass, lift t = 19.0 |

<a id="s050"></a>

## 050 Duration timing

**Why it might work.** The bond premium varies. It is high when the curve is steep and yields are high against their own past, and small when investors already expect cuts.

**Rules.** Average two scores in [0, 1]: the five-year percentile of the 30-year minus 3-month slope and of the 30-year yield. Hold that share of long bonds, doubled above 50%, and at most 125%. Monthly.

**How it fails.** High yields that go higher. It averages into the first year of an inflation shock.

| | |
|---|---|
| Code | [`duration_timing`](../../src/quant101/strategies/rates/s050_duration_timing.py) |
| Universe | `tlt`: TLT |
| Helper series | UST3M, UST30Y |
| Defaults | `n=1260`, `power=2.0` |
| Neighbours tested | `n` 756, 1512, `power` 1.0, 3.0 |
| Origin | Published idea, changed as described in the rules. Fama & Bliss (1987); Ilmanen (1995) |
| Claimed effect | `curve`: Bonds earn more when the yield curve is steep and yields are above normal |
| Lab, effect planted | Sharpe 0.35 after costs |
| Lab, placebo | Sharpe -0.00 (t = -0.0) |
| Lab verdict | pass, lift t = 4.6 |

<a id="s051"></a>

## 051 Credit carry with a trend gate

**Why it might work.** High-yield bonds pay a spread for default and liquidity risk. Losses arrive in clusters that start slowly, so a trend gate keeps most of the carry and skips most of the damage.

**Rules.** Hold HYG while its ratio to IEF is above its own 100-day average, otherwise IEF. Require two closes in a row. Checked daily.

**How it fails.** Gaps in March 2020, when spreads widened faster than any average.

| | |
|---|---|
| Code | [`credit_trend_carry`](../../src/quant101/strategies/rates/s051_credit_trend_carry.py) |
| Universe | `credit`: HYG LQD IEF SPY |
| Defaults | `n=100`, `confirm=2` |
| Neighbours tested | `n` 60, 150, `confirm` 1, 5 |
| Origin | Published idea, changed as described in the rules. Credit momentum on fund ratios |
| Claimed effect | `trend`: Expected returns wander slowly, so past returns predict future returns |
| Lab, effect planted | Sharpe 0.28 after costs |
| Lab, placebo | Sharpe -0.02 (t = -0.4) |
| Lab verdict | pass, lift t = 3.7 |

<a id="s052"></a>

## 052 Breakeven inflation momentum

**Why it might work.** Inflation surprises come in runs, because prices are sticky and forecasters anchor. The ratio of linkers to nominal bonds therefore trends.

**Rules.** Average sign of the 1, 3 and 6-month change of log(TIP/IEF). Long the winner and short the other in proportion, scaled to 4% volatility. Weekly.

**How it fails.** Liquidity crises: linkers sell off for reasons unrelated to inflation (2008, 2020).

| | |
|---|---|
| Code | [`breakeven_momentum`](../../src/quant101/strategies/rates/s052_breakeven_momentum.py) |
| Universe | `inflation`: TIP IEF |
| Defaults | `scale=1.0`, `target=0.04` |
| Neighbours tested | `scale` 0.7, 1.5, `target` 0.03, 0.05 |
| Origin | Designed for this repository.  |
| Claimed effect | `trend`: Expected returns wander slowly, so past returns predict future returns |
| Lab, effect planted | Sharpe 0.44 after costs |
| Lab, placebo | Sharpe -0.03 (t = -0.5) |
| Lab verdict | pass, lift t = 5.5 |

<a id="s053"></a>

## 053 Barbell against bullet

**Why it might work.** A barbell of short and long bonds has more convexity than a duration-matched bullet and pays for it with yield. When yields are expected to move a lot convexity is cheap, when they are calm the bullet wins.

**Rules.** Match volatility of a SHY+TLT barbell to IEF. Own the barbell and short the bullet when bond volatility is rising, the reverse when it is falling. Weekly, 100% gross.

**How it fails.** Parallel moves without volatility changes give it nothing to earn, and costs remain.

| | |
|---|---|
| Code | [`barbell_bullet`](../../src/quant101/strategies/rates/s053_barbell_bullet.py) |
| Universe | `treasuries`: SHY IEI IEF TLT |
| Defaults | `fast=20`, `slow=126` |
| Neighbours tested | `fast` 10, 30, `slow` 90, 180 |
| Origin | Designed for this repository.  |
| Claimed effect | `spread`: Related assets share a random walk and deviate from it for weeks |
| Lab, effect planted | Sharpe 1.20 after costs |
| Lab, placebo | Sharpe -0.12 (t = -1.8) |
| Lab verdict | pass, lift t = 22.7 |

<a id="s054"></a>

## 054 Country dividend carry

**Why it might work.** The dividend yield is the carry of an equity index. Countries with high yields are cheap or unloved, and both have paid on average.

**Rules.** Trailing 12-month dividend yield of each country fund. Long the top quarter, short the bottom quarter. Rebalance quarterly.

**How it fails.** Yield traps: a high trailing yield just before the dividend is cut.

| | |
|---|---|
| Code | [`country_dividend_carry`](../../src/quant101/strategies/rates/s054_country_dividend_carry.py) |
| Universe | `countries`: EWJ EWG EWU EWC EWA EWH EWS EWZ EWY EWT EWW EWP and 8 more |
| Defaults | `frac=0.25`, `n=252` |
| Neighbours tested | `frac` 0.15, 0.35, `n` 504, 756 |
| Origin | Published idea, changed as described in the rules. Koijen, Moskowitz, Pedersen & Vrugt (2018), Carry; trailing instead of implied yields |
| Claimed effect | `yield`: Assets with higher payouts have higher total returns |
| Lab, effect planted | Sharpe 0.44 after costs |
| Lab, placebo | Sharpe -0.10 (t = -1.5) |
| Lab verdict | pass, lift t = 7.9 |

<a id="s055"></a>

## 055 Bond value and trend

**Why it might work.** Yields revert to their multi-year average very slowly, so value alone is early. Waiting for the trend to turn in the same direction removes most of the waiting.

**Rules.** Value = 10-year yield minus its five-year average, in standard deviations. Trend = sign of the 3-month change in the long bond. Long when both are positive, short when both are negative, half size when only trend speaks. 8% volatility.

**How it fails.** Secular trends in rates: 40 years of falling yields kept value neutral or wrong.

| | |
|---|---|
| Code | [`bond_value`](../../src/quant101/strategies/rates/s055_bond_value.py) |
| Universe | `tlt`: TLT |
| Helper series | UST10Y |
| Defaults | `n=1260`, `fast=63`, `target=0.08` |
| Neighbours tested | `n` 756, 1512, `fast` 42, 126 |
| Origin | Published idea, changed as described in the rules. Asness, Moskowitz & Pedersen (2013), Value and Momentum Everywhere |
| Claimed effect | `curve`: Bonds earn more when the yield curve is steep and yields are above normal |
| Lab, effect planted | Sharpe 0.61 after costs |
| Lab, placebo | Sharpe -0.09 (t = -1.2) |
| Lab verdict | pass, lift t = 6.6 |

<a id="s056"></a>

## 056 Income per unit of risk

**Why it might work.** Reaching for yield makes investors ignore the risk behind it. Ranking bond funds by income over cash per unit of volatility favours the segments that pay honestly.

**Rules.** Trailing 12-month distribution yield minus the bill rate, divided by volatility. Hold the top half with positive scores at inverse volatility. Monthly.

**How it fails.** An inverted curve makes every score negative and leaves it in cash. Credit volatility is low until it is not.

| | |
|---|---|
| Code | [`payout_per_risk`](../../src/quant101/strategies/rates/s056_payout_per_risk.py) |
| Universe | `bonds`: SHY IEI IEF TLT LQD HYG TIP MBB EMB AGG |
| Defaults | `k=5`, `n=60` |
| Neighbours tested | `k` 3, 7, `n` 40, 120 |
| Origin | Designed for this repository.  |
| Claimed effect | `yield`: Assets with higher payouts have higher total returns |
| Lab, effect planted | Sharpe 0.10 after costs |
| Lab, placebo | Sharpe 0.01 (t = 0.1) |
| Lab verdict | pass, lift t = 3.1 |
