"""Hidden Markov market regimes

Edge: Bull and bear markets differ more in volatility than in mean, and volatility reveals the state
    quickly. A two-state model turns that into a probability instead of a guess.
Rules: Fit a two-state Gaussian hidden Markov model to all past daily returns, refitted every year.
    Filter forward only. Hold stocks in proportion to the probability of the calmer state,
    Treasuries for the rest. Trade when the weight moves by more than 10%.
Breaks: Sudden shocks from a calm state: the filter needs several bad days to change its mind.
Source: adapted | Hamilton (1989), A New Approach to the Economic Analysis of Nonstationary Time
    Series
"""
import numpy as np
import pandas as pd

from quant101.sdk import Market, starts_period, strategy, to_frame


def _forward(x, mu, var, A, p):
    """Filtered state probabilities and one-step likelihoods, two states, plain floats for speed."""
    dens = np.exp(-((x[:, None] - mu) ** 2) / (2 * var)) / np.sqrt(2 * np.pi * var) + 1e-300
    (a, b), (c, d) = A.tolist()
    p0, p1 = p
    out, lik = np.empty((len(x), 2)), np.empty(len(x))
    for t, (f0, f1) in enumerate(dens.tolist()):
        q0, q1 = (p0 * a + p1 * c) * f0, (p0 * b + p1 * d) * f1
        s = q0 + q1
        p0, p1 = q0 / s, q1 / s
        out[t] = p0, p1
        lik[t] = s
    return out, lik, dens


def _fit(x, start, steps):
    mu, var, A = start
    for _ in range(steps):
        f, lik, dens = _forward(x, mu, var, A, (0.5, 0.5))
        beta = np.empty_like(f)
        b0 = b1 = 1.0
        (a, b), (c, d) = A.tolist()
        D, L = dens.tolist(), lik.tolist()
        beta[-1] = 1.0
        for t in range(len(x) - 2, -1, -1):
            g0, g1 = D[t + 1][0] * b0, D[t + 1][1] * b1
            b0, b1 = (a * g0 + b * g1) / L[t + 1], (c * g0 + d * g1) / L[t + 1]
            beta[t] = b0, b1
        post = f * beta
        post /= post.sum(axis=1, keepdims=True)
        xi = (f[:-1, :, None] * A * (dens[1:] * beta[1:])[:, None, :] / lik[1:, None, None]).sum(axis=0)
        A = xi + np.eye(2) * 20 + 0.2  # a prior that states last weeks, not days
        A = A / A.sum(axis=1, keepdims=True)
        n = post.sum(axis=0)
        mu = (post * x[:, None]).sum(axis=0) / n
        var = np.maximum((post * (x[:, None] - mu) ** 2).sum(axis=0) / n, 1e-8)
    return mu, var, A


@strategy("learning", "spy_ief", effect="regime", grid={"steps": [5, 20], "smooth": [1, 10]})
def signal(m: Market, steps: int = 10, smooth: int = 3, warm: int = 504):
    r = m.ret["SPY"].fillna(0.0).to_numpy()
    calm, model = np.full(len(r), np.nan), None
    refits = [t for t in np.flatnonzero(starts_period(m.index, "Y")) if t >= warm]
    for t0, t1 in zip(refits, refits[1:] + [len(r)]):
        x = r[: t0 + 1]
        if model is None:
            v = x.var()
            model = np.array([5e-4, -5e-4]), np.array([0.5 * v, 2.5 * v]), np.array([[0.98, 0.02], [0.04, 0.96]])
        model = _fit(x, model, steps)
        prob = _forward(r[:t1], *model, (0.5, 0.5))[0]
        calm[t0:t1] = prob[t0:t1, int(np.argmin(model[1]))]
    p = pd.Series(calm, m.index).ewm(span=smooth).mean().where(np.isfinite(calm))
    return to_frame(m, SPY=p, IEF=1 - p)
