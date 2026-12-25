"""Month-end duration demand

Edge: Bond indices lengthen at month-end when new issues enter and old ones drop out. Index funds
    buy long bonds on the same days.
Rules: Hold long Treasuries during the last five sessions of the month. Cash otherwise.
Breaks: Heavy issuance or a policy meeting in the window.
Source: adapted | Hartley & Schwarz (2019), Predictable End-of-Month Treasury Returns
"""
from quant101.sdk import Market, days_left_in_month, on_sessions, strategy


@strategy("seasonality", "tlt", effect="month_end_bonds", grid={"days": [3, 7]})
def signal(m: Market, days: int = 5):
    return on_sessions(m, lambda d: days_left_in_month(d) < days)
