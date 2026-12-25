"""Tradable universes, helper series and per-asset trading costs.

Costs are one-way, in basis points of traded notional, and stand for commission,
half-spread and slippage together. They are deliberately not best-case numbers.
"""
from __future__ import annotations

from dataclasses import dataclass, field

SECTORS = "XLK XLF XLV XLE XLI XLY XLP XLU XLB".split()
COUNTRIES = (
    "EWJ EWG EWU EWC EWA EWH EWS EWZ EWY EWT EWW EWP EWI EWQ EWL EWD EWN EWO EWK EWM"
).split()
MULTI_ASSET = "SPY IWM EFA EEM VNQ IEF TLT LQD HYG TIP GLD SLV DBC UUP FXE FXY".split()
CORE = "SPY EFA EEM VNQ IEF TLT LQD TIP GLD DBC".split()
BONDS = "SHY IEI IEF TLT LQD HYG TIP MBB EMB AGG".split()
TREASURIES = "SHY IEI IEF TLT".split()
STYLES = "IVW IVE IWF IWD IWM IJH MTUM QUAL USMV VLUE".split()
INDEX = "SPY QQQ IWM DIA".split()

# Firms that were already large in the mid-2000s, laggards included on purpose.
# Companies that were acquired or went bankrupt are missing, so
# absolute returns are flattered. Judge these strategies against the equal-weight
# benchmark of the same list, never against zero.
SECTOR_OF = {
    **dict.fromkeys("AAPL MSFT INTC CSCO IBM ORCL QCOM TXN HPQ AMAT ADBE XRX MU".split(), "Tech"),
    **dict.fromkeys("GE BA CAT MMM HON UNP UPS FDX LMT GD DE EMR".split(), "Industrial"),
    **dict.fromkeys("XOM CVX COP SLB OXY HAL".split(), "Energy"),
    **dict.fromkeys("JPM BAC C WFC GS MS AIG AXP USB BK MET ALL".split(), "Financial"),
    **dict.fromkeys("JNJ PFE MRK LLY ABT BMY AMGN MDT GILD UNH CVS".split(), "Health"),
    **dict.fromkeys("PG KO PEP WMT COST MO CL KMB TGT".split(), "Staples"),
    **dict.fromkeys("AMZN HD LOW MCD SBUX NKE DIS F EBAY".split(), "Consumer"),
    **dict.fromkeys("T VZ CMCSA SO DUK EXC AEP".split(), "Utility"),
    **dict.fromkeys("NEM FCX IP WY SPG".split(), "Materials"),
}
STOCKS = list(SECTOR_OF)
CRYPTO = "BTC ETH BNB XRP ADA LTC LINK BCH ETC TRX XLM DOGE SOL AVAX DOT UNI".split()

# Helper series. Vendor-neutral names; yields are in percent (4.25 means 4.25%).
AUX = "VIX VIX3M VVIX SKEW UST3M UST5Y UST10Y UST30Y".split()


@dataclass(frozen=True)
class Universe:
    symbols: list[str]
    benchmark: str = "EW"  # "EW" = equal weight of the universe, otherwise a ticker
    cost_bps: float = 3.0
    overrides: dict[str, float] = field(default_factory=dict)
    perp: bool = False
    roles: bool = False  # strategies refer to these symbols by name, so all must be present

    @property
    def ann(self) -> int:
        return 365 if self.perp else 252

    def cost(self, symbol: str) -> float:
        return self.overrides.get(symbol, self.cost_bps)


_ETF_COST = {
    "SPY": 1.0, "QQQ": 1.0, "IWM": 1.5, "DIA": 1.5, "TLT": 1.5, "IEF": 1.5, "SHY": 1.5,
    "GLD": 1.5, "LQD": 2.0, "HYG": 2.0, "EEM": 2.5, "EFA": 2.0,
    "VIXY": 10.0, "SVXY": 10.0, "USL": 20.0, "USO": 4.0, "DBC": 5.0,
    "FXE": 4.0, "FXY": 4.0, "UUP": 4.0, "EMB": 3.0,
}


def _etf(symbols: list[str], benchmark: str = "EW", base: float = 3.0, roles: bool = False) -> Universe:
    return Universe(symbols, benchmark, base, _ETF_COST, roles=roles)


UNIVERSES: dict[str, Universe] = {
    "multi_asset": _etf(MULTI_ASSET),
    "core": _etf(CORE),
    "sectors": _etf(SECTORS, base=2.5),
    "countries": _etf(COUNTRIES, base=6.0),
    "bonds": _etf(BONDS),
    "treasuries": _etf(TREASURIES, roles=True),
    "styles": _etf(STYLES),
    "index": _etf(INDEX, "SPY"),
    "spy": _etf(["SPY"], "SPY", roles=True),
    "spy_ief": _etf(["SPY", "IEF"], "SPY", roles=True),
    "stock_bond": _etf(["SPY", "TLT"], "EW", roles=True),
    "sixty_forty": _etf(["SPY", "IEF", "TLT", "GLD"], "EW", roles=True),
    "credit": _etf(["HYG", "LQD", "IEF", "SPY"], "EW", roles=True),
    "inflation": _etf(["TIP", "IEF"], "EW", roles=True),
    "gold_silver": _etf(["GLD", "SLV"], "EW", roles=True),
    "oil": _etf(["USO", "USL"], "EW", roles=True),
    "gold_tips": _etf(["GLD", "TIP", "IEF"], "GLD", roles=True),
    "tlt": _etf(["TLT"], "TLT", roles=True),
    "vix_etp": _etf(["SVXY", "VIXY", "SPY"], "SPY", roles=True),
    "stocks": Universe(STOCKS, "EW", 5.0),
    "crypto": Universe(CRYPTO, "EW", 7.0, {"BTC": 5.0, "ETH": 5.0}, perp=True),
    "btc": Universe(["BTC"], "BTC", 5.0, perp=True, roles=True),
    "btc_eth": Universe(["BTC", "ETH"], "EW", 5.0, perp=True, roles=True),
}
