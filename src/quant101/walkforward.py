"""Walk-forward selection: what you would have earned by tuning on the past only."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .engine import run
from .market import Market
from .registry import Strategy
from .stats import pbo, sharpe
from .universe import UNIVERSES


def walk_forward(s: Strategy, m: Market, train_years: float = 3, test_years: float = 1) -> dict:
    """Each `test_years`, pick the parameter set with the best Sharpe over the last `train_years`.

    Returns the stitched out-of-sample excess return, the choices, the published defaults over
    the same dates, and the probability of backtest overfitting (PBO) of the parameter grid.
    """
    u = UNIVERSES[s.universe]
    sets = [{}, *s.neighbours()]
    x = pd.DataFrame({i: run(s.orders(m, **p), m, u).excess for i, p in enumerate(sets)}).dropna()
    train, test = int(train_years * m.ann), int(test_years * m.ann)
    if len(x) < train + test:
        raise ValueError(f"walk-forward needs {train + test} live days, found {len(x)}")
    parts, picks = [], []
    for t in range(train, len(x), test):
        past = x.iloc[t - train: t]
        best = int(np.argmax([sharpe(past[c], m.ann) for c in x]))
        parts.append(x[best].iloc[t: t + test])
        picks.append({"from": x.index[t].date(), "params": sets[best] or "defaults"})
    oos = pd.concat(parts)
    return {"oos": oos, "picks": pd.DataFrame(picks), "sharpe_oos": sharpe(oos, m.ann),
            "sharpe_defaults": sharpe(x[0].loc[oos.index], m.ann),
            "pbo": pbo(x)["pbo"] if x.shape[1] > 1 else float("nan")}
