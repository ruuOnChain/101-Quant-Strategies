import numpy as np
import pandas as pd
import pytest

from quant101 import get, load_market
from quant101.audit import evaluate
from quant101.cli import main
from quant101.engine import run
from quant101.execution import Broker, PaperBroker, latest_signal, plan
from quant101.lab import experiment
from quant101.portfolio import METHODS, combine
from quant101.report import tearsheet
from quant101.synthetic import EFFECTS, synthetic_market
from quant101.universe import UNIVERSES
from quant101.walkforward import walk_forward


def test_portfolio_weights_are_causal():
    rng = np.random.default_rng(0)
    x = pd.DataFrame(rng.normal(3e-4, 0.01, (900, 4)), pd.bdate_range("2020", periods=900))
    for method in METHODS:
        full, w = combine(x, method, 200)
        early, w2 = combine(x.iloc[:600], method, 200)
        assert np.allclose(full.loc[early.index], early) and np.allclose(w.iloc[:600].fillna(0), w2.fillna(0))
        assert w.iloc[-1].sum() == pytest.approx(1)


def test_walk_forward_uses_only_unseen_data():
    r = walk_forward(get(1), synthetic_market("multi_asset", 7, 0))
    assert r["oos"].index.is_monotonic_increasing and not r["oos"].index.has_duplicates
    assert 0 <= r["pbo"] <= 1 and len(r["picks"]) >= 2


def test_plan_moves_the_account_to_target():
    b = PaperBroker(100_000, {"A": 50.0, "B": 200.0}, cost_bps=0)
    assert isinstance(b, Broker)
    for t in plan({"A": 0.6, "B": -0.3}, b):
        b.submit(t)
    assert b.held == {"A": 1200, "B": -150} and b.equity() == pytest.approx(100_000)
    assert plan({"A": 0.6, "B": -0.3}, b) == []  # already there
    tickets = plan({"A": 0.0, "B": 0.5}, b)
    assert tickets[0].symbol == "A" and tickets[0].quantity == -1200  # sells first


def test_plan_refuses_dangerous_input():
    b = PaperBroker(1000, {"A": 10.0})
    with pytest.raises(ValueError, match="gross"):
        plan({"A": 1.5}, b)
    with pytest.raises(ValueError, match="finite"):
        plan({"A": float("nan")}, b)
    with pytest.raises(ValueError, match="price"):
        plan({"A": 0.5}, PaperBroker(1000, {"A": 0.0}))
    with pytest.raises(ValueError, match="equity"):
        plan({"A": 0.5}, PaperBroker(0, {"A": 1.0}))


def test_latest_signal():
    s = latest_signal("overnight_hold")
    assert s.at_open.abs().sum() == 0 and s.at_close is not None
    with pytest.raises(NotImplementedError):
        latest_signal("iron_condor")


def test_lab_separates_effect_from_placebo():
    r = experiment("winter_months", seeds=4, years=8)
    assert r["lift_t"] > 2 and r["leaks"] == 0


def test_effects_leave_the_base_shocks_alone():
    a = synthetic_market("core", 2, 5, effect="premium").close
    b = synthetic_market("core", 2, 5).close
    gap = np.log(a / b).diff().dropna()
    assert gap.std().max() < 1e-12 and (gap.mean() > 0).all()


@pytest.mark.parametrize("effect", [None, *EFFECTS])
def test_worlds_are_valid(effect):
    for u in ("core", "vix_etp") if effect == "vrp" else ("core",):
        m = synthetic_market(u, 2, 0, effect=effect)
        assert (m.high >= m.low).all().all() and (m.close > 0).all().all()


def test_a_deliberate_leak_is_caught():
    from dataclasses import replace

    from quant101.audit import lookahead_violations

    s = get(1)
    cheat = replace(s, fn=lambda m, **_: np.sign(m.close.shift(-1) - m.close).fillna(0.0))
    assert lookahead_violations(cheat, synthetic_market("multi_asset", 3))


def test_tearsheet_is_self_contained():
    s = get("winter_months")
    text = tearsheet(s, evaluate(s, load_market(s.universe)), "a <test>")
    assert "a &lt;test&gt;" in text and "http" not in text and "NaN" not in text


def test_engine_is_reproducible():
    m = synthetic_market("core", 3)
    a, b = (run(get(84).orders(m), m, UNIVERSES["core"]).net for _ in range(2))
    assert a.equals(b)


@pytest.mark.parametrize("argv, expect", [
    (["list", "--family", "crypto"], "funding_carry"),
    (["show", "17"], "Sector rotation"),
    (["run", "75", "--set", "last=5"], "Sharpe, net"),
    (["walk", "75"], "overfitting"),
    (["combine", "75", "84", "--method", "invvol"], "Portfolio"),
    (["signal", "75"], "next open"),
    (["audit", "75", "84", "--workers", "2"], "configurations"),
])
def test_cli(argv, expect, capsys):
    main(argv)
    assert expect in capsys.readouterr().out


def test_cli_errors_are_readable():
    for argv, text in ((["show", "nope"], "no strategy"), (["run", "1", "--source", "csv:/nope"], "no such data"),
                       (["run", "1", "--set", "zzz=1"], "has no parameter"), (["signal", "66"], "option strategy")):
        with pytest.raises(SystemExit, match=text):
            main(argv)
