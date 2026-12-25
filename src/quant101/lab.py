"""The controlled experiment: does a strategy earn from the effect it claims to harvest?

Two arms share the same random shocks. The *planted* arm contains the claimed effect, the
*placebo* arm contains nothing. A sound strategy earns in the first and not in the second.

This tests the code and the reasoning. It says nothing about whether the effect exists in
your market. For that, run `quant101 audit` on your own data.
"""
from __future__ import annotations

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from .audit import lookahead_violations
from .engine import run
from .registry import get, load_all
from .synthetic import synthetic_market
from .universe import UNIVERSES


def _t(x) -> float:
    x = np.asarray(x, float)
    s = x.std(ddof=1)
    return float(x.mean() / s * np.sqrt(len(x))) if s > 1e-12 else 0.0


def _pooled(runs: list[tuple[float, float]]) -> float:
    """Sharpe of all seeds together.

    The average of per-seed Sharpes is biased even without skill: a strategy that cuts risk after
    losses has low volatility in its losing runs, which magnifies them. Pooling avoids that.
    """
    mean, var = np.array(runs).T
    return float(mean.mean() / np.sqrt(max(var.mean(), 1e-18)))


def experiment(key, seeds: int = 16, years: float = 10) -> dict:
    """Paired placebo test. Cash earns nothing and drift is zero, so only the effect can pay."""
    s = get(key)
    u = UNIVERSES[s.universe]
    arms: dict[str, list] = {"net": [], "gross": [], "placebo": []}

    def moments(orders, m, cost):
        x = run(orders, m, u, cost_mult=cost).excess
        return float(x.mean() * m.ann), float(x.var() * m.ann)

    for k in range(1000 * s.id, 1000 * s.id + seeds):  # independent across strategies
        planted, empty = (synthetic_market(s.universe, years, k, 0.0, 0.0, e) for e in (s.effect, None))
        o = s.orders(planted)
        arms["net"].append(moments(o, planted, 1.0))
        arms["gross"].append(moments(o, planted, 0.0))
        arms["placebo"].append(moments(s.orders(empty), empty, 0.0))
    gross, placebo = (np.array([x[0] for x in arms[a]]) for a in ("gross", "placebo"))
    leaks = lookahead_violations(s, empty, cuts=3)
    out = {
        "id": s.id, "slug": s.slug, "family": s.family, "effect": s.effect, "seeds": seeds,
        "planted_net": _pooled(arms["net"]), "planted_gross": _pooled(arms["gross"]),
        "placebo_gross": _pooled(arms["placebo"]), "placebo_t": _t(placebo),
        "lift_t": _t(gross - placebo), "leaks": len(leaks),
    }
    out["passes"] = bool(out["lift_t"] > 2 and out["planted_net"] > 0 and abs(out["placebo_t"]) < 3.5 and not leaks)
    return out


def run_lab(keys=None, seeds: int = 16, years: float = 10, workers: int | None = None, log=None) -> pd.DataFrame:
    ids = [get(k).id for k in keys] if keys else list(load_all())
    workers = workers or max(1, min(len(ids), (os.cpu_count() or 2) // 2))
    rows = []
    with ProcessPoolExecutor(workers) as ex:
        for r in ex.map(experiment, ids, [seeds] * len(ids), [years] * len(ids)):
            rows.append(r)
            if log:
                log(f"{r['id']:03d} {r['slug']:32s} planted {r['planted_net']:6.2f}  placebo {r['placebo_gross']:6.2f} "
                    f"(t {r['placebo_t']:5.1f})  lift t {r['lift_t']:6.1f}  {'ok' if r['passes'] else 'CHECK'}")
    return pd.DataFrame(rows).set_index("id")
