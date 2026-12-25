import numpy as np
import pandas as pd
import pytest

from quant101 import stats
from quant101.audit import GATES, finalise, grade
from quant101.calendar import trading_days
from quant101.sdk import band_state, erc_weights, qp_weights


def test_sharpe_and_drawdown():
    x = pd.Series([0.1, -0.5, 0.2], pd.date_range("2024", periods=3))
    assert stats.drawdown(x).min() == pytest.approx(-0.5)
    assert stats.sharpe([0.01, 0.01, 0.01]) == 0.0


def test_psr_rises_with_evidence_and_dsr_falls_with_trials():
    rng = np.random.default_rng(0)
    x = rng.normal(0.0005, 0.01, 2500)
    assert stats.psr(x[:500] - x[:500].mean() + 0.0005) < stats.psr(x - x.mean() + 0.0005)
    assert stats.deflated_sharpe(x, 1e-3, 500) < stats.deflated_sharpe(x, 1e-3, 5) <= stats.psr(x)


def test_bootstrap_interval_covers_the_truth():
    rng = np.random.default_rng(1)
    truth, hit = 0.5, 0
    for _ in range(100):
        lo, hi = stats.bootstrap_sharpe(rng.normal(truth / 252**0.5 * 0.01, 0.01, 1500), n=200)
        hit += lo <= truth <= hi
    assert 80 <= hit <= 98  # nominal 90


def test_alpha_beta_recovers_a_known_line():
    rng = np.random.default_rng(2)
    ix = trading_days("2015-01-01", "2024-01-01")
    b = pd.Series(rng.normal(0, 0.01, len(ix)), ix)
    y = 0.6 * b + 0.0004 + rng.normal(0, 0.002, len(ix))
    r = stats.alpha_beta(y, b)
    assert r["beta"] == pytest.approx(0.6, abs=0.02) and r["alpha"] == pytest.approx(0.1008, abs=0.02)
    assert r["alpha_t"] > 5


def test_pbo_is_high_for_noise_and_low_for_skill():
    rng = np.random.default_rng(3)
    noise = np.mean([stats.pbo(pd.DataFrame(rng.normal(0, 0.01, (1000, 20))), 8)["pbo"] for _ in range(20)])
    x = rng.normal(0, 0.01, (1500, 20))
    x[:, 4] += 0.002
    assert 0.3 < noise < 0.7 and stats.pbo(pd.DataFrame(x), 8)["pbo"] < 0.05


def test_grades():
    full = dict.fromkeys(GATES, True)
    assert grade(full) == "A" and grade({**full, "deflated": False}) == "B"
    assert grade({**full, "profit": False}) == "F"
    assert grade({k: k == "profit" for k in GATES}) == "C"


def test_deflation_counts_every_configuration():
    ix = trading_days("2015-01-01", "2024-01-01")
    x = pd.Series(np.random.default_rng(4).normal(3e-4, 0.01, len(ix)), ix)
    row = {"id": 1, "universe": "spy", "neighbours": 3, "sharpe": 0.5, "ci_lo": 0, "sharpe_h1": 1, "sharpe_h2": 1,
           "sharpe_3x": 1, "near_positive": 1.0, "alpha_t": 3}
    df = finalise([row, {**row, "id": 2}], {1: x, 2: x}, {1: [0.1, 0.2, 0.9], 2: [0.0, 0.4, 0.3]})
    assert df.attrs["trials"] == 8


def test_optimisers():
    rng = np.random.default_rng(5)
    F = rng.normal(size=(12, 3)) * 0.1
    C = F @ F.T + np.diag(rng.uniform(0.01, 0.05, 12))
    w = erc_weights(C)
    rc = w * (C @ w)
    assert rc / rc.sum() == pytest.approx(np.full(12, 1 / 12), abs=1e-6)
    x = qp_weights(C, cap=0.2)
    assert x.sum() == pytest.approx(1) and x.max() <= 0.2 + 1e-6 and x.min() >= 0
    grad, free = C @ x, (x > 1e-4) & (x < 0.2 - 1e-4)
    assert np.ptp(grad[free]) < 1e-5 and grad[x <= 1e-4].min(initial=9) >= grad[free].min() - 1e-5  # KKT


def test_band_state():
    z = np.array([0, -2.1, -1, 0.1, 2.5, 5, 3, np.nan, -3])[:, None]
    assert band_state(z, 2, 0, 4)[:, 0].tolist() == [0, 1, 1, 0, -1, 0, -1, 0, 1]
