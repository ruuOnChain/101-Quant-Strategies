"""Pre-holiday session

Edge: Short sellers and market makers reduce risk before a market holiday. Their covering lifts
    prices on light volume.
Rules: Hold the index only on the session before a scheduled exchange holiday.
Breaks: About nine trades a year. The total return is small even when the effect is real.
Source: classic | Ariel (1990), High Stock Returns before Holidays
"""
from quant101.sdk import Market, on_sessions, sessions_to_holiday, strategy


@strategy("seasonality", "spy", effect="pre_holiday", grid={"days": [2, 3]})
def signal(m: Market, days: int = 1):
    return on_sessions(m, lambda d: sessions_to_holiday(d) < days)
