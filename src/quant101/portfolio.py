"""Combine strategies. Weights at any date use only returns that were already known."""
from __future__ import annotations

from collections.abc import Mapping

import numpy as np
import pandas as pd

from .calendar import starts_period
from .engine import Result
from .sdk import erc_weights

METHODS = ("equal", "invvol", "erc")


def excess_table(results: Mapping[str, Result]) -> pd.DataFrame:
    """Daily excess returns, one column per strategy, NaN before a strategy first trades."""
    return pd.DataFrame({k: r.excess for k, r in results.items()}).sort_index()


def combine(results: Mapping[str, Result] | pd.DataFrame, method: str = "erc", lookback: int = 252,
            target: float | None = None, max_leverage: float = 3.0) -> tuple[pd.Series, pd.DataFrame]:
    """Monthly reweighted portfolio of strategies: (excess returns, weights).

    A strategy joins after `lookback` days of its own history. `target` scales the total to an
    annual volatility. Costs of moving capital between strategies are not modelled.
    """
    if method not in METHODS:
        raise ValueError(f"method must be one of {METHODS}")
    x = results if isinstance(results, pd.DataFrame) else excess_table(results)
    ann = 365 if len(x) > 1 and (x.index.day_of_week >= 5).any() else 252
    w = pd.DataFrame(np.nan, x.index, x.columns)
    v = x.to_numpy()
    for t in np.flatnonzero(starts_period(x.index, "M")):
        if t < lookback:
            continue
        past = v[t - lookback + 1: t + 1]
        ok = np.isfinite(past).all(axis=0) & (np.nan_to_num(past).std(axis=0) > 1e-7)
        k = np.zeros(len(ok))
        if ok.any():
            C = np.atleast_2d(np.cov(past[:, ok].T)) * ann
            C = 0.8 * C + 0.2 * np.diag(np.diag(C))  # shrink correlations toward zero
            if method == "erc":
                k[ok] = erc_weights(C)
            else:
                raw = 1 / np.sqrt(np.diag(C)) if method == "invvol" else np.ones(ok.sum())
                k[ok] = raw / raw.sum()
            if target:
                k[ok] *= min(target / np.sqrt(k[ok] @ C @ k[ok]), max_leverage)
        w.iloc[t] = k
    w = w.ffill()
    port = (w.shift(1) * x.fillna(0.0)).sum(axis=1).where(w.shift(1).abs().sum(axis=1) > 0).dropna()
    return port, w
