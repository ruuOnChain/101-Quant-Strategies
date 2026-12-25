"""Credit carry with a trend gate

Edge: High-yield bonds pay a spread for default and liquidity risk. Losses arrive in clusters that
    start slowly, so a trend gate keeps most of the carry and skips most of the damage.
Rules: Hold HYG while its ratio to IEF is above its own 100-day average, otherwise IEF. Require two
    closes in a row. Checked daily.
Breaks: Gaps in March 2020, when spreads widened faster than any average.
Source: adapted | Credit momentum on fund ratios
"""
from quant101.sdk import Market, latch, strategy, to_frame


@strategy("rates", "credit", effect="trend", grid={"n": [60, 150], "confirm": [1, 5]})
def signal(m: Market, n: int = 100, confirm: int = 2):
    ratio = m.close["HYG"] / m.close["IEF"]
    ma = ratio.rolling(n).mean()
    up = (ratio > ma).astype(float).rolling(confirm).min() == 1
    down = (ratio <= ma).astype(float).rolling(confirm).min() == 1
    on = latch(up, down)
    return to_frame(m, HYG=on, IEF=(1 - on).where(ma.notna(), 0.0))
