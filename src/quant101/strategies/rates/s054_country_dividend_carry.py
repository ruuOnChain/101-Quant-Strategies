"""Country dividend carry

Edge: The dividend yield is the carry of an equity index. Countries with high yields are cheap or
    unloved, and both have paid on average.
Rules: Trailing 12-month dividend yield of each country fund. Long the top quarter, short the bottom
    quarter. Rebalance quarterly.
Breaks: Yield traps: a high trailing yield just before the dividend is cut.
Source: adapted | Koijen, Moskowitz, Pedersen & Vrugt (2018), Carry; trailing instead of implied
    yields
"""
from quant101.sdk import Market, every, long_short, strategy


@strategy("rates", "countries", effect="yield", grid={"frac": [0.15, 0.35], "n": [504, 756]})
def signal(m: Market, frac: float = 0.25, n: int = 252):
    paid = m.divs.rolling(n).sum().where(m.close.shift(n).notna()) * 252 / n
    return every(long_short(paid.where(paid > 0), frac), "Q")
