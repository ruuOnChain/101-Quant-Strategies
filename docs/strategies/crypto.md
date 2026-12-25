# Crypto perpetuals

[All strategies](../CATALOG.md) · [How to read the numbers](../methodology.md)

<a id="s092"></a>

## 092 Funding carry across coins

**Why it might work.** Perpetual funding is what leveraged longs pay to stay long. Being short the coins with the highest funding and long those with the lowest collects it with little market exposure.

**Rules.** Average funding over 7 days. Long the quarter with the lowest, short the quarter with the highest, inverse volatility within each side. Every three days.

**How it fails.** High funding goes with strong momentum. The short leg can double in a week.

| | |
|---|---|
| Code | [`funding_carry`](../../src/quant101/strategies/crypto/s092_funding_carry.py) |
| Universe | `crypto`: BTC ETH BNB XRP ADA LTC LINK BCH ETC TRX XLM DOGE and 4 more |
| Defaults | `n=7`, `frac=0.25` |
| Neighbours tested | `n` 3, 14, `frac` 0.15, 0.35 |
| Origin | Published idea, changed as described in the rules. Schmeling, Schrimpf & Todorov (2023), Crypto Carry; cross-sectional version |
| Claimed effect | `funding`: Perpetual funding differs across coins and persists |
| Lab, effect planted | Sharpe 0.64 after costs |
| Lab, placebo | Sharpe 0.00 (t = 0.0) |
| Lab verdict | pass, lift t = 9.1 |

<a id="s093"></a>

## 093 Bitcoin trend

**Why it might work.** Bitcoin has no cash flows to anchor its price, so adoption, narrative and leverage create long self-reinforcing moves.

**Rules.** Average the signs of the 1, 2, 4 and 8-week returns. Long only, sized to 25% volatility, at most 100%. Trade when exposure is off by more than 10%.

**How it fails.** Sideways months with 10% swings in both directions.

| | |
|---|---|
| Code | [`bitcoin_trend`](../../src/quant101/strategies/crypto/s093_bitcoin_trend.py) |
| Universe | `btc`: BTC |
| Defaults | `scale=3.0`, `target=0.25` |
| Neighbours tested | `scale` 2.0, 4.0, `target` 0.15, 0.4 |
| Origin | Published idea, changed as described in the rules. Liu & Tsyvinski (2021), Risks and Returns of Cryptocurrency |
| Claimed effect | `trend`: Expected returns wander slowly, so past returns predict future returns |
| Lab, effect planted | Sharpe 0.22 after costs |
| Lab, placebo | Sharpe -0.09 (t = -1.4) |
| Lab verdict | pass, lift t = 4.2 |

<a id="s094"></a>

## 094 Cross-sectional coin momentum

**Why it might work.** Attention spreads slowly across coins and retail flows chase recent winners. The effect lives on a scale of weeks, not months as in stocks.

**Rules.** Rank coins by 4-week return divided by volatility, skipping the last day. Long the top quarter, short the bottom quarter, sized to 15% volatility. Weekly.

**How it fails.** Rebounds after liquidation cascades: the worst coins bounce hardest.

| | |
|---|---|
| Code | [`coin_momentum`](../../src/quant101/strategies/crypto/s094_coin_momentum.py) |
| Universe | `crypto`: BTC ETH BNB XRP ADA LTC LINK BCH ETC TRX XLM DOGE and 4 more |
| Defaults | `n=28`, `frac=0.25` |
| Neighbours tested | `n` 14, 56, `frac` 0.15, 0.35 |
| Origin | Published idea, changed as described in the rules. Liu, Tsyvinski & Wu (2022), Common Risk Factors in Cryptocurrency |
| Claimed effect | `lead_return`: Slow-moving expected returns rank assets differently within each group |
| Lab, effect planted | Sharpe 1.43 after costs |
| Lab, placebo | Sharpe -0.03 (t = -0.5) |
| Lab verdict | pass, lift t = 26.2 |

<a id="s095"></a>

## 095 ETH/BTC ratio reversion

**Why it might work.** The two largest coins share most of their drivers. Rotation between them overshoots within weeks and is corrected by large holders who rebalance.

**Rules.** z-score of log(ETH/BTC) over 45 days. Beyond 1.75 trade against it with both legs at 50%. Leave inside 0.25, stop beyond 3.5.

**How it fails.** Structural changes such as the Merge or ETF launches, when the ratio trends for months.

| | |
|---|---|
| Code | [`eth_btc_ratio`](../../src/quant101/strategies/crypto/s095_eth_btc_ratio.py) |
| Universe | `btc_eth`: BTC ETH |
| Defaults | `n=45`, `enter=1.75` |
| Neighbours tested | `n` 30, 75, `enter` 1.25, 2.0 |
| Origin | Well-known idea, own implementation. Ratio reversion with a stop |
| Claimed effect | `spread`: Related assets share a random walk and deviate from it for weeks |
| Lab, effect planted | Sharpe 1.73 after costs |
| Lab, placebo | Sharpe -0.01 (t = -0.2) |
| Lab verdict | pass, lift t = 33.7 |

<a id="s096"></a>

## 096 Liquidation bounce

**Why it might work.** Leveraged positions are closed by the exchange at any price. The cascade pushes prices below what voluntary sellers would accept, and the gap closes within days.

**Rules.** When a coin falls more than 2 standard deviations below the coin average in 3 days, buy it, and short an equal amount of the whole list as a hedge. Hold for 4 days.

**How it fails.** Coins that fall because they are broken. LUNA never bounced.

| | |
|---|---|
| Code | [`liquidation_bounce`](../../src/quant101/strategies/crypto/s096_liquidation_bounce.py) |
| Universe | `crypto`: BTC ETH BNB XRP ADA LTC LINK BCH ETC TRX XLM DOGE and 4 more |
| Defaults | `size=1.5`, `hold=4`, `n=3` |
| Neighbours tested | `size` 1.25, 2.0, `hold` 2, 7 |
| Origin | Designed for this repository.  |
| Claimed effect | `reversal`: Part of every price move is temporary and fades within days |
| Lab, effect planted | Sharpe 2.42 after costs |
| Lab, placebo | Sharpe 0.03 (t = 0.5) |
| Lab verdict | pass, lift t = 43.1 |

<a id="s097"></a>

## 097 Trend that refuses crowded funding

**Why it might work.** A trend with modest funding is driven by spot buyers. The same trend with extreme funding rests on leverage and tends to end in a liquidation.

**Rules.** Four-horizon trend vote per coin at equal risk, 20% volatility. Cut a position in proportion to how much funding it pays, to zero at an annual 40%. Every week.

**How it fails.** The final phase of a mania, which it leaves early.

| | |
|---|---|
| Code | [`funding_aware_trend`](../../src/quant101/strategies/crypto/s097_funding_aware_trend.py) |
| Universe | `crypto`: BTC ETH BNB XRP ADA LTC LINK BCH ETC TRX XLM DOGE and 4 more |
| Defaults | `limit=0.4`, `base=14` |
| Neighbours tested | `limit` 0.2, 0.8, `base` 7, 21 |
| Origin | Designed for this repository.  |
| Claimed effect | `trend`: Expected returns wander slowly, so past returns predict future returns |
| Lab, effect planted | Sharpe 1.10 after costs |
| Lab, placebo | Sharpe -0.00 (t = -0.1) |
| Lab verdict | pass, lift t = 19.0 |
