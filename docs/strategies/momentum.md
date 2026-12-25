# Cross-sectional momentum

[All strategies](../CATALOG.md) · [How to read the numbers](../methodology.md)

<a id="s015"></a>

## 015 Twelve-minus-one momentum

**Why it might work.** Stocks that beat their peers over the past year keep beating them for a few months. News is priced in slowly and winners attract flows. The last month is skipped because it tends to reverse.

**Rules.** Rank by return from 12 months to 1 month ago. Long the top fifth, short the bottom fifth, equal weight, dollar-neutral. Rebalance monthly.

**How it fails.** Momentum crashes: after a bear market the short leg (beaten-down, high-beta stocks) rebounds violently.

| | |
|---|---|
| Code | [`classic_12_1`](../../src/quant101/strategies/momentum/s015_classic_12_1.py) |
| Universe | `stocks`: AAPL MSFT INTC CSCO IBM ORCL QCOM TXN HPQ AMAT ADBE XRX and 72 more |
| Defaults | `n=252`, `skip=21`, `frac=0.2` |
| Neighbours tested | `n` 126, 189, `frac` 0.1, 0.3 |
| Origin | Well-known idea, own implementation. Jegadeesh & Titman (1993), Returns to Buying Winners and Selling Losers |
| Claimed effect | `lead_return`: Slow-moving expected returns rank assets differently within each group |
| Lab, effect planted | Sharpe 1.01 after costs |
| Lab, placebo | Sharpe 0.04 (t = 0.6) |
| Lab verdict | pass, lift t = 21.2 |

<a id="s016"></a>

## 016 Residual momentum

**Why it might work.** Raw momentum is partly a bet on whichever factor worked last year. Removing the market leaves stock-specific news, which is under-reacted to and carries much less crash risk.

**Rules.** Regress a year of daily returns on the equal-weight market. Score = sum of residuals from month 12 to month 1 divided by their standard deviation. Long the top fifth, short the bottom fifth, monthly.

**How it fails.** Periods when only macro factors matter and stock-specific news is ignored.

| | |
|---|---|
| Code | [`residual_momentum`](../../src/quant101/strategies/momentum/s016_residual_momentum.py) |
| Universe | `stocks`: AAPL MSFT INTC CSCO IBM ORCL QCOM TXN HPQ AMAT ADBE XRX and 72 more |
| Defaults | `n=252`, `frac=0.2` |
| Neighbours tested | `n` 189, 378, `frac` 0.1, 0.3 |
| Origin | Published idea, changed as described in the rules. Blitz, Huij & Martens (2011), Residual Momentum; one factor, daily data |
| Claimed effect | `lead_return`: Slow-moving expected returns rank assets differently within each group |
| Lab, effect planted | Sharpe 1.26 after costs |
| Lab, placebo | Sharpe 0.01 (t = 0.2) |
| Lab verdict | pass, lift t = 25.3 |

<a id="s017"></a>

## 017 Sector rotation with an absolute filter

**Why it might work.** Industry trends last longer than company news, because capital spending and analyst revisions move slowly. The absolute filter avoids owning the best house on a burning street.

**Rules.** Average the 3, 6 and 12-month returns. Hold the top three sectors at equal weight, but only those with a positive average. Missing slots stay in cash. Monthly.

**How it fails.** Leadership changes at market turns: it owns last cycle's winners in the first months of the new one.

| | |
|---|---|
| Code | [`sector_rotation`](../../src/quant101/strategies/momentum/s017_sector_rotation.py) |
| Universe | `sectors`: XLK XLF XLV XLE XLI XLY XLP XLU XLB |
| Defaults | `k=3`, `speed=1.0` |
| Neighbours tested | `k` 2, 4, `speed` 0.75, 1.25 |
| Origin | Published idea, changed as described in the rules. Moskowitz & Grinblatt (1999), Do Industries Explain Momentum? |
| Claimed effect | `trend`: Expected returns wander slowly, so past returns predict future returns |
| Lab, effect planted | Sharpe 0.58 after costs |
| Lab, placebo | Sharpe -0.03 (t = -0.4) |
| Lab verdict | pass, lift t = 5.9 |

