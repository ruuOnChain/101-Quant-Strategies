"""Option-expiry week

Edge: As monthly options expire, dealers who are short stock as a hedge buy it back. Large caps with
    active options have drifted up in that week.
Rules: Hold the index during the week of the third Friday. Cash otherwise.
Breaks: Weekly and daily options have spread expiry flows over the whole month.
Source: classic | Stivers & Sun (2013), Returns and Option Activity over the Option-Expiration Week
"""
from quant101.sdk import Market, is_opex_week, on_sessions, strategy


@strategy("seasonality", "spy", effect="opex", grid={"skip_monday": [True]})
def signal(m: Market, skip_monday: bool = False):
    return on_sessions(m, lambda d: is_opex_week(d) & ~(skip_monday & (d.day_of_week == 0)))
