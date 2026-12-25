"""VIX curve carry

Edge: Buyers of crash insurance pay up, so VIX futures usually trade above spot and decay toward it.
    Being short volatility while the curve slopes up collects that decay.
Rules: Hold SVXY at 40% while VIX/VIX3M is below 0.94, leave above 0.98. Never short VIXY.
Breaks: 5 February 2018: short-volatility funds lost most of their value in one evening. The curve
    gave no warning.
Source: adapted | Simon & Campasano (2014), The VIX Futures Basis
"""
from quant101.sdk import Market, latch, strategy, to_frame


@strategy("volatility", "vix_etp", effect="vrp", grid={"enter": [0.90, 0.97], "size": [0.25, 0.6]})
def signal(m: Market, enter: float = 0.94, size: float = 0.4):
    curve = m.aux["VIX"] / m.aux["VIX3M"]
    return to_frame(m, SVXY=latch(curve < enter, curve > enter + 0.04) * size)
