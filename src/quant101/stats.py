"""Performance and inference. Sharpe ratios are on excess returns over T-bills."""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import kurtosis, norm, skew

EULER = 0.5772156649


def sharpe(x, ann: int = 252) -> float:
    x = np.asarray(x, float)
    s = x.std(ddof=1) if len(x) > 2 else 0.0
    return float(x.mean() / s * np.sqrt(ann)) if s > 1e-12 else 0.0


def drawdown(total: pd.Series) -> pd.Series:
    eq = (1 + total).cumprod()
    return eq / np.maximum(eq.cummax(), 1.0) - 1


def summary(net: pd.Series, excess: pd.Series, ann: int = 252) -> dict[str, float]:
    """`net` is total return, `excess` is return over cash, both on the live window."""
    if len(excess) < 30:
        return {}
    yrs = len(net) / ann
    eq = float((1 + net).prod())
    cagr = max(eq, 0.0) ** (1 / yrs) - 1
    down = np.sqrt((np.minimum(excess, 0) ** 2).mean() * ann)
    mdd = float(drawdown(net).min())
    month = (1 + net).groupby(net.index.to_period("M")).prod() - 1
    return {
        "years": yrs, "cagr": cagr, "vol": float(excess.std() * np.sqrt(ann)), "sharpe": sharpe(excess, ann),
        "sortino": float(excess.mean() * ann / down) if down > 0 else 0.0, "max_dd": mdd,
        "calmar": cagr / -mdd if mdd < 0 else 0.0, "skew": float(skew(month)), "worst_month": float(month.min()),
        "pct_pos_months": float((month > 0).mean()),
    }


def psr(x, sr0: float = 0.0) -> float:
    """Probabilistic Sharpe ratio: P(true SR > sr0). `sr0` is per period, not annualised."""
    x = np.asarray(x, float)
    s = x.std(ddof=1)
    if len(x) < 30 or s < 1e-12:
        return 0.0
    sr = x.mean() / s
    v = 1 - skew(x) * sr + (kurtosis(x, fisher=False) - 1) / 4 * sr**2
    return float(norm.cdf((sr - sr0) * np.sqrt(len(x) - 1) / np.sqrt(max(v, 1e-9))))


def expected_max_sharpe(sr_var: float, trials: int) -> float:
    """Sharpe the best of `trials` skill-less strategies is expected to show."""
    if trials < 2:
        return 0.0
    z = (1 - EULER) * norm.ppf(1 - 1 / trials) + EULER * norm.ppf(1 - 1 / (trials * np.e))
    return float(np.sqrt(sr_var) * z)


def deflated_sharpe(x, sr_var: float, trials: int) -> float:
    """Bailey & Lopez de Prado (2014): PSR against the best-of-many-trials hurdle."""
    return psr(x, expected_max_sharpe(sr_var, trials))


def bootstrap_sharpe(x, ann: int = 252, n: int = 1000, block: int = 21, seed: int = 7, q=(0.05, 0.95)):
    """Stationary block bootstrap (Politis & Romano) interval for the annual Sharpe."""
    x = np.asarray(x, float)
    T = len(x)
    if T < 60:
        return float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    new = rng.random((T, n)) < 1 / block
    new[0] = True
    start = rng.integers(0, T, (T, n))
    row = np.arange(T)[:, None]
    last = np.maximum.accumulate(np.where(new, row, 0), axis=0)
    idx = (np.take_along_axis(start, last, 0) + row - last) % T
    s = x[idx]
    sd = s.std(axis=0, ddof=1)
    sr = np.where(sd > 1e-12, s.mean(axis=0) / np.maximum(sd, 1e-12), 0) * np.sqrt(ann)
    lo, hi = np.quantile(sr, q)
    return float(lo), float(hi)


def alpha_beta(y: pd.Series, x: pd.Series, ann: int = 252, lags: int = 10) -> dict[str, float]:
    """OLS of y on x with Newey-West errors: annual alpha, its t-stat, beta."""
    d = pd.concat([y, x], axis=1).dropna().to_numpy()
    if len(d) < 60:
        return {"alpha": 0.0, "alpha_t": 0.0, "beta": 0.0}
    X = np.column_stack([np.ones(len(d)), d[:, 1]])
    XtX = np.linalg.pinv(X.T @ X)
    b = XtX @ X.T @ d[:, 0]
    u = X * (d[:, 0] - X @ b)[:, None]
    S = u.T @ u
    for lag in range(1, lags + 1):
        g = u[lag:].T @ u[:-lag]
        S += (1 - lag / (lags + 1)) * (g + g.T)
    se = np.sqrt(max((XtX @ S @ XtX)[0, 0], 1e-30))
    t = b[0] / se if abs(b[0]) > 1e-15 else 0.0
    return {"alpha": float(b[0] * ann), "alpha_t": float(t), "beta": float(b[1])}


def pbo(returns: pd.DataFrame, blocks: int = 12) -> dict[str, float]:
    """Probability of backtest overfitting by combinatorially symmetric cross-validation.

    Pick the best column on half of the time blocks, look up its rank on the other half,
    and repeat for every split. PBO is how often the winner lands below the median.
    """
    from itertools import combinations

    R = returns.dropna().to_numpy()
    parts = np.array_split(np.arange(len(R)), blocks)
    n = np.array([len(p) for p in parts], float)
    s1 = np.array([R[p].sum(0) for p in parts])
    s2 = np.array([(R[p] ** 2).sum(0) for p in parts])

    def sr(idx):
        k = n[idx].sum()
        mu = s1[idx].sum(0) / k
        return mu / np.sqrt(np.maximum(s2[idx].sum(0) / k - mu**2, 1e-18))

    ranks, ins, oos = [], [], []
    for a in combinations(range(blocks), blocks // 2):
        a = list(a)
        b = [i for i in range(blocks) if i not in a]
        si, so = sr(a), sr(b)
        w = int(si.argmax())
        ranks.append((so < so[w]).mean())
        ins.append(si[w])
        oos.append(so[w])
    ranks = np.array(ranks)
    k = np.sqrt(252)
    return {"pbo": float((ranks < 0.5).mean()), "median_oos_rank": float(np.median(ranks)),
            "in_sample": float(np.mean(ins) * k), "out_of_sample": float(np.mean(oos) * k)}
