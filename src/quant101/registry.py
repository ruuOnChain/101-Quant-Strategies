"""Strategy registration. A strategy is one file with a docstring and one function."""
from __future__ import annotations

import importlib
import inspect
import pkgutil
import re
import sys
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from .market import DataError, Market
from .synthetic import EFFECTS
from .universe import AUX, UNIVERSES

FAMILIES = {
    "trend": "Trend following",
    "momentum": "Cross-sectional momentum",
    "reversion": "Mean reversion",
    "statarb": "Pairs and statistical arbitrage",
    "rates": "Carry, yield and rates",
    "volatility": "Volatility",
    "options": "Options (model-priced)",
    "seasonality": "Calendar and seasonality",
    "allocation": "Portfolio construction",
    "crypto": "Crypto perpetuals",
    "learning": "Statistical learning",
}
ORIGINS = {
    "classic": "well-known idea, own implementation",
    "adapted": "published idea, changed as described in the rules",
    "original": "designed for this repository",
}
REGISTRY: dict[int, Strategy] = {}
_FIELDS = ("Edge", "Rules", "Breaks", "Source")


@dataclass(frozen=True)
class Strategy:
    id: int
    slug: str
    name: str
    family: str
    universe: str
    fn: Callable[..., Any]
    params: dict[str, Any]
    grid: dict[str, list]
    edge: str
    rules: str
    breaks: str
    origin: str
    source: str
    effect: str  # the anomaly this strategy claims to harvest, see synthetic.EFFECTS
    module: str = field(repr=False, default="")

    @property
    def needs(self) -> list[str]:
        """Helper series this strategy reads, found in its source code."""
        code = inspect.getsource(sys.modules[self.module])
        return [a for a in AUX if f'"{a}"' in code or (a == "VIX" and self.family == "options")]

    def orders(self, m: Market, **params):
        missing = [a for a in self.needs if a not in m.aux]
        if missing:
            raise DataError(f"{self.slug} needs the helper series {', '.join(missing)}")
        return self.fn(m, **{**self.params, **params})

    def neighbours(self) -> list[dict[str, Any]]:
        """One-at-a-time parameter changes around the published defaults."""
        return [{k: v} for k, vs in self.grid.items() for v in vs if v != self.params[k]]


def _parse(doc: str) -> dict[str, str]:
    title, _, body = doc.strip().partition("\n")
    out = {"name": title.strip().rstrip(".")}
    parts = re.split(rf"^({'|'.join(_FIELDS)}):", body, flags=re.M)
    for key, text in zip(parts[1::2], parts[2::2]):
        out[key] = " ".join(text.split())
    missing = [f for f in _FIELDS if not out.get(f)]
    if missing:
        raise ValueError(f"docstring of '{title}' is missing: {', '.join(missing)}")
    return out


def strategy(family: str, universe: str, effect: str, grid: dict[str, list] | None = None):
    """Register the decorated `signal(m, **params)` function. The id comes from the filename."""

    def wrap(fn):
        mod = sys.modules[fn.__module__]
        found = re.fullmatch(r"s(\d{3})_(\w+)", fn.__module__.rsplit(".", 1)[-1])
        if not found:
            raise ValueError(f"{fn.__module__}: strategy files are named sNNN_slug.py")
        d = _parse(mod.__doc__ or "")
        origin, _, source = (x.strip() for x in d["Source"].partition("|"))
        if family not in FAMILIES or origin not in ORIGINS:
            raise ValueError(f"{fn.__module__}: unknown family '{family}' or origin '{origin}'")
        if universe not in UNIVERSES or effect not in EFFECTS:
            raise ValueError(f"{fn.__module__}: unknown universe '{universe}' or effect '{effect}'")
        params = {k: p.default for k, p in list(inspect.signature(fn).parameters.items())[1:]}
        unknown = set(grid or {}) - set(params)
        if unknown:
            raise ValueError(f"{fn.__module__}: grid names unknown parameters {unknown}")
        s = Strategy(int(found[1]), found[2], d["name"], family, universe, fn, params, grid or {},
                     d["Edge"], d["Rules"], d["Breaks"], origin, source, effect, fn.__module__)
        if s.id in REGISTRY and REGISTRY[s.id].module != s.module:
            raise ValueError(f"id {s.id} is used by {REGISTRY[s.id].module} and {s.module}")
        REGISTRY[s.id] = s
        return fn

    return wrap


def load_all() -> dict[int, Strategy]:
    from . import strategies

    for pkg in pkgutil.walk_packages(strategies.__path__, strategies.__name__ + "."):
        importlib.import_module(pkg.name)
    return dict(sorted(REGISTRY.items()))


def get(key: int | str) -> Strategy:
    for s in load_all().values():
        if str(key) in (str(s.id), f"{s.id:03d}", s.slug):
            return s
    raise KeyError(f"no strategy '{key}'")
