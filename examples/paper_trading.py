"""Signal, plan, submit. Everything stays in memory."""
from quant101 import load_market
from quant101.execution import PaperBroker, latest_signal, plan

KEY, UNIVERSE = "volatility_managed_equity", "spy"

market = load_market(UNIVERSE)
broker = PaperBroker(cash=100_000, prices=market.raw.iloc[-1].to_dict())
signal = latest_signal(KEY)
print(f"{signal.strategy}, decided at the close of {signal.asof.date()}")
if signal.at_open is None:
    print("no order today")
else:
    for ticket in plan(signal.at_open, broker, max_gross=1.5):
        print(f"{ticket.symbol} {ticket.quantity:+.0f} at about {ticket.price:.2f} ({ticket.notional:,.0f})")
        broker.submit(ticket)
print(f"equity {broker.equity():,.2f}, positions {broker.positions()}")
