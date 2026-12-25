# Volatility

[All strategies](../CATALOG.md) · [How to read the numbers](../methodology.md)

<a id="s057"></a>

## 057 Volatility-managed equity

**Why it might work.** Volatility is persistent and expected returns do not rise with it one for one. Holding less when risk is high improves return per unit of risk.

**Rules.** Hold 12% divided by forecast volatility, at most 150%. The forecast blends a fast and a slow EWMA. Trades are skipped until exposure is off by more than 10%.

**How it fails.** V-shaped recoveries: volatility is still high when the rebound starts.

| | |
|---|---|
| Code | [`volatility_managed_equity`](../../src/quant101/strategies/volatility/s057_volatility_managed_equity.py) |
| Universe | `spy`: SPY |
| Defaults | `target=0.12`, `fast=10` |
| Neighbours tested | `target` 0.08, 0.16, `fast` 5, 21 |
| Origin | Well-known idea, own implementation. Moreira & Muir (2017), Volatility-Managed Portfolios |
| Claimed effect | `vol_managed`: Risk is persistent but expected returns do not rise with it |
| Lab, effect planted | Sharpe 0.76 after costs |
| Lab, placebo | Sharpe 0.02 (t = 0.5) |
| Lab verdict | pass, lift t = 152.2 |
| Six-ETF check, 1999 to 2026 | grade B, 5 of 7 gates, Sharpe 0.46 (0.18 to 0.74), max drawdown -33% |

<a id="s058"></a>

## 058 VIX curve carry

**Why it might work.** Buyers of crash insurance pay up, so VIX futures usually trade above spot and decay toward it. Being short volatility while the curve slopes up collects that decay.

**Rules.** Hold SVXY at 40% while VIX/VIX3M is below 0.94, leave above 0.98. Never short VIXY.

**How it fails.** 5 February 2018: short-volatility funds lost most of their value in one evening. The curve gave no warning.

| | |
|---|---|
| Code | [`vix_curve_carry`](../../src/quant101/strategies/volatility/s058_vix_curve_carry.py) |
| Universe | `vix_etp`: SVXY VIXY SPY |
| Helper series | VIX, VIX3M |
| Defaults | `enter=0.94`, `size=0.4` |
| Neighbours tested | `enter` 0.9, 0.97, `size` 0.25, 0.6 |
| Origin | Published idea, changed as described in the rules. Simon & Campasano (2014), The VIX Futures Basis |
| Claimed effect | `vrp`: Implied volatility is priced above the volatility that follows |
| Lab, effect planted | Sharpe 0.91 after costs |
| Lab, placebo | Sharpe -0.08 (t = -1.1) |
| Lab verdict | pass, lift t = 37.0 |

<a id="s059"></a>

## 059 Fear-spike buyer

**Why it might work.** At panic levels, the marginal seller is a risk limit or a margin clerk. Compensation for taking the other side is highest then.

**Rules.** Buy when VIX stands 1.5 standard deviations above its 60-day mean and closes below the previous day, or stays above that level. Hold until the z-score falls below 0.25.

**How it fails.** The second month of a real crisis. September 2008 looked like a buying opportunity.

| | |
|---|---|
| Code | [`fear_spike_buyer`](../../src/quant101/strategies/volatility/s059_fear_spike_buyer.py) |
| Universe | `spy`: SPY |
| Helper series | VIX |
| Defaults | `enter=1.5`, `n=60` |
| Neighbours tested | `enter` 1.0, 2.0, `n` 40, 120 |
| Origin | Published idea, changed as described in the rules. Nagel (2012), Evaporating Liquidity |
| Claimed effect | `panic`: Markets bounce after volatility spikes |
| Lab, effect planted | Sharpe 1.12 after costs |
| Lab, placebo | Sharpe 0.06 (t = 0.9) |
| Lab verdict | pass, lift t = 64.7 |

<a id="s060"></a>

## 060 Variance-premium timer

**Why it might work.** The gap between implied and realised variance measures how much investors pay for protection. When they overpay, holding equity has been well rewarded in the following quarter.

**Rules.** Premium = VIX squared minus 21-day realised variance. Exposure = its percentile over two years, scaled to 0-150%. Weekly.

**How it fails.** Realised volatility explodes first and implied follows. The premium turns negative after the loss.

| | |
|---|---|
| Code | [`variance_premium_timer`](../../src/quant101/strategies/volatility/s060_variance_premium_timer.py) |
| Universe | `spy`: SPY |
| Helper series | VIX |
| Defaults | `n=504`, `win=21` |
| Neighbours tested | `n` 252, 756, `win` 10, 42 |
| Origin | Published idea, changed as described in the rules. Bollerslev, Tauchen & Zhou (2009), Expected Stock Returns and Variance Risk Premia |
| Claimed effect | `panic`: Markets bounce after volatility spikes |
| Lab, effect planted | Sharpe 1.03 after costs |
| Lab, placebo | Sharpe 0.00 (t = 0.0) |
| Lab verdict | pass, lift t = 94.0 |

<a id="s061"></a>

## 061 Semivariance scaling

**Why it might work.** Investors dislike losses, not variance. An asset whose volatility comes from upward moves is less risky than its volatility says.

**Rules.** Weight each asset by one over its downside deviation. Scale the book to 10% volatility and cut it further when downside deviation exceeds upside deviation across the book. Weekly.

**How it fails.** Assets with small, regular gains and hidden crash risk look safest right before the crash.

