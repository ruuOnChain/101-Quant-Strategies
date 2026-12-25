"""Offline markets with known properties: the control group of this repository.

`effect=None` is a world without skill: prices are martingales around a constant drift.
Any other effect plants exactly one documented anomaly on top of *the same random shocks*,
so the difference between the two runs is what the strategy extracted from the effect.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.signal import lfilter

from . import calendar as cal_
from .market import Market, build_market
from .options import ATM_TO_VIX
from .universe import UNIVERSES

# Bond funds move less than stocks. Volatility relative to a typical equity fund.
CALM = {"SHY": 0.08, "MBB": 0.25, "IEI": 0.25, "AGG": 0.3, "TIP": 0.35, "IEF": 0.4, "LQD": 0.45, "HYG": 0.5,
        "EMB": 0.5, "UUP": 0.5, "FXE": 0.5, "FXY": 0.6, "TLT": 0.85}

EFFECTS = {
    "trend": "Expected returns wander slowly, so past returns predict future returns",
    "reversal": "Part of every price move is temporary and fades within days",
    "spread": "Related assets share a random walk and deviate from it for weeks",
    "slow_reversal": "Prices overshoot value and come back over years",
    "low_risk": "High-beta assets earn less than their beta deserves",
    "lead_return": "Slow-moving expected returns rank assets differently within each group",
    "yield": "Assets with higher payouts have higher total returns",
    "curve": "Bonds earn more when the yield curve is steep and yields are above normal",
    "premium": "Every asset pays the same reward per unit of its long-run risk",
    "vol_managed": "Risk is persistent but expected returns do not rise with it",
    "vrp": "Implied volatility is priced above the volatility that follows",
    "panic": "Markets bounce after volatility spikes",
    "regime": "Calm bull markets alternate with volatile bear markets",
    "overnight": "The return is earned between the close and the next open",
    "funding": "Perpetual funding differs across coins and persists",
    "turn_of_month": "Stocks rise around the turn of the month",
    "winter": "Stocks earn their premium between November and April",
    "pre_holiday": "Stocks rise on the session before a market holiday",
    "opex": "Stocks rise in the week of monthly option expiry",
    "tuesday": "Stocks bounce on Tuesday after a weak Monday",
    "month_end_bonds": "Long bonds rise in the last sessions of the month",
    "month_end_rebalance": "The month's winner between stocks and bonds gives back at month-end",
    "same_month": "Each asset has its own strong and weak calendar months",
}


def _ou(rng, T: int, n: int, half_life: float) -> np.ndarray:
    """Unit-variance AR(1) paths started from their stationary distribution."""
    phi = 0.5 ** (1 / half_life)
    e = rng.standard_normal((T, n)) * np.sqrt(1 - phi**2)
    e[0] /= np.sqrt(1 - phi**2)
    return lfilter([1], [1, -phi], e, axis=0)


def synthetic_market(universe: str, years: float = 6, seed: int = 0, drift: float = 0.04, rf: float = 0.02,
                     effect: str | None = None, strength: float = 1.0) -> Market:
    if effect is not None and effect not in EFFECTS:
        raise ValueError(f"unknown effect '{effect}'")
    u = UNIVERSES[universe]
    key = sum(map(ord, universe))
    rng = np.random.default_rng([seed, key])
    side = np.random.default_rng([seed, key, 1])  # effects never disturb the base shocks
    ann, lev = u.ann, 3.5 if u.perp else 1.0
    start = pd.Timestamp("2010-01-04")
    end = start + pd.Timedelta(days=int(365.25 * years))
    cal = pd.date_range(start, end) if u.perp else cal_.trading_days(start, end)
    T, N = len(cal), len(u.symbols)
    ix = {s: j for j, s in enumerate(u.symbols)}

    # One market factor with persistent stochastic volatility plus idiosyncratic noise.
    lv = np.zeros(T)
    for t in range(1, T):
        lv[t] = 0.97 * lv[t - 1] + 0.12 * rng.standard_normal()
    vol = 0.15 * np.exp(lv - lv.var() / 2) * lev
    beta = rng.uniform(0.3, 1.3, N)
    idio = rng.uniform(0.08, 0.25, N) * (3.0 if u.perp else 1.0)
    if "SPY" in ix:
        beta[ix["SPY"]], idio[ix["SPY"]] = 1.0, 0.02
    calm = np.array([CALM.get(s, 1.0) for s in u.symbols])
    beta, idio = beta * calm, idio * calm
    if effect == "spread":
        idio = idio * 0.35
    if effect == "regime":
        flip = side.random(T) < 1 / 90
        bear = np.cumsum(flip) % 2 == 1
        vol = vol * np.where(bear, 1.7, 0.75)

    # Expected log return per session on top of `drift`, and a mean-reverting level component.
    mu, mu_night, level = np.zeros((T, N)), np.zeros((T, N)), np.zeros((T, N))
    sig = np.sqrt((beta * vol.mean()) ** 2 + idio**2)  # long-run annual volatility
    day_sig = sig / np.sqrt(ann)
    dom, left = (cal_.day_of_month(cal), cal_.days_left_in_month(cal)) if not u.perp else (None, None)
    div_yield = np.full((T, N), 0.02)
    bill = 100 * rf
    y = {k: bill + base + 0.6 * np.cumsum(rng.normal(0, 0.03, T)) for k, base in
         (("UST5Y", 0.5), ("UST10Y", 1.0), ("UST30Y", 1.5))}
    rich = 1.0
    fund_mean = np.zeros((T, N))
    if effect == "trend":
        x = 0.6 * _ou(side, T, 1, 120) + 0.8 * _ou(side, T, N, 120)
        mu = 1.3 * x * sig / ann
    elif effect == "lead_return":
        x = _ou(side, T, N, 150)
        mu = 1.3 * (x - x.mean(axis=1, keepdims=True)) * sig / ann
    elif effect == "reversal":
        level = 1.3 * day_sig * (0.5 * _ou(side, T, 1, 2.5) + 0.87 * _ou(side, T, N, 2.5))
    elif effect == "spread":
        level = 0.045 * lev * calm * _ou(side, T, N, 12)
    elif effect == "slow_reversal":
        level = 0.35 * lev * calm * _ou(side, T, N, 300)
    elif effect == "low_risk":
        mu = np.tile(-0.25 * (beta - beta.mean()) / ann - 0.6 * (idio - idio.mean()) / ann, (T, 1)) * lev
    elif effect == "yield":
        div_yield = np.clip(0.035 + 0.025 * _ou(side, T, N, 500), 0, 0.09)
        mu = 1.6 * (div_yield - 0.035) * calm / ann
    elif effect == "curve":
        slope, lvl = _ou(side, T, 1, 200)[:, 0], _ou(side, T, 1, 250)[:, 0]
        base = bill + 1 + lvl
        y = {"UST5Y": base + 0.3 * slope, "UST10Y": base + 0.4 + 0.8 * slope, "UST30Y": base + 0.8 + 1.1 * slope}
        mu = 0.9 * (0.75 * slope + 0.75 * lvl)[:, None] * sig / ann
    elif effect == "premium":
        mu = np.tile(0.7 * sig / ann, (T, 1))
    elif effect == "vol_managed":
        mu = np.tile(0.7 * sig / ann, (T, 1))
    elif effect == "vrp":
        rich = 1.25
    elif effect == "panic":
        hot = pd.Series(vol).pipe(lambda v: (v - v.rolling(60).mean()) / v.rolling(60).std()).fillna(0).to_numpy()
        mu = 0.0012 * np.clip(np.roll(hot, 1), 0, 3)[:, None] * beta
    elif effect == "regime":
        mu = np.where(bear, -0.35, 0.30)[:, None] * beta / ann * lev
    elif effect == "overnight":
        mu_night = np.full((T, N), 0.20 / ann) * calm
    elif effect == "funding":
        fund_mean = 4e-4 * _ou(side, T, N, 60)
    elif effect == "turn_of_month":
        mu = np.where((dom <= 3) | (left == 0), 0.0022, 0.0)[:, None] * beta
    elif effect == "winter":
        mu = np.where(np.isin(cal.month, [11, 12, 1, 2, 3, 4]), 0.24, -0.02)[:, None] / ann * beta
    elif effect == "pre_holiday":
        mu = np.where(cal_.sessions_to_holiday(cal) == 0, 0.005, 0.0)[:, None] * beta
    elif effect == "opex":
        mu = np.where(cal_.is_opex_week(cal), 0.0018, 0.0)[:, None] * beta
    elif effect == "month_end_bonds":
        mu = np.where(left <= 4, 0.0016, 0.0)[:, None] * calm
    elif effect == "same_month":
        table = side.standard_normal((12, N))
        mu = 1.6 * table[cal.month - 1] * sig / ann

    if effect in ("lead_return", "reversal", "low_risk", "same_month"):
        # Breadth multiplies a cross-sectional edge; shrink it so wide universes stay plausible.
        shrink = min(1.0, np.sqrt(12 / N))
        mu, level = mu * shrink, level * shrink

    def shocks(share: float, extra):
        s = np.sqrt(share / ann)
        f = vol * rng.standard_normal(T) * s
        x = beta * f[:, None] + idio * rng.standard_normal((T, N)) * s
        var = (beta**2 * vol[:, None] ** 2 + idio**2) * share / ann
        return x - var / 2 + drift * share / ann + strength * extra  # E[gross return] = exp(drift)

    d_level = np.diff(level, axis=0, prepend=level[:1])
    night = shocks(0.3, 0.3 * (mu + d_level) + mu_night)
    day = shocks(0.7, 0.7 * (mu + d_level))
    if effect == "tuesday":  # depends on realised returns, so it is added in sequence
        tue = np.flatnonzero(cal.day_of_week[1:] == 1) + 1
        tue = tue[cal.day_of_week[tue - 1] == 0]
        day[tue] += strength * 0.35 * np.maximum(-(night + day)[tue - 1], 0)
    if effect == "month_end_rebalance":
        tot = night + day
        for t in np.flatnonzero(left == 0):
            a = max(t - int(dom[t]) + 1, 0)
            gap = tot[a: t - 4].sum(axis=0)
            day[t - 3: t + 1] -= strength * 0.10 * (gap - gap.mean())
    night, day = np.exp(night), np.exp(day)
    close = 100 * np.cumprod(night * day, axis=0)
    open_ = close / day
    wig = np.abs(rng.standard_normal((2, T, N))) * 0.004
    fund_noise = rng.normal(0.0, 3e-4, (T, N))
    frames = {}
    for j, s in enumerate(u.symbols):
        div = np.zeros(T)
        q = slice(40 + j % 20, None, 63)
        div[q] = div_yield[q, j] / 4 * close[q, j]
        # `adj` carries the total return, so signals and P&L both see drift including payouts.
        frames[s] = pd.DataFrame(
            {
                "open": open_[:, j], "close": close[:, j], "adj": close[:, j],
                "high": np.maximum(open_[:, j], close[:, j]) * (1 + wig[0, :, j]),
                "low": np.minimum(open_[:, j], close[:, j]) * (1 - wig[1, :, j]),
                "volume": rng.lognormal(15, 0.4, T), "div": div,
                "funding": strength * fund_mean[:, j] + fund_noise[:, j],
            },
            index=cal,
        )
    # Implied volatility: what a fair forecaster would quote, times a richness factor.
    k = ix.get("SPY", 0)
    rich = 1 + strength * (rich - 1)

    scale = vol / np.exp(lv)  # everything in `vol` that is not the mean-reverting part
    spread_lv = 0.12**2 / (1 - 0.97**2)

    def implied(state, days):
        """Expected average volatility over the next `days`: the fair near-the-money quote, and the smile.

        Root expected variance is too high for these options (Jensen), hence the second-order term.
        """
        step = np.arange(1, days + 1)
        decay = 0.97**step
        near = np.minimum.outer(step, step)
        cov = 0.97 ** np.abs(np.subtract.outer(step, step)) * spread_lv * (1 - 0.97 ** (2 * near))
        bend = (np.exp(4 * cov) - 1).mean() / 8  # half the relative variance of average volatility
        ahead = np.exp(2 * np.outer(state, decay) + 2 * spread_lv * (1 - decay**2)).mean(axis=1)
        root = np.sqrt(beta[k] ** 2 * scale**2 * ahead + idio[k] ** 2)
        return bend, 100 * rich * (1 - bend) / ATM_TO_VIX / lev * root

    smile, vix = implied(lv, 21)
    vix = vix * np.exp(0.02 * rng.standard_normal(T))
    vix3m = implied(lv, 63)[1] + 0.3
    if "VIXY" in ix:  # volatility ETPs follow surprises in implied volatility and pay the roll
        surprise = np.log(implied(lv, 21)[1] / implied(np.append(lv[0], 0.97 * lv[:-1]), 21)[1])
        move = 0.45 * surprise + side.normal(0, 0.012, T)
        prem = np.where(vix < vix3m, -0.0035, 0.0015) if effect == "vrp" else np.zeros(T)
        prem = np.append(0.0, prem[:-1])
        r = np.clip(move + prem - move.var() / 2, -0.3, 0.45)
        for s, lever in (("VIXY", 1.0), ("SVXY", -0.5)):
            px = 100 * np.cumprod(1 + lever * (np.exp(r) - 1))
            f = frames[s]
            for c in ("open", "close", "adj", "high", "low"):
                f[c] = px
            f["open"] = np.append(px[0], px[:-1])
            f["high"], f["low"] = f[["open", "close"]].max(axis=1), f[["open", "close"]].min(axis=1)
            f["div"] = 0.0
    aux = pd.DataFrame(
        {
            "VIX": vix, "VIX3M": vix3m, "VVIX": 90 * np.exp(0.1 * rng.standard_normal(T)),
            "SKEW": 125 + 5 * rng.standard_normal(T), "UST3M": rf * 100, **y,
            # Random volatility alone bends the surface but does not tilt it. Tilt is a premium.
            "IV_SMILE": smile, "IV_SKEW": -0.20 * strength if effect == "vrp" else 0.0,
        },
        index=cal,
    )
    return build_market(frames, aux, cal, ann, rf=pd.Series(0.0 if u.perp else rf / ann, cal))
