# From signal to orders

quant101 stops at the order ticket. It never connects to a broker. You implement four methods for your venue:

```python
class MyBroker:
    def equity(self) -> float: ...
    def positions(self) -> dict[str, float]: ...   # symbol -> quantity
    def price(self, symbol: str) -> float: ...
    def submit(self, ticket) -> None: ...          # ticket.symbol, ticket.quantity
```

Then:

```python
from quant101.execution import latest_signal, plan

signal = latest_signal("dual_momentum", source="csv:my_data")
if signal.at_open is not None:                     # None means: no order today
    for ticket in plan(signal.at_open, broker, max_gross=1.0):
        print(ticket)                              # look before you submit
```

`plan` puts sells first and skips small trades. It refuses, instead of guessing, when prices or equity are unusable or when targets are above `max_gross`.
Positions in symbols the strategy does not know are left alone.

[`examples/paper_trading.py`](../examples/paper_trading.py) runs this from start to finish with the built-in `PaperBroker`.

## Before real money

1. **Paper trade first** for weeks, not days. Compare fills with the assumed open.
2. **Check that the data is complete.** `signal.asof` must be the session you expect. Stale data gives a confident and wrong signal.
3. **Monthly strategies signal once.** If you miss the order day, `at_open` is `None` until next month. Store the last targets yourself.
4. **Set limits outside the strategy:** position size, daily loss, and a way to stop everything.
5. **Keep keys out of the repository,** and use keys that cannot withdraw.

This is a research library. Whether, what and how much to trade is your decision and your responsibility.
