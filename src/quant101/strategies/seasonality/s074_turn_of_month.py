"""Turn of the month

Edge: Salaries, pension contributions and fund inflows arrive around month-end and are invested
    within days.
Rules: Hold the index on the last session of the month and the first three of the next one. Cash
    otherwise.
Breaks: A bear market does not stop for the calendar. The effect has weakened since it became
    famous.
Source: classic | Lakonishok & Smidt (1988); McConnell & Xu (2008)
"""
from quant101.sdk import Market, day_of_month, days_left_in_month, on_sessions, strategy


@strategy("seasonality", "spy", effect="turn_of_month", grid={"before": [2, 4], "after": [2, 4]})
def signal(m: Market, before: int = 1, after: int = 3):
    return on_sessions(m, lambda d: (days_left_in_month(d) < before) | (day_of_month(d) <= after))