<a id="s018"></a>

## 018 Country momentum

**Why it might work.** Country indices react slowly to macro news, since most investors keep a home bias and rebalance rarely. Relative strength across countries persists for 3 to 12 months.

**Rules.** Rank countries on 6-month return, skipping the last week. Long the top quarter, short the bottom quarter, weighted by inverse volatility within each side. Monthly.

**How it fails.** Currency shocks and policy surprises that flip a whole region overnight.

| | |
|---|---|
| Code | [`country_momentum`](../../src/quant101/strategies/momentum/s018_country_momentum.py) |
| Universe | `countries`: EWJ EWG EWU EWC EWA EWH EWS EWZ EWY EWT EWW EWP and 8 more |
| Defaults | `n=126`, `frac=0.25` |
| Neighbours tested | `n` 84, 189, 252, `frac` 0.15, 0.35 |
| Origin | Published idea, changed as described in the rules. Asness, Liew & Stevens (1997), Parallels Between the Cross-Sectional Predictability... |
| Claimed effect | `lead_return`: Slow-moving expected returns rank assets differently within each group |
| Lab, effect planted | Sharpe 1.89 after costs |
| Lab, placebo | Sharpe -0.09 (t = -1.2) |
| Lab verdict | pass, lift t = 21.9 |

<a id="s019"></a>

## 019 Distance to the 52-week high

**Why it might work.** Traders use the 52-week high as an anchor and hesitate to buy near it even when news is good. The hesitation delays the move and the stock drifts through the high later.

**Rules.** Score = close divided by the highest close of the past year. Long the top fifth, short the bottom fifth, monthly.

**How it fails.** Junk rallies, where the stocks furthest from their highs jump the most.

| | |
|---|---|
| Code | [`fifty_two_week_high`](../../src/quant101/strategies/momentum/s019_fifty_two_week_high.py) |
| Universe | `stocks`: AAPL MSFT INTC CSCO IBM ORCL QCOM TXN HPQ AMAT ADBE XRX and 72 more |
| Defaults | `n=252`, `frac=0.2` |
| Neighbours tested | `n` 189, 378, `frac` 0.1, 0.3 |
| Origin | Well-known idea, own implementation. George & Hwang (2004), The 52-Week High and Momentum Investing |
| Claimed effect | `lead_return`: Slow-moving expected returns rank assets differently within each group |
| Lab, effect planted | Sharpe 0.84 after costs |
| Lab, placebo | Sharpe -0.05 (t = -0.7) |
| Lab verdict | pass, lift t = 20.4 |

<a id="s020"></a>

## 020 Quiet momentum

**Why it might work.** Big jumps get attention and are priced quickly. A long run of small moves in one direction goes unnoticed, so the drift that follows is stronger.

**Rules.** Among stocks with 12-1 momentum in the top or bottom 40%, prefer those whose return came from many small days: information discreteness = sign(momentum) x (share of down days - share of up days). Trade the quieter half. Monthly.

**How it fails.** Quiet winners are often low-volatility stocks, so the strategy lags in speculative rallies.

| | |
|---|---|
| Code | [`quiet_momentum`](../../src/quant101/strategies/momentum/s020_quiet_momentum.py) |
| Universe | `stocks`: AAPL MSFT INTC CSCO IBM ORCL QCOM TXN HPQ AMAT ADBE XRX and 72 more |
| Defaults | `n=252`, `pool=0.4` |
| Neighbours tested | `n` 189, 315, `pool` 0.3, 0.5 |
| Origin | Published idea, changed as described in the rules. Da, Gurun & Warachka (2014), Frog in the Pan |
| Claimed effect | `lead_return`: Slow-moving expected returns rank assets differently within each group |
| Lab, effect planted | Sharpe 0.88 after costs |
| Lab, placebo | Sharpe 0.08 (t = 1.6) |
| Lab verdict | pass, lift t = 19.4 |

