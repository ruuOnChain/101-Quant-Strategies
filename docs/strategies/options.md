# Options (model-priced)

[All strategies](../CATALOG.md) · [How to read the numbers](../methodology.md)

<a id="s066"></a>

## 066 Cash-secured put writing

**Why it might work.** Implied volatility is on average higher than the volatility that follows, because put buyers pay for certainty. The writer collects the difference and carries the crash risk.

**Rules.** Sell a one-month put at 35 delta on 100% of capital, hold to expiry, repeat. Cash earns the bill rate. MODEL-PRICED.

**How it fails.** Fast falls. The premium of a year can go in one month.

| | |
|---|---|
| Code | [`cash_secured_puts`](../../src/quant101/strategies/options/s066_cash_secured_puts.py) |
| Universe | `spy`: SPY |
| Helper series | VIX |
| Defaults | `delta=0.35`, `tenor=21` |
| Neighbours tested | `delta` 0.25, 0.5, `tenor` 10, 42 |
| Origin | Well-known idea, own implementation. Cboe PutWrite methodology, out of the money; Coval & Shumway (2001) |
| Claimed effect | `vrp`: Implied volatility is priced above the volatility that follows |
| Lab, effect planted | Sharpe 1.07 after costs |
| Lab, placebo | Sharpe 0.13 (t = 1.8) |
| Lab verdict | pass, lift t = 84.8 |

<a id="s067"></a>

## 067 Covered calls

**Why it might work.** Selling upside beyond a level you would be happy to sell at turns uncertain gains into income. The premium contains a volatility risk premium, but a smaller one than puts.

**Rules.** Own the index, sell a one-month 30-delta call against it, repeat at expiry. MODEL-PRICED.

**How it fails.** Strong recoveries. It keeps all the downside and gives up the rebound.

| | |
|---|---|
| Code | [`covered_calls`](../../src/quant101/strategies/options/s067_covered_calls.py) |
| Universe | `spy`: SPY |
| Helper series | VIX |
| Defaults | `delta=0.3`, `tenor=21` |
| Neighbours tested | `delta` 0.2, 0.45, `tenor` 10, 42 |
| Origin | Well-known idea, own implementation. Whaley (2002), Return and Risk of CBOE Buy Write Monthly Index |
| Claimed effect | `vrp`: Implied volatility is priced above the volatility that follows |
| Lab, effect planted | Sharpe 0.02 after costs |
| Lab, placebo | Sharpe -0.13 (t = -2.0) |
| Lab verdict | pass, lift t = 57.6 |

<a id="s068"></a>

## 068 Iron condor

**Why it might work.** Sells the expensive middle of the distribution on both sides and buys the wings back, so the maximum loss is known before the trade.

**Rules.** Sell 20-delta put and call, buy 7-delta wings, one-month expiry, on twice the capital in notional. MODEL-PRICED.

**How it fails.** Wings are relatively expensive because of skew. After costs the edge is thin.

| | |
|---|---|
| Code | [`iron_condor`](../../src/quant101/strategies/options/s068_iron_condor.py) |
| Universe | `spy`: SPY |
| Helper series | VIX |
| Defaults | `body=0.2`, `wing=0.07`, `tenor=21`, `size=2.0` |
| Neighbours tested | `body` 0.15, 0.3, `wing` 0.04, 0.1 |
| Origin | Well-known idea, own implementation. Standard defined-risk volatility sale |
| Claimed effect | `vrp`: Implied volatility is priced above the volatility that follows |
| Lab, effect planted | Sharpe 0.71 after costs |
| Lab, placebo | Sharpe -0.10 (t = -2.1) |
| Lab verdict | pass, lift t = 25.4 |

<a id="s069"></a>

## 069 Put spreads only when premium is rich

**Why it might work.** The variance premium changes over time and is sometimes negative. Selling only when implied volatility is clearly above the recent realised level avoids selling insurance below cost.

**Rules.** When VIX is at least 1.15 times 21-day realised volatility and the VIX curve is upward sloping, sell a 30-delta put and buy a 10-delta put. One month. MODEL-PRICED.

**How it fails.** Calm before the storm: premium looks rich exactly because realised volatility is low.

| | |
|---|---|
| Code | [`rich_premium_put_spreads`](../../src/quant101/strategies/options/s069_rich_premium_put_spreads.py) |
| Universe | `spy`: SPY |
| Helper series | VIX, VIX3M |
| Defaults | `rich=1.15`, `short=0.3`, `size=2.0` |
| Neighbours tested | `rich` 1.0, 1.3, `short` 0.2, 0.4 |
| Origin | Published idea, changed as described in the rules. Carr & Wu (2009), Variance Risk Premiums; gate is ours |
| Claimed effect | `vrp`: Implied volatility is priced above the volatility that follows |
| Lab, effect planted | Sharpe 0.43 after costs |
| Lab, placebo | Sharpe 0.07 (t = 1.3) |
| Lab verdict | pass, lift t = 10.6 |

