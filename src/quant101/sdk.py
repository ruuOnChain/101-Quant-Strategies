"""Building blocks for strategies. Everything here is causal: row t uses rows <= t."""
from __future__ import annotations

import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view

from . import calendar
from .calendar import (
    day_of_month,
    days_left_in_month,
    is_opex_week,
    next_session,
    sessions_to_holiday,
    starts_period,
)
from .engine import Orders, PnL
from .market import Market
from .options import Leg, simulate
from .registry import strategy

__all__ = [
    "Leg", "Market", "Orders", "PnL", "band_state", "by_risk", "calendar", "cov_at", "day_of_month",
    "days_left_in_month", "equal", "erc_weights", "every", "expanding_months", "flat", "gross", "invvol",
    "is_opex_week", "latch", "long_short", "lookback", "next_session", "np", "on_sessions", "pd", "port_vol",
    "qp_weights", "rsi", "sessions_to_holiday", "simulate", "starts_period", "strategy", "target_vol", "to_frame",
    "top", "vol", "vote", "zscore",
]


def flat(m: Market) -> pd.DataFrame:
    return pd.DataFrame(0.0, m.index, m.symbols)


def to_frame(m: Market, **cols) -> pd.DataFrame:
    """Weights from named columns; symbols not mentioned are zero."""
    w = flat(m)
    for k, v in cols.items():
        w[k] = v
    return w.fillna(0.0)


def lookback(m: Market, n: int, skip: int = 0) -> pd.DataFrame:
    """Total return from n sessions ago to `skip` sessions ago."""
    return m.close.shift(skip) / m.close.shift(n) - 1


def vol(m: Market, n: int = 60) -> pd.DataFrame:
    """Annualised volatility, exponentially weighted with centre of mass n/2."""
    return m.ret.ewm(com=n / 2, min_periods=min(n, 40)).std() * np.sqrt(m.ann)


def zscore(x, n: int):
    r = x.rolling(n)
    return (x - r.mean()) / r.std().replace(0, np.nan)


def rsi(close: pd.DataFrame, n: int) -> pd.DataFrame:
    d = close.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, min_periods=n).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, min_periods=n).mean()
    return 100 * up / (up + dn).replace(0, np.nan)


def every(w: pd.DataFrame, freq: str) -> pd.DataFrame:
    """Trade only on the first session of each W/M/Q; positions drift in between."""
    return w.where(pd.Series(starts_period(w.index, freq), w.index), np.nan)


def latch(enter, leave):
    """1 from the bar `enter` fires until the bar `leave` fires (leave wins ties)."""
    s = enter.astype(float).where(enter.astype(bool))
    return s.mask(leave.astype(bool), 0.0).ffill().fillna(0.0)


def equal(mask: pd.DataFrame) -> pd.DataFrame:
    """Equal weight across True cells, fully invested when any cell is True."""
    x = mask.astype(float)
    return x.div(x.sum(axis=1).replace(0, np.nan), axis=0).fillna(0.0)


def gross(w: pd.DataFrame, total: float = 1.0) -> pd.DataFrame:
    """Scale each row to a gross exposure of `total`."""
    return w.div(w.abs().sum(axis=1).replace(0, np.nan), axis=0).fillna(0.0) * total


def top(score: pd.DataFrame, k: int, need: int | None = None) -> pd.DataFrame:
    """True for the k highest scores of each row, once `need` symbols have a score."""
    ok = score.notna().sum(axis=1) >= (need or k + 1)
    return score.rank(axis=1, ascending=False, method="first").le(k) & ok.to_numpy()[:, None]


def long_short(score: pd.DataFrame, frac: float = 0.2, need: int = 6) -> pd.DataFrame:
    """Dollar-neutral: long the best `frac`, short the worst, 100% gross."""
    n = score.notna().sum(axis=1)
    k = np.maximum(np.floor(n * frac), 1)
    r = score.rank(axis=1, method="first")
    hi, lo = r.gt(n - k, axis=0), r.le(k, axis=0)
    w = (hi.astype(float) - lo.astype(float)).div(2 * k, axis=0)
    return w.where(n >= need, 0.0).fillna(0.0)


def invvol(mask: pd.DataFrame, v: pd.DataFrame) -> pd.DataFrame:
    """Inverse-volatility weights across True cells, summing to one."""
    return gross((1 / v.clip(lower=0.01)).where(mask.astype(bool)))


def port_vol(m: Market, w: pd.DataFrame, n: int = 60) -> pd.Series:
    """Volatility today's weights would have had over the last n sessions."""
    r = m.ret.fillna(0.0).to_numpy()
    out = np.full(len(r), np.nan)
    if len(r) > n:
        win = sliding_window_view(r, n, axis=0)  # (T-n+1, N, n)
        out[n - 1:] = np.einsum("tin,ti->tn", win, w.fillna(0.0).to_numpy()[n - 1:]).std(axis=1, ddof=1)
    return pd.Series(out * np.sqrt(m.ann), w.index)


def target_vol(m: Market, w: pd.DataFrame, target: float = 0.10, n: int = 60, cap: float = 2.0) -> pd.DataFrame:
    """Scale to an ex-ante volatility, with gross exposure limited to `cap`."""
    k = target / port_vol(m, w, n).replace(0, np.nan)
    k = np.minimum(k, cap / w.abs().sum(axis=1).replace(0, np.nan))
    return w.mul(k, axis=0).fillna(0.0)