<a id="s021"></a>

## 021 Dual momentum

**Why it might work.** Relative strength picks the leader, absolute strength decides whether leading is worth anything. Together they keep the upside of rotation and avoid long bear markets.

**Rules.** Each month hold the three assets with the best 12-month return, each only if it also beat cash. Otherwise that slot earns the bill rate.

**How it fails.** Whipsaw years such as 2011 and 2015, when leadership and direction both flip several times.

| | |
|---|---|
| Code | [`dual_momentum`](../../src/quant101/strategies/momentum/s021_dual_momentum.py) |
| Universe | `core`: SPY EFA EEM VNQ IEF TLT LQD TIP GLD DBC |
| Defaults | `n=252`, `k=3` |
| Neighbours tested | `n` 126, 189, `k` 2, 4 |
| Origin | Published idea, changed as described in the rules. Antonacci (2014), Dual Momentum Investing; three slots instead of one |
| Claimed effect | `trend`: Expected returns wander slowly, so past returns predict future returns |
| Lab, effect planted | Sharpe 0.70 after costs |
| Lab, placebo | Sharpe -0.01 (t = -0.2) |
| Lab verdict | pass, lift t = 6.9 |
| Six-ETF check, 2004 to 2026 | grade B, 5 of 7 gates, Sharpe 0.47 (0.17 to 0.79), max drawdown -27% |

<a id="s022"></a>

## 022 Momentum with crash control

**Why it might work.** The risk of momentum is highly predictable, its return is not. Scaling by the strategy's own recent volatility cuts exposure before most crashes.

**Rules.** Build the 12-1 long-short book. Scale it to 10% volatility using the last 126 days of what today's holdings would have done, with gross exposure limited to 2. Monthly.

**How it fails.** Crashes that start from calm markets. Leverage is then at its highest.

| | |
|---|---|
| Code | [`crash_managed_momentum`](../../src/quant101/strategies/momentum/s022_crash_managed_momentum.py) |
| Universe | `stocks`: AAPL MSFT INTC CSCO IBM ORCL QCOM TXN HPQ AMAT ADBE XRX and 72 more |
| Defaults | `target=0.1`, `n=126` |
| Neighbours tested | `target` 0.07, 0.14, `n` 63, 189 |
| Origin | Well-known idea, own implementation. Barroso & Santa-Clara (2015), Momentum Has Its Moments |
| Claimed effect | `lead_return`: Slow-moving expected returns rank assets differently within each group |
| Lab, effect planted | Sharpe 0.97 after costs |
| Lab, placebo | Sharpe 0.08 (t = 1.3) |
| Lab verdict | pass, lift t = 22.0 |

<a id="s023"></a>

## 023 Betting against beta

**Why it might work.** Investors who cannot borrow buy high-beta stocks to get more return. That makes them expensive, so low-beta stocks earn more per unit of risk.

**Rules.** Estimate beta from a year of daily returns, shrunk halfway to 1. Long the lowest-beta fifth scaled up to beta 1, short the highest-beta fifth scaled down to beta 1. Gross exposure at most 2. Monthly.

**How it fails.** Funding stress. Leveraged low-beta books are sold when margins rise, as in 2008 and March 2020.

| | |
|---|---|
| Code | [`betting_against_beta`](../../src/quant101/strategies/momentum/s023_betting_against_beta.py) |
| Universe | `stocks`: AAPL MSFT INTC CSCO IBM ORCL QCOM TXN HPQ AMAT ADBE XRX and 72 more |
| Defaults | `n=252`, `frac=0.2` |
| Neighbours tested | `n` 126, 504, `frac` 0.1, 0.3 |
| Origin | Published idea, changed as described in the rules. Frazzini & Pedersen (2014), Betting Against Beta |
| Claimed effect | `low_risk`: High-beta assets earn less than their beta deserves |
| Lab, effect planted | Sharpe 0.68 after costs |
| Lab, placebo | Sharpe -0.06 (t = -1.3) |
| Lab verdict | pass, lift t = 69.2 |

