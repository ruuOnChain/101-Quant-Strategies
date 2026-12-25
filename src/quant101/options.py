"""Model-priced option strategies on SPY.

Historical option chains are rarely available, so prices come from Black-Scholes on an
implied-vol surface driven by VIX. This is an approximation and every strategy that
uses it is labelled MODEL-PRICED. If your source provides `IV_SKEW` or `IV_SMILE` series (linear
and quadratic vol multiplier in standardised moneyness), they replace the constants below. Without real quotes, treat
these results as a study of payoff shape, not as evidence of an edge.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.special import ndtr

from .engine import PnL
from .market import Market

ATM_TO_VIX = 0.90  # VIX is a variance-swap strike and sits above at-the-money vol
SKEW, SMILE = -0.20, 0.02  # vol multiplier per unit of standardised moneyness
HALF_SPREAD = 0.025  # of premium
FEE = 0.5e-4  # of notional per leg


def bs(kind: str, S, K, T, r, q, sigma):
    """Black-Scholes value and delta."""
    T = np.maximum(T, 1e-8)
    sd = np.maximum(sigma, 1e-4) * np.sqrt(T)
    d1 = (np.log(S / K) + (r - q) * T) / sd + sd / 2
    s = 1.0 if kind == "C" else -1.0
    disc, carry = np.exp(-r * T), np.exp(-q * T)
    return s * (S * carry * ndtr(s * d1) - K * disc * ndtr(s * (d1 - sd))), s * carry * ndtr(s * d1)


def surface(S, K, T, vix, skew=SKEW, smile=SMILE):
    atm = ATM_TO_VIX * vix
    z = np.clip(np.log(K / S) / (atm * np.sqrt(np.maximum(T, 1 / 252))), -3.5, 2.5)
    return atm * np.maximum(1 + skew * z + smile * z**2, 0.5)


def strike_for_delta(kind: str, delta: float, S, T, r, q, vix, skew=SKEW, smile=SMILE) -> float:
    """Strike whose absolute delta is `delta`, on a 0.25% grid."""
    grid = S * np.arange(0.60, 1.40, 0.0025)
    d = np.abs(bs(kind, S, grid, T, r, q, surface(S, grid, T, vix, skew, smile))[1])
    otm = grid <= S if kind == "P" else grid >= S
    return float(grid[otm][np.abs(d[otm] - delta).argmin()])


@dataclass(frozen=True)
class Leg:
    kind: str  # "P" or "C"
    qty: float  # per unit of NAV notional; negative = short
    delta: float | None = None
    moneyness: float | None = None  # strike / spot


def simulate(m: Market, legs: list[Leg], tenor: int = 21, stock: float = 0.0, hedge: bool = False,
             gate: pd.Series | None = None, symbol: str = "SPY") -> PnL:
    """Roll `legs` every `tenor` sessions, mark daily, hold cash at T-bills.

    `stock` is a constant SPY allocation. `hedge` trades SPY daily to flatten delta using
    the previous day's delta. `gate` (row t = known at close t) switches the option legs on
    for a cycle that opens at close t+1.
    """
    S, V = m.raw[symbol].to_numpy(), m.aux["VIX"].to_numpy() / 100
    tr = m.ret[symbol].fillna(0.0).to_numpy()
    r = m.rf.to_numpy() * m.ann
    q = m.divs[symbol].rolling(252, min_periods=1).sum().clip(0, 0.05).to_numpy()
    shape = np.column_stack([m.aux[name].fillna(default).to_numpy() if name in m.aux else np.full(len(S), default)
                             for name, default in (("IV_SKEW", SKEW), ("IV_SMILE", SMILE))])
    on = np.ones(len(S), bool) if gate is None else gate.reindex(m.index).fillna(False).to_numpy(bool)
    T = len(S)
    gross, cost, expo = m.rf.to_numpy().copy(), np.zeros(T), np.zeros(T)
    book: list[tuple[str, float, float]] = []  # kind, units, strike
    value, delta, left, hedge_w = 0.0, 0.0, 0, 0.0
    for t in range(1, T):
        if not np.isfinite(V[t]) or not np.isfinite(S[t]):
            continue
        ret = (1 - stock - hedge_w) * m.rf.iloc[t] + (stock + hedge_w) * tr[t]
        if book:
            left -= 1
            tau = left / 252
            new = d = 0.0
            for kind, units, K in book:
                if left == 0:
                    px = max(S[t] - K, 0.0) if kind == "C" else max(K - S[t], 0.0)
                    dl = 0.0
                else:
                    px, dl = bs(kind, S[t], K, tau, r[t], q[t], surface(S[t], K, tau, V[t], *shape[t]))
                new += units * float(px)
                d += units * float(dl) * S[t]
            pnl = new - value
            ret += pnl  # units are sized per NAV at the roll; intra-cycle NAV drift is second order
            value, delta = new, d
            if left == 0:
                book, value, delta = [], 0.0, 0.0
        if left == 0 and on[t - 1]:
            left, tau = tenor, tenor / 252
            for leg in legs:
                K = leg.moneyness * S[t] if leg.moneyness else strike_for_delta(
                    leg.kind, leg.delta, S[t], tau, r[t], q[t], V[t], *shape[t])
                units = leg.qty / S[t]
                px, dl = bs(leg.kind, S[t], K, tau, r[t], q[t], surface(S[t], K, tau, V[t], *shape[t]))
                book.append((leg.kind, units, K))
                value += units * float(px)
                delta += units * float(dl) * S[t]
                cost[t] += abs(units) * float(px) * HALF_SPREAD + abs(leg.qty) * FEE
        if hedge:
            cost[t] += abs(-delta - hedge_w) * 1e-4
            hedge_w = -delta
        gross[t] = ret
        expo[t] = sum(abs(x[1]) for x in book) * S[t] + stock
    ix = m.index
    return PnL(pd.Series(gross, ix), pd.Series(cost, ix), pd.Series(expo, ix))
