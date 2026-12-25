# ruff: noqa: E501
"""Regenerate the catalogue, results page and evidence chart from code and result files.

    python research/build_docs.py           write the files
    python research/build_docs.py --check   fail if they are out of date (used in CI)
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from quant101 import FAMILIES, UNIVERSES, load_all  # noqa: E402
from quant101.audit import GATES  # noqa: E402
from quant101.registry import ORIGINS  # noqa: E402
from quant101.synthetic import EFFECTS  # noqa: E402

missing = "run: quant101 lab <slug> --seeds 24 --out research/results/lab.csv"
LAB = pd.read_csv(ROOT / "research/results/lab.csv", index_col=0)
REAL = pd.read_csv(ROOT / "research/results/etf6_audit.csv", index_col=0)
S = load_all()
if set(S) - set(LAB.index):
    raise SystemExit(f"no lab row for {sorted(set(S) - set(LAB.index))}, {missing}")


def code(s) -> str:
    return f"src/quant101/strategies/{s.family}/s{s.id:03d}_{s.slug}.py"


def anchor(s) -> str:
    return f"s{s.id:03d}"


def real(i, col="sharpe") -> str:
    return f"{REAL[col][i]:.2f}" if i in REAL.index else ""


def family_page(fam: str) -> str:
    out = [f"# {FAMILIES[fam]}", "", "[All strategies](../CATALOG.md) · [How to read the numbers](../methodology.md)", ""]
    for s in S.values():
        if s.family != fam:
            continue
        x = LAB.loc[s.id]
        u = UNIVERSES[s.universe]
        shown = " ".join(u.symbols[:12]) + (f" and {len(u.symbols) - 12} more" if len(u.symbols) > 12 else "")
        near = ", ".join(f"`{k}` {', '.join(map(str, v))}" for k, v in s.grid.items())
        params = ", ".join(f"`{k}={v}`" for k, v in s.params.items())
        out += [f'<a id="{anchor(s)}"></a>', "", f"## {s.id:03d} {s.name}", "", f"**Why it might work.** {s.edge}", "",
                f"**Rules.** {s.rules}", "", f"**How it fails.** {s.breaks}", "", "| | |", "|---|---|",
                f"| Code | [`{s.slug}`](../../{code(s)}) |", f"| Universe | `{s.universe}`: {shown} |"]
        if s.needs:
            out.append(f"| Helper series | {', '.join(s.needs)} |")
        out += [f"| Defaults | {params} |", f"| Neighbours tested | {near} |",
                f"| Origin | {ORIGINS[s.origin].capitalize()}. {'' if s.origin == 'original' else s.source} |",
                f"| Claimed effect | `{s.effect}`: {EFFECTS[s.effect]} |",
                f"| Lab, effect planted | Sharpe {x.planted_net:.2f} after costs |",
                f"| Lab, placebo | Sharpe {x.placebo_gross:.2f} (t = {x.placebo_t:.1f}) |",
                f"| Lab verdict | {'pass' if x.passes else 'does not pass'}, lift t = {x.lift_t:.1f} |"]
        if s.id in REAL.index:
            r = REAL.loc[s.id]
            out.append(f"| Six-ETF check, {r.start[:4]} to {r.end[:4]} | grade {r.grade}, {r.gates} of 7 gates, Sharpe "
                       f"{r.sharpe:.2f} ({r.ci_lo:.2f} to {r.ci_hi:.2f}), max drawdown {r.max_dd:.0%} |")
        out.append("")
    return "\n".join(out).rstrip() + "\n"


def catalog() -> str:
    out = ["# The 101 strategies", "",
           "**Lab** is the Sharpe ratio after costs in a synthetic market where the claimed effect was planted. **Placebo** is the",
           "same without the effect. Neither is a performance forecast. **Real** is the net Sharpe ratio on six ETFs for the",
           "strategies that can run on them ([details](results.md)).", ""]
    for fam, title in FAMILIES.items():
        out += [f"## {title}", "", "| # | Strategy | Origin | Needs | Lab | Placebo | Real |", "|--:|---|---|---|--:|--:|--:|"]
        for s in S.values():
            if s.family == fam:
                x = LAB.loc[s.id]
                mark = "" if x.passes else " ✗"
                out.append(f"| {s.id} | [{s.name}](strategies/{fam}.md#{anchor(s)}) | {s.origin} | `{s.universe}`"
                           f"{' + ' + ', '.join(s.needs) if s.needs else ''} | {x.planted_net:.2f}{mark} | "
                           f"{x.placebo_gross:.2f} | {real(s.id)} |")
        out.append("")
    out.append("✗ did not pass the lab. The reasons are in the [results](results.md#what-did-not-pass).")
    return "\n".join(out) + "\n"


def results() -> str:
    n, k = len(LAB), int(LAB.passes.sum())
    g = REAL.grade.value_counts()
    failed = "\n".join(f"| {i} | [{S[i].name}](strategies/{S[i].family}.md#{anchor(S[i])}) | {LAB.planted_net[i]:.2f} | "
                       f"{LAB.placebo_gross[i]:.2f} | {LAB.placebo_t[i]:.1f} | {LAB.lift_t[i]:.1f} |"
                       for i in LAB.index[~LAB.passes])
    rows = "\n".join(
        f"| {i} | [{S[i].name}](strategies/{S[i].family}.md#{anchor(S[i])}) | {r.grade} | {r.gates} | {r.sharpe:.2f} | "
        f"{r.ci_lo:.2f} to {r.ci_hi:.2f} | {r.bench_sharpe:.2f} | {r.alpha_t:.1f} | {r.max_dd:.0%} | {r.dsr:.2f} |"
        for i, r in REAL.sort_values(["gates", "sharpe"], ascending=False).iterrows())
    gates = "\n".join(f"| {name} | {text} | {int(REAL['g_' + name].sum())} of {len(REAL)} |" for name, text in GATES.items())
    return f"""# Results