<a id="s024"></a>

## 024 Style momentum

**Why it might work.** Flows into value, growth, quality or small caps persist for quarters because allocators follow recent performance with a lag.

**Rules.** Rank style funds by their 6-month return in excess of the group. Long the top three, short the bottom three. Monthly.

**How it fails.** Abrupt style rotations, for example November 2020.

| | |
|---|---|
| Code | [`style_momentum`](../../src/quant101/strategies/momentum/s024_style_momentum.py) |
| Universe | `styles`: IVW IVE IWF IWD IWM IJH MTUM QUAL USMV VLUE |
| Defaults | `n=126`, `k=3` |
| Neighbours tested | `n` 63, 189, 252, `k` 2, 4 |
| Origin | Published idea, changed as described in the rules. Barberis & Shleifer (2003), Style Investing |
| Claimed effect | `lead_return`: Slow-moving expected returns rank assets differently within each group |
| Lab, effect planted | Sharpe 2.03 after costs |
| Lab, placebo | Sharpe -0.02 (t = -0.3) |
| Lab verdict | pass, lift t = 16.0 |

<a id="s025"></a>

## 025 Intermediate-horizon momentum

**Why it might work.** Returns from 12 to 7 months ago predict better than the last 6 months in several studies, and they overlap less with short-term reversal.

**Rules.** Rank by the return between 12 and 7 months ago. Long the top fifth, short the bottom fifth. Monthly.

**How it fails.** The finding is disputed out of sample. Treat it as a diversifier of 12-1, not a replacement.

| | |
|---|---|
| Code | [`intermediate_momentum`](../../src/quant101/strategies/momentum/s025_intermediate_momentum.py) |
| Universe | `stocks`: AAPL MSFT INTC CSCO IBM ORCL QCOM TXN HPQ AMAT ADBE XRX and 72 more |
| Defaults | `far=252`, `near=126`, `frac=0.2` |
| Neighbours tested | `far` 210, 294, `near` 105, 147 |
| Origin | Well-known idea, own implementation. Novy-Marx (2012), Is Momentum Really Momentum? |
| Claimed effect | `lead_return`: Slow-moving expected returns rank assets differently within each group |
| Lab, effect planted | Sharpe 0.31 after costs |
| Lab, placebo | Sharpe -0.20 (t = -3.1) |
| Lab verdict | pass, lift t = 14.6 |

<a id="s026"></a>

## 026 Rank-stability momentum

**Why it might work.** A stock that ranks high at every horizon has a persistent cause behind it. A stock that ranks high at one horizon had an event.

**Rules.** Rank stocks by 2, 4, 8 and 12-month return. Score = mean rank divided by (dispersion of the ranks + 0.15). Long the top fifth, short the bottom fifth. Monthly.

**How it fails.** Turning points, where stable ranks are the slowest to change.

| | |
|---|---|
| Code | [`rank_stability`](../../src/quant101/strategies/momentum/s026_rank_stability.py) |
| Universe | `stocks`: AAPL MSFT INTC CSCO IBM ORCL QCOM TXN HPQ AMAT ADBE XRX and 72 more |
| Defaults | `soft=0.15`, `frac=0.2` |
| Neighbours tested | `soft` 0.1, 0.3, `frac` 0.1, 0.3 |
| Origin | Designed for this repository.  |
| Claimed effect | `lead_return`: Slow-moving expected returns rank assets differently within each group |
| Lab, effect planted | Sharpe 1.01 after costs |
| Lab, placebo | Sharpe 0.01 (t = 0.2) |
| Lab verdict | pass, lift t = 18.7 |
