"""Four-horizon trend vote

Edge: No one knows the right trend speed in advance. Averaging several horizons removes that bet and
    turns the binary signal into a graded one, which cuts turnover and timing luck.
Rules: Average the sign of the 1, 3, 6 and 12-month returns. Position is proportional to the vote,
    equal risk per asset, 10% book volatility. Rebalance weekly.
Breaks: When all horizons agree just before a reversal, the position is at its largest at the worst
    time.
Source: classic | Hurst, Ooi & Pedersen (2017), A Century of Evidence on Trend-Following Investing
"""
from quant101.sdk import Market, by_risk, every, strategy, vote


@strategy("trend", "multi_asset", effect="trend", grid={"base": [15, 28], "steps": [3, 5]})
def signal(m: Market, base: int = 21, steps: int = 4):
    horizons = [base, base * 3, base * 6, base * 12, base * 18][:steps]
    return every(by_risk(m, vote(m, horizons)), "W")
