"""Online expert weighting

Edge: Which rule works best changes over time. Multiplicative weights are a learning rule with a
    proven bound: in the long run it does nearly as well as the best expert, without knowing which
    one that is.
Rules: Six experts: trend at three speeds, reversal at two speeds, and equal-risk long. Each month
    multiply an expert's weight by exp(rate x its risk-scaled return), then mix 5% back to equal.
    Hold the weighted average book. Weekly.
Breaks: Regimes that change as fast as it learns. It then always follows the last winner.
Source: adapted | Freund & Schapire (1997), Hedge algorithm, applied to simple trading rules
"""
import numpy as np
import pandas as pd

from quant101.sdk import Market, every, gross, lookback, starts_period, strategy, target_vol, vol


@strategy("learning", "multi_asset", effect="trend", grid={"rate": [0.5, 2.0], "mix": [0.02, 0.15]})
def signal(m: Market, rate: float = 1.0, mix: float = 0.05):
    risk = vol(m).clip(lower=0.02)
    long_all = pd.DataFrame(1.0, m.index, m.symbols).where(m.close.notna())
    rules = [np.sign(lookback(m, n)) for n in (42, 126, 252)] + [-np.sign(lookback(m, n)) for n in (5, 21)] + [long_all]
    books = [gross(r / risk) for r in rules]
    # A book set at close t is filled at the next open; score it from close t+1 onward.
    r = m.ret.fillna(0.0)
    pay = np.column_stack([(b.shift(2) * r).sum(axis=1) for b in books])
    noise = pd.DataFrame(pay).ewm(halflife=126, min_periods=60).std().replace(0, np.nan).to_numpy()
    pay = np.nan_to_num(pay / (noise * np.sqrt(21)))
    month = starts_period(m.index, "M")
    w, last = np.full(len(books), 1 / len(books)), 0
    out = np.zeros((len(r), len(books)))
    for t in range(len(r)):
        if month[t]:
            w = w * np.exp(rate * np.clip(pay[last + 1: t + 1].sum(axis=0), -2, 2))
            w = (1 - mix) * w / w.sum() + mix / len(w)
            last = t
        out[t] = w
    book = sum(b.mul(out[:, i], axis=0) for i, b in enumerate(books))
    full = target_vol(m, books[-1], 0.08)
    return every(book.mul(full.abs().sum(axis=1), axis=0).fillna(0.0), "W")
