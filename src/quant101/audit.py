"""The look-ahead audit and the seven gates every strategy is graded on."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .engine import Orders, PnL, benchmark, run
from .market import Market
from .registry import Strategy
from .stats import alpha_beta, bootstrap_sharpe, deflated_sharpe, sharpe, summary
from .universe import UNIVERSES

# Written before the first backtest was run. Changing a gate means re-grading everyone.
GATES = {
    "profit": "Net Sharpe is positive after costs, financing and borrow",
    "significant": "Lower end of the 90% block-bootstrap Sharpe interval is above zero",
    "stable": "Sharpe is positive in both halves of the sample",
    "cost_proof": "Sharpe stays positive when trading costs triple",
    "robust": "At least 80% of neighbouring parameter sets have a positive Sharpe",
    "alpha": "Newey-West t-stat of alpha against the passive benchmark is above 1.96",
    "deflated": "Deflated Sharpe ratio is above 0.95 given every configuration tried",
}


def grade(gates: dict[str, bool]) -> str:
    """A: all seven. B: at least five. C: makes money but fails too much. F: loses to cash."""
    if not gates["profit"]:
        return "F"
    n = sum(gates.values())
    return "A" if n == 7 else "B" if n >= 5 else "C"


def _frames(x) -> list[pd.DataFrame]:
    if isinstance(x, PnL):
        return [pd.DataFrame({"gross": x.gross, "cost": x.cost})]
    if isinstance(x, Orders):
        return [x.open] + ([x.close] if x.close is not None else [])
    return [x]


def lookahead_violations(s: Strategy, m: Market, cuts: int = 4, tail: int = 25, seed: int = 0) -> list[str]:
    """Recompute signals on truncated history. Any change in the past is a leak."""
    full = _frames(s.orders(m))
    rng = np.random.default_rng(seed)
    T = len(m.index)
    bad = []
    for cut in sorted(rng.integers(int(T * 0.45), T - 1, cuts)):
        for a, b in zip(full, _frames(s.orders(m.until(m.index[cut])))):
            x = a.iloc[cut + 1 - tail: cut + 1].fillna(-99.0).to_numpy(float)
            y = b.iloc[-tail:].fillna(-99.0).to_numpy(float)
            if x.shape != y.shape or not np.allclose(x, y, atol=1e-7, rtol=1e-6):
                bad.append(f"{s.id:03d} {s.slug}: history changes when data after {m.index[cut].date()} is hidden")
    return bad


def evaluate(s: Strategy, m: Market) -> dict:
    """Everything except the deflated Sharpe, which needs the whole collection."""
    u = UNIVERSES[s.universe]
    orders = s.orders(m)
    base = run(orders, m, u)
    x = base.excess
    if len(x) < 252:
        raise RuntimeError(f"{s.id:03d} {s.slug}: only {len(x)} live days")
    net = base.net.loc[x.index]
    by_cost = {k: sharpe(run(orders, m, u, cost_mult=k).excess, m.ann) for k in (0, 2, 3)}
    near = [sharpe(run(s.orders(m, **p), m, u).excess, m.ann) for p in s.neighbours()]
    bench = benchmark(m, u).loc[x.index]
    lo, hi = bootstrap_sharpe(x, m.ann)
    half = len(x) // 2
    ab = alpha_beta(x, bench, m.ann)
    sr = sharpe(x, m.ann)
    drag = float(base.cost.loc[x.index].mean() * m.ann)
    out = {
        "id": s.id, "slug": s.slug, "name": s.name, "family": s.family, "universe": s.universe, "origin": s.origin,
        "effect": s.effect,
        "start": str(x.index[0].date()), "end": str(x.index[-1].date()),
        **summary(net, x, m.ann),
        "sharpe_gross": by_cost[0], "sharpe_2x": by_cost[2], "sharpe_3x": by_cost[3],
        "sharpe_h1": sharpe(x.iloc[:half], m.ann), "sharpe_h2": sharpe(x.iloc[half:], m.ann),
        "ci_lo": lo, "ci_hi": hi, "bench_sharpe": sharpe(bench, m.ann), **ab,
        "turnover": float(base.turnover.loc[x.index].mean() * m.ann), "cost_drag": drag,
        "exposure": float(base.gross_exposure.loc[x.index].mean()),
        "neighbours": len(near), "near_median": float(np.median(near)) if near else sr,
        "near_positive": float(np.mean(np.array(near) > 0)) if near else float(sr > 0),
    }
    return {"row": out, "excess": x, "net": net, "bench": bench, "near": near}


def finalise(rows: list[dict], excess: dict[int, pd.Series], near: dict[int, list[float]]) -> pd.DataFrame:
    """Apply the gates. Trials = every configuration run, neighbours included."""
    df = pd.DataFrame(rows).set_index("id").sort_index()
    ann = {i: UNIVERSES[df.universe[i]].ann for i in df.index}
    trials = int(len(df) + df.neighbours.sum())
    daily_sr = np.array([v / np.sqrt(ann[i]) for i in df.index for v in [df.sharpe[i], *near[i]]])
    var = float(daily_sr.var(ddof=1)) if len(daily_sr) > 1 else 0.0
    df["dsr"] = [deflated_sharpe(excess[i], var, trials) for i in df.index]
    g = pd.DataFrame({
        "profit": df.sharpe > 0, "significant": df.ci_lo > 0, "stable": (df.sharpe_h1 > 0) & (df.sharpe_h2 > 0),
        "cost_proof": df.sharpe_3x > 0, "robust": df.near_positive >= 0.8, "alpha": df.alpha_t > 1.96,
        "deflated": df.dsr > 0.95,
    })
    df["gates"] = g.sum(axis=1)
    df["grade"] = [grade(r) for r in g.to_dict("records")]
    df = df.join(g.add_prefix("g_"))  # join drops attrs, so set them last
    df.attrs["trials"], df.attrs["sr_var"] = trials, var
    return df