Generated by `research/build_docs.py` from the files in [`research/results`](../research/results).

## 1. The controlled experiment

Every strategy ran in two synthetic markets built from the same random shocks: one with its claimed effect planted, one
without. {int(LAB.seeds.iloc[0])} seeds of ten years each, different seeds for every strategy.

| | |
|---|--:|
| Strategies that earn from their effect and nothing without it | **{k} of {n}** |
| Look-ahead violations | **{int(LAB.leaks.sum())}** |
| Mean placebo Sharpe across strategies | {LAB.placebo_gross.mean():.3f} |
| Median lift t-statistic | {LAB.lift_t.median():.1f} |

Pass means: lift t above 2, planted Sharpe positive after costs, placebo |t| below 3.5, no look-ahead.

This shows that the code does what the description says. The planted effects are stronger than anything you should expect
in a real market, so the planted Sharpe ratios are **not** forecasts.

![Planted and placebo Sharpe ratio of all strategies](assets/evidence.svg)

### What did not pass

| # | Strategy | Planted | Placebo | Placebo t | Lift t |
|--:|---|--:|--:|--:|--:|
{failed}

- **Risk parity with a trend filter** has a low placebo by bad luck. On 96 fresh seeds its placebo Sharpe is -0.02 (t = -0.4).
  The published run is left as it is.
- **Hidden Markov regimes** reacts too slowly to earn reliably from regimes that last about 90 days.

## 2. A real-data check on six ETFs

{len(REAL)} strategies can run on SPY, IWM, EFA, EEM, VNQ and IEF alone. They ran once with the published defaults, from
{REAL.start.min()[:4]} to {REAL.end.max()}, after costs, with a constant 2% cash rate. No default was changed afterwards.

**{int((REAL.sharpe > 0).sum())} of {len(REAL)} beat cash. {g.get('A', 0)} earned grade A, {g.get('B', 0)} B, {g.get('C', 0)} C and {g.get('F', 0)} F.**

| Gate | Question | Passed |
|---|---|--:|
{gates}

No strategy passes the deflated Sharpe gate. After accounting for {len(REAL) + int(REAL.neighbours.sum())} configurations, none of these results
is strong enough to rule out luck. That is the normal state of public strategies, and most repositories do not mention it.

| # | Strategy | Grade | Gates | Sharpe | 90% interval | Benchmark | Alpha t | Max DD | DSR |
|--:|---|---|--:|--:|---|--:|--:|--:|--:|
{rows}

### Limits of this check

- Five of the six funds are equity or real estate and move together. Trend and allocation strategies are designed for broader
  universes, so this is a weak test of them.
- Before 2002 most of the funds did not exist, and strategies held whatever was available.
- A constant cash rate replaces historical bill yields.
- The other {101 - len(REAL)} strategies have **no** real-data result here. Run `quant101 audit --source ...` with your own data.