<a id="s070"></a>

## 070 Delta-hedged strangle

**Why it might work.** Hedging the direction every day leaves a nearly pure position in implied minus realised volatility: the variance premium itself.

**Rules.** Sell a one-month 25-delta strangle at notional equal to capital and flatten delta daily with the index. MODEL-PRICED.

**How it fails.** Gaps cannot be hedged. Losses grow with the square of the move.

| | |
|---|---|
| Code | [`delta_hedged_strangle`](../../src/quant101/strategies/options/s070_delta_hedged_strangle.py) |
| Universe | `spy`: SPY |
| Helper series | VIX |
| Defaults | `delta=0.25`, `tenor=21` |
| Neighbours tested | `delta` 0.15, 0.4, `tenor` 15, 42 |
| Origin | Well-known idea, own implementation. Bakshi & Kapadia (2003), Delta-Hedged Gains and the Negative Market Volatility Risk Premium |
| Claimed effect | `vrp`: Implied volatility is priced above the volatility that follows |
| Lab, effect planted | Sharpe 1.79 after costs |
| Lab, placebo | Sharpe 0.04 (t = 0.5) |
| Lab verdict | pass, lift t = 58.6 |

<a id="s071"></a>

## 071 Zero-cost style collar

**Why it might work.** Not a source of return. It converts equity into a bounded payoff, financing the put with a call. Useful to investors who would otherwise sell at the bottom.

**Rules.** Own the index, buy a two-month 25-delta put and sell a 25-delta call. MODEL-PRICED.

**How it fails.** Skew makes the put dearer than the call, so long-run return is below a plain mix of index and cash.

| | |
|---|---|
| Code | [`collar`](../../src/quant101/strategies/options/s071_collar.py) |
| Universe | `spy`: SPY |
| Helper series | VIX |
| Defaults | `put=0.25`, `call=0.25`, `tenor=42` |
| Neighbours tested | `put` 0.15, 0.35, `call` 0.15, 0.35 |
| Origin | Well-known idea, own implementation. Israelov & Klein (2016), Risk and Return of Equity Index Collar Strategies |
| Claimed effect | `premium`: Every asset pays the same reward per unit of its long-run risk |
| Lab, effect planted | Sharpe 0.34 after costs |
| Lab, placebo | Sharpe -0.23 (t = -3.3) |
| Lab verdict | pass, lift t = 40.0 |

<a id="s072"></a>

## 072 Put ratio spread

**Why it might work.** Skew makes far puts expensive in volatility terms. Buying one near put and selling two further ones sells that skew and profits in small declines.

**Rules.** Buy a 40-delta put, sell two 20-delta puts, one month, 75% of capital in notional. MODEL-PRICED.

**How it fails.** A crash through the lower strikes. Below them it is net short a put.

| | |
|---|---|
| Code | [`put_ratio_income`](../../src/quant101/strategies/options/s072_put_ratio_income.py) |
| Universe | `spy`: SPY |
| Helper series | VIX |
| Defaults | `near=0.4`, `far=0.2`, `size=0.75` |
| Neighbours tested | `near` 0.35, 0.45, `far` 0.15, 0.25 |
| Origin | Well-known idea, own implementation. Standard skew trade |
| Claimed effect | `vrp`: Implied volatility is priced above the volatility that follows |
| Lab, effect planted | Sharpe 1.27 after costs |
| Lab, placebo | Sharpe 0.01 (t = 0.1) |
| Lab verdict | pass, lift t = 21.1 |

<a id="s073"></a>

## 073 Skew-harvesting risk reversal

**Why it might work.** Puts trade at higher implied volatility than calls at the same distance. Selling the put to buy the call takes equity exposure and is paid for it.

**Rules.** Sell a 25-delta put, buy a 25-delta call, two-month expiry, notional equal to capital, only when VIX is below its one-year 90th percentile. MODEL-PRICED.

**How it fails.** It is equity risk with a twist. Large falls hurt as much as owning the index.

| | |
|---|---|
| Code | [`risk_reversal`](../../src/quant101/strategies/options/s073_risk_reversal.py) |
| Universe | `spy`: SPY |
| Helper series | VIX |
| Defaults | `delta=0.25`, `tenor=42` |
| Neighbours tested | `delta` 0.15, 0.35, `tenor` 21, 63 |
| Origin | Published idea, changed as described in the rules. Bali & Murray (2013), Does Risk-Neutral Skewness Predict the Cross Section; index version with a gate |
| Claimed effect | `vrp`: Implied volatility is priced above the volatility that follows |
| Lab, effect planted | Sharpe 0.44 after costs |
| Lab, placebo | Sharpe 0.11 (t = 1.5) |
| Lab verdict | pass, lift t = 23.9 |