| | |
|---|---|
| Code | [`downside_risk_parity`](../../src/quant101/strategies/volatility/s061_downside_risk_parity.py) |
| Universe | `core`: SPY EFA EEM VNQ IEF TLT LQD TIP GLD DBC |
| Defaults | `n=120`, `target=0.1` |
| Neighbours tested | `n` 60, 180, `target` 0.07, 0.13 |
| Origin | Designed for this repository.  |
| Claimed effect | `premium`: Every asset pays the same reward per unit of its long-run risk |
| Lab, effect planted | Sharpe 1.00 after costs |
| Lab, placebo | Sharpe -0.02 (t = -0.3) |
| Lab verdict | pass, lift t = 79.2 |
| Six-ETF check, 1999 to 2026 | grade B, 5 of 7 gates, Sharpe 0.38 (0.10 to 0.67), max drawdown -25% |

<a id="s062"></a>

## 062 Calm sectors

**Why it might work.** Stable businesses are boring and under-owned, and benchmarked managers avoid them because they lag in rallies. They have earned market-like returns with less risk.

**Rules.** Hold the four sectors with the lowest 120-day volatility relative to their beta-implied level, at inverse volatility. Monthly.

**How it fails.** Strong cyclical recoveries, and rate shocks that hit utilities and staples together.

| | |
|---|---|
| Code | [`calm_sectors`](../../src/quant101/strategies/volatility/s062_calm_sectors.py) |
| Universe | `sectors`: XLK XLF XLV XLE XLI XLY XLP XLU XLB |
| Defaults | `k=4`, `n=120` |
| Neighbours tested | `k` 3, 5, `n` 60, 252 |
| Origin | Published idea, changed as described in the rules. Ang, Hodrick, Xing & Zhang (2006), The Cross-Section of Volatility and Expected Returns |
| Claimed effect | `low_risk`: High-beta assets earn less than their beta deserves |
| Lab, effect planted | Sharpe 0.46 after costs |
| Lab, placebo | Sharpe 0.03 (t = 0.4) |
| Lab verdict | pass, lift t = 14.4 |

<a id="s063"></a>

## 063 Range-compression breakout

**Why it might work.** Volatility clusters, but it also cycles. After a very quiet stretch positions are crowded and stops sit close, so the first break out of the range travels further than usual.

**Rules.** When the 10-day range is in the lowest quarter of its past year, watch the 10-day channel. Trade a close outside it in that direction for 15 sessions at equal risk.

**How it fails.** Quiet markets that stay quiet: many small false breaks.

| | |
|---|---|
| Code | [`range_compression`](../../src/quant101/strategies/volatility/s063_range_compression.py) |
| Universe | `multi_asset`: SPY IWM EFA EEM VNQ IEF TLT LQD HYG TIP GLD SLV and 4 more |
| Defaults | `n=10`, `hold=15`, `quiet=0.25` |
| Neighbours tested | `n` 7, 15, `hold` 10, 30 |
| Origin | Published idea, changed as described in the rules. Crabel (1990), Day Trading with Short Term Price Patterns and Opening Range Breakout |
| Claimed effect | `trend`: Expected returns wander slowly, so past returns predict future returns |
| Lab, effect planted | Sharpe 0.35 after costs |
| Lab, placebo | Sharpe 0.10 (t = 1.4) |
| Lab verdict | pass, lift t = 10.6 |
| Six-ETF check, 1999 to 2026 | grade F, 0 of 7 gates, Sharpe -0.23 (-0.54 to 0.07), max drawdown -49% |

<a id="s064"></a>

## 064 Volatility carry with its own insurance

**Why it might work.** Short volatility earns a premium and has unbounded risk. Spending part of the premium on long volatility when the curve flattens keeps the income and limits the damage.

**Rules.** Slope = 1 - VIX/VIX3M. Hold SVXY in proportion to the slope, at most 35%. When the slope is negative hold up to 15% VIXY. A volatility target of 10% limits both.

**How it fails.** Overnight jumps from a steep curve, before the hedge is on.

| | |
|---|---|
| Code | [`hedged_volatility_carry`](../../src/quant101/strategies/volatility/s064_hedged_volatility_carry.py) |
| Universe | `vix_etp`: SVXY VIXY SPY |
| Helper series | VIX, VIX3M |
| Defaults | `full=0.1`, `target=0.1` |
| Neighbours tested | `full` 0.06, 0.15, `target` 0.07, 0.14 |
| Origin | Designed for this repository.  |
| Claimed effect | `vrp`: Implied volatility is priced above the volatility that follows |
| Lab, effect planted | Sharpe 1.09 after costs |
| Lab, placebo | Sharpe 0.06 (t = 1.0) |
| Lab verdict | pass, lift t = 69.0 |

<a id="s065"></a>

## 065 Correlation brake

**Why it might work.** Diversification fails when it is needed. Rising average correlation signals that one macro factor is taking over and that a balanced portfolio is less balanced than it looks.

**Rules.** Hold an inverse-volatility portfolio. Scale it by how low the 40-day average pairwise correlation is against its two-year range, between 40% and 130%. Weekly.

**How it fails.** Correlation can rise in rallies as well. It then cuts exposure for no reason.

| | |
|---|---|
| Code | [`correlation_brake`](../../src/quant101/strategies/volatility/s065_correlation_brake.py) |
| Universe | `core`: SPY EFA EEM VNQ IEF TLT LQD TIP GLD DBC |
| Defaults | `n=40`, `floor=0.4` |
| Neighbours tested | `n` 25, 60, `floor` 0.2, 0.7 |
| Origin | Designed for this repository.  |
| Claimed effect | `premium`: Every asset pays the same reward per unit of its long-run risk |
| Lab, effect planted | Sharpe 0.92 after costs |
| Lab, placebo | Sharpe -0.12 (t = -1.6) |
| Lab verdict | pass, lift t = 44.7 |
| Six-ETF check, 1999 to 2026 | grade C, 4 of 7 gates, Sharpe 0.25 (-0.03 to 0.53), max drawdown -42% |