Prices are not redistributed. The table contains derived statistics only.
"""


def chart() -> str:
    """Dot plot: one column per strategy, planted against placebo, grouped by family."""
    w, h, x0, x1, y0, y1 = 1200, 470, 52, 1184, 74, 400
    top = 6.0
    order = [s for f in FAMILIES for s in S.values() if s.family == f]
    gaps = len(FAMILIES) - 1
    step = (x1 - x0) / (len(order) + gaps * 1.2)

    def Y(v):
        return y1 - (v + 1) / (top + 1) * (y1 - y0)

    out = [f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" font-family="system-ui,sans-serif">
<title>Sharpe ratio of {len(order)} strategies with their effect planted and without it</title>
<style>.bg{{fill:#fff}}.ink{{fill:#191919}}.mute{{fill:#666}}.grid{{stroke:#e4e4e4}}.zero{{stroke:#666}}.a{{fill:#257de0}}.b{{fill:#f47230}}
.stem{{stroke:#257de0;stroke-opacity:.25}}.ring{{stroke:#fff}}
@media(prefers-color-scheme:dark){{.bg{{fill:#191919}}.ink{{fill:#efefef}}.mute{{fill:#9c9c9c}}.grid{{stroke:#333}}.zero{{stroke:#9c9c9c}}
.a{{fill:#338ced}}.b{{fill:#e76624}}.stem{{stroke:#338ced}}.ring{{stroke:#191919}}}}</style>
<rect class="bg" width="{w}" height="{h}" rx="8"/>
<text class="ink" x="20" y="30" font-size="19" font-weight="600">{int(LAB.passes.sum())} of {len(order)} strategies earn when their effect exists, and nothing when it does not</text>
<circle class="a" cx="26" cy="50" r="5"/><text class="mute" x="38" y="55" font-size="14">Effect planted, after costs</text>
<circle class="b" cx="236" cy="50" r="5"/><text class="mute" x="248" y="55" font-size="14">Placebo: same random shocks, no effect</text>
<text class="mute" x="{x1}" y="55" font-size="14" text-anchor="end">Sharpe ratio, synthetic markets, {int(LAB.seeds.iloc[0])} x 10 years each</text>"""]
    for v in range(-1, 7):
        out.append(f'<line class="{"zero" if v == 0 else "grid"}" x1="{x0}" x2="{x1}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/>'
                   f'<text class="mute" x="{x0 - 10}" y="{Y(v) + 5:.1f}" font-size="13" text-anchor="end">{v}</text>')
    x, dots = x0 + step / 2, []
    for fam in FAMILIES:
        first = x
        for s in (s for s in order if s.family == fam):
            p, q = LAB.planted_net[s.id], LAB.placebo_gross[s.id]
            tip = f"<title>{s.id:03d} {s.name}: planted {p:.2f}, placebo {q:.2f}</title>"
            out.append(f'<line class="stem" x1="{x:.1f}" x2="{x:.1f}" y1="{Y(0):.1f}" y2="{Y(p):.1f}" stroke-width="2"/>')
            dots.append(f'<g>{tip}<circle class="b ring" cx="{x:.1f}" cy="{Y(q):.1f}" r="4.5" stroke-width="1.5"/>'
                        f'<circle class="a ring" cx="{x:.1f}" cy="{Y(p):.1f}" r="4.5" stroke-width="1.5"/></g>')
            x += step
        mid = (first + x - step) / 2
        short = {"momentum": "Momentum", "reversion": "Reversion", "statarb": "Stat arb", "rates": "Rates", "options": "Options",
                 "trend": "Trend", "seasonality": "Seasonal", "allocation": "Allocation", "crypto": "Crypto",
                 "learning": "Learning", "volatility": "Volatility"}[fam]
        drop = 18 if fam == "learning" else 0  # four strategies are narrower than the word
        out.append(f'<text class="mute" x="{mid:.0f}" y="{y1 + 26 + drop}" font-size="13" text-anchor="middle">{short}</text>')
        x += step * 1.2
    return "\n".join(out + dots) + "\n</svg>\n"


def main() -> None:
    files = {ROOT / "docs/CATALOG.md": catalog(), ROOT / "docs/results.md": results(),
             ROOT / "docs/assets/evidence.svg": chart(),
             **{ROOT / f"docs/strategies/{f}.md": family_page(f) for f in FAMILIES}}
    stale = [p for p, text in files.items() if not p.exists() or p.read_text(encoding="utf-8") != text]
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    claims = [f"{int(LAB.passes.sum())} of {len(LAB)}", f"{len(REAL)} strategies were checked",
              f"{int((REAL.sharpe > 0).sum())} beat", f"{(REAL.grade == 'B').sum()} earned grade B"]
    wrong = [c for c in claims if c not in " ".join(readme.split())]
    if wrong:
        raise SystemExit(f"README.md does not match the result files, expected: {wrong}")
    if "--check" in sys.argv:
        if stale:
            raise SystemExit("out of date, run python research/build_docs.py: " + ", ".join(p.name for p in stale))
        return
    for p, text in files.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    print(f"wrote {len(files)} files")


if __name__ == "__main__":
    main()