def vote(m: Market, lookbacks) -> pd.DataFrame:
    """Average sign of past returns over several lookbacks, in [-1, 1]."""
    return sum(np.sign(lookback(m, n)) for n in lookbacks) / len(lookbacks)


def cov_at(m: Market, t: int, n: int, cols) -> np.ndarray:
    """Annualised Ledoit-Wolf covariance (constant-correlation-free, identity target) at row t."""
    x = m.ret.iloc[t - n + 1: t + 1][cols].fillna(0.0).to_numpy()
    x = x - x.mean(axis=0)
    T, N = x.shape
    S = x.T @ x / T
    mu = np.trace(S) / N
    d2 = ((S - mu * np.eye(N)) ** 2).sum()
    b2 = min(((x**2).T @ (x**2) / T - S**2).sum() / T, d2)
    k = b2 / d2 if d2 > 0 else 1.0
    return ((1 - k) * S + k * mu * np.eye(N)) * m.ann


def expanding_months(m: Market, fn, warmup: int, freq: str = "M") -> pd.DataFrame:
    """Call fn(t, live_columns) at each period start and collect weights; other rows hold.

    `live_columns` are symbols with a full `warmup` of history at t.
    """
    w = pd.DataFrame(np.nan, m.index, m.symbols)
    c = m.close.notna().to_numpy()
    cols = np.array(m.symbols)
    for t in np.flatnonzero(starts_period(m.index, freq)):
        if t < warmup:
            continue
        live = cols[c[t - warmup] & c[t]]
        if len(live) == 0:
            continue
        x = fn(t, list(live))
        if x is not None:
            w.iloc[t] = 0.0
            w.loc[m.index[t], list(live)] = np.asarray(x, float)
    return w


def by_risk(m: Market, signal: pd.DataFrame, target: float = 0.10, cap: float = 2.0) -> pd.DataFrame:
    """Signals in [-1, 1] to weights: equal risk per asset, `target` volatility at full conviction."""
    v = vol(m).clip(lower=0.02)
    full = target_vol(m, gross(np.sign(signal) / v), target, cap=cap)
    return (full.abs() * signal).fillna(0.0)


def band_state(z, enter: float, leave: float, stop: float = np.inf) -> np.ndarray:
    """Mean-reversion position per column: +1 below -enter, -1 above +enter, flat inside `leave`."""
    z = np.asarray(z, float)
    s = np.zeros(z.shape)
    now = np.zeros(z.shape[1:])
    for t in range(len(z)):
        x = z[t]
        dead = ~np.isfinite(x) | (np.abs(x) > stop)
        now = np.where((now > 0) & (x > -leave) | (now < 0) & (x < leave) | dead, 0.0, now)
        now = np.where((now == 0) & ~dead & (np.abs(x) > enter), -np.sign(x), now)
        s[t] = now
    return s


def on_sessions(m: Market, want, weight: float = 1.0, symbol: str | None = None) -> Orders:
    """Hold exactly the sessions for which `want(dates)` is true, close to close.

    An order decided at close t fills at close t+1 and earns session t+2, so the rule is
    evaluated two scheduled sessions ahead. Only the published calendar is used.
    """
    ahead = next_session(next_session(m.index))
    w = flat(m)
    w[symbol or m.symbols[0]] = np.where(np.asarray(want(ahead), bool), weight, 0.0)
    return Orders(pd.DataFrame(np.nan, m.index, m.symbols), w)


def erc_weights(C: np.ndarray, budget: np.ndarray | None = None) -> np.ndarray:
    """Long-only weights whose risk contributions match `budget` (cyclical coordinate descent)."""
    n = len(C)
    b = np.full(n, 1 / n) if budget is None else budget / budget.sum()
    x = 1 / np.sqrt(np.diag(C))
    x /= np.sqrt(x @ C @ x)
    for _ in range(200):
        old = x.copy()
        for i in range(n):
            a = C[i] @ x - C[i, i] * x[i]
            x[i] = (-a + np.sqrt(a * a + 4 * C[i, i] * b[i])) / (2 * C[i, i])
        if np.abs(x - old).max() < 1e-9 * np.abs(x).max():
            break
    return x / x.sum()


def qp_weights(C: np.ndarray, mu: np.ndarray | None = None, cap: float = 1.0) -> np.ndarray:
    """Minimise x'Cx/2 - mu'x over 0 <= x <= cap, sum(x) = 1 (ADMM, one factorisation)."""
    n = len(C)
    mu = np.zeros(n) if mu is None else mu
    cap = max(cap, 1.0 / n)
    e = np.linalg.eigvalsh(C)
    rho = np.sqrt(max(e[0], 1e-3 * e[-1]) * e[-1])
    inv = np.linalg.inv(C + rho * np.eye(n))
    one = inv.sum(axis=1)
    z, d = np.full(n, 1 / n), np.zeros(n)
    for _ in range(2000):
        x = inv @ (mu + rho * (z - d))
        x += one * (1 - x.sum()) / one.sum()
        old, z = z, np.clip(1.6 * x - 0.6 * z + d, 0, cap)
        d += 1.6 * x - 0.6 * old - z
        if max(np.abs(x - z).max(), np.abs(z - old).max()) < 1e-7:
            break
    return z / z.sum()
