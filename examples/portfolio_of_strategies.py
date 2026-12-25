"""Combine strategies that fail at different times. Uses the synthetic market unless you set SOURCE."""
from quant101 import UNIVERSES, get, load_market, run
from quant101.portfolio import combine, excess_table
from quant101.stats import sharpe

SOURCE = None  # for example "csv:my_data"
PICKS = ["multi_horizon_vote", "equal_risk_contribution", "rsi2_pullback", "turn_of_month"]

results = {}
for key in PICKS:
    s = get(key)
    market = load_market(s.universe, SOURCE)
    results[key] = run(s.orders(market), market, UNIVERSES[s.universe])

print(excess_table(results).corr().round(2), "\n")
for method in ("equal", "invvol", "erc"):
    returns, weights = combine(results, method, target=0.10)
    print(f"{method:7s} Sharpe {sharpe(returns):5.2f}  volatility {returns.std() * 252**0.5:.1%}")
