"""Every strategy, every test. Runs offline on synthetic markets."""
from functools import lru_cache

import numpy as np
import pandas as pd
import pytest

from quant101 import UNIVERSES, load_all, run
from quant101.audit import lookahead_violations
from quant101.engine import Orders, PnL
from quant101.registry import FAMILIES
from quant101.synthetic import EFFECTS, synthetic_market

ALL = load_all()
IDS = list(ALL)


@lru_cache(maxsize=30)
def market(universe):
    return synthetic_market(universe, years=6, seed=3, rf=0.01)


def test_the_collection_is_complete():
    assert IDS == list(range(1, len(IDS) + 1)) and len(IDS) >= 101
    assert len({s.slug for s in ALL.values()}) == len(IDS)
    assert {s.family for s in ALL.values()} == set(FAMILIES)
    assert {s.effect for s in ALL.values()} == set(EFFECTS), "every effect has a strategy and the reverse"


@pytest.mark.parametrize("i", IDS)
def test_no_lookahead(i):
    s = ALL[i]
    assert lookahead_violations(s, market(s.universe), cuts=3, seed=i) == []


@pytest.mark.parametrize("i", IDS)
def test_orders_are_sane(i):
    s = ALL[i]
    m = market(s.universe)
    o = s.orders(m)
    r = run(o, m, UNIVERSES[s.universe])
    assert np.isfinite(r.net).all() and r.net.min() > -0.6
    assert (r.gross_exposure > 0).any(), "never trades"
    if isinstance(o, PnL):
        return
    o = o if isinstance(o, Orders) else Orders(o)
    for leg in (o.open, o.close):
        if leg is not None:
            assert leg.index.equals(m.index) and list(leg.columns) == m.symbols
            assert not np.isinf(leg.to_numpy(float)).any()
            assert leg.abs().sum(axis=1).max() <= 2.5, "gross exposure above 2.5"


@pytest.mark.parametrize("i", IDS)
def test_every_neighbour_runs(i):
    s = ALL[i]
    near = s.neighbours()
    assert near, "a parameter grid is required"
    m = synthetic_market(s.universe, years=4.5, seed=1)
    for p in near:
        assert np.isfinite(run(s.orders(m, **p), m, UNIVERSES[s.universe]).net).all(), p


@pytest.mark.parametrize("i", [k for k in IDS if not UNIVERSES[ALL[k].universe].roles])
def test_survives_late_listings_and_delistings(i):
    s = ALL[i]
    m = market(s.universe)

    def holes(x):
        if isinstance(x, pd.DataFrame) and list(x.columns) == m.symbols:
            x = x.copy()
            x.iloc[:500, 0] = np.nan
            x.iloc[1200:, 1] = np.nan
        return x

    holed = m._map(holes)
    r = run(s.orders(holed), holed, UNIVERSES[s.universe])
    assert np.isfinite(r.net).all() and r.gross_exposure.max() < 3
