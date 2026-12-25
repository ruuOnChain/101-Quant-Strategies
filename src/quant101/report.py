"""A self-contained HTML tear sheet: no plotting library, no scripts from elsewhere."""
from __future__ import annotations

import html
import json

import numpy as np
import pandas as pd

from .audit import GATES
from .stats import drawdown

_CSS = """
:root{color-scheme:light;--bg:#fff;--ink:#191919;--mute:#666;--line:#e4e4e4;--s1:#257de0;--s2:#f47230;
--pos:37,125,224;--neg:236,70,71}
@media(prefers-color-scheme:dark){:root{color-scheme:dark;--bg:#191919;--ink:#efefef;--mute:#9c9c9c;--line:#333;
--s1:#338ced;--s2:#e76624;--pos:51,140,237;--neg:235,98,99}}
*{box-sizing:border-box}body{margin:0 auto;max-width:980px;padding:32px 20px;background:var(--bg);color:var(--ink);
font:15px/1.5 system-ui,sans-serif}h1{font-size:26px;margin:0}h2{font-size:16px;margin:32px 0 8px}
p{color:var(--mute);margin:4px 0;max-width:75ch}.note{border-left:3px solid var(--s2);padding-left:12px;margin:16px 0}
.kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:12px 20px;margin:20px 0}
.kpi b{display:block;font-size:20px;font-weight:600;white-space:nowrap}.kpi span{color:var(--mute);font-size:13px}
svg{width:100%;height:auto;display:block;touch-action:pan-y}svg text{fill:var(--mute);font-size:12px}
.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:13px;font-variant-numeric:tabular-nums}
td,th{padding:4px 8px;text-align:right;border-bottom:1px solid var(--line)}
th:first-child,td:first-child{text-align:left}
th{color:var(--mute);font-weight:500}.key{display:flex;gap:18px;color:var(--mute);font-size:13px}
.key i{display:inline-block;width:14px;height:3px;border-radius:2px;margin-right:6px;vertical-align:middle}
#tip{position:fixed;pointer-events:none;background:var(--bg);border:1px solid var(--line);border-radius:6px;
padding:6px 10px;font-size:13px;display:none}
"""
_JS = """
const D=JSON.parse(document.getElementById('d').textContent),tip=document.getElementById('tip');
document.querySelectorAll('svg[data-plot]').forEach(v=>{const c=v.querySelector('.cross');
const move=e=>{const r=v.getBoundingClientRect(),x=(e.clientX-r.left)/r.width*920;
const i=Math.max(0,Math.min(D.t.length-1,Math.round((x-48)/860*(D.t.length-1))));
const px=48+i/(D.t.length-1)*860;c.setAttribute('x1',px);c.setAttribute('x2',px);c.style.display='';
tip.replaceChildren();[D.t[i],...D[v.dataset.plot].map(s=>s.n+': '+s.v[i])].forEach(l=>{
const d=document.createElement('div');d.textContent=l;tip.append(d)});
tip.style.display='block';tip.style.left=Math.min(e.clientX+14,innerWidth-tip.offsetWidth-8)+'px';
tip.style.top=e.clientY+14+'px'};
v.addEventListener('pointermove',move);v.addEventListener('pointerdown',move);
v.addEventListener('pointerleave',()=>{c.style.display='none';tip.style.display='none'})});
"""


def _ticks(lo: float, hi: float, n: int = 4) -> np.ndarray:
    raw = (hi - lo) / n or 1.0
    mag = 10 ** np.floor(np.log10(raw))
    step = min((m * mag for m in (1, 2, 2.5, 5, 10)), key=lambda s: abs(s - raw))
    return np.arange(np.ceil(lo / step) * step, hi + step * 1e-6, step)


def _plot(name: str, dates, lines: list[tuple[np.ndarray, str]], height: int, fmt, label: str, area=False,
          log=False) -> str:
    x0, x1, y0, y1 = 48, 908, 12, height - 26
    f = np.log if log else (lambda v: v)
    lo, hi = min(v.min() for v, _ in lines), max(v.max() for v, _ in lines)
    if hi - lo < 1e-9:
        lo, hi = lo - 0.01, hi + 0.01
    a, b = f(lo), f(hi)

    def Y(v):
        return y1 - (f(v) - a) / (b - a) * (y1 - y0)

    out = [f'<svg viewBox="0 0 920 {height}" data-plot="{name}" role="img" aria-label="{html.escape(label)}">']
    for v in _ticks(lo, hi):
        if log and v <= 0:
            continue
        out.append(f'<line x1="{x0}" x2="{x1}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="var(--line)"/>'
                   f'<text x="{x0 - 6}" y="{Y(v) + 4:.1f}" text-anchor="end">{fmt(v)}</text>')
    n = len(dates)
    years = [i for i in range(1, n) if dates[i].year != dates[i - 1].year]
    for i in years[:: max(1, len(years) // 9)]:
        out.append(f'<text x="{x0 + i / (n - 1) * (x1 - x0):.0f}" y="{height - 6}" text-anchor="middle">'
                   f"{dates[i].year}</text>")
    for v, color in lines:
        pts = " ".join(f"{x0 + i / (n - 1) * (x1 - x0):.1f},{Y(k):.1f}" for i, k in enumerate(v))
        if area:
            out.append(f'<polygon points="{x0},{Y(hi):.1f} {pts} {x1},{Y(hi):.1f}" fill="{color}" opacity=".12"/>')
        out.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2" stroke-linejoin="round"/>')
    out.append(f'<line class="cross" y1="{y0}" y2="{y1}" stroke="var(--mute)" style="display:none"/></svg>')
    return "".join(out)


def tearsheet(strategy, result: dict, data_label: str) -> str:
    """HTML for the dictionary returned by `audit.evaluate`. `data_label` says what data was used."""
    row, net = result["row"], result["net"]
    rf = net - result["excess"]
    bench = result["bench"] + rf
    step = max(1, len(net) // 860)
    keep = np.unique(np.append(np.arange(0, len(net), step), len(net) - 1))
    eq, be = (1 + net).cumprod(), (1 + bench).cumprod()
    dd = drawdown(net)
    dates = net.index[keep]
    e, b, d = eq.to_numpy()[keep], be.to_numpy()[keep], dd.to_numpy()[keep]
    payload = {"t": [str(x.date()) for x in dates],
               "eq": [{"n": "Strategy", "v": [f"{x:.2f}" for x in e]},
                      {"n": "Benchmark", "v": [f"{x:.2f}" for x in b]}],
               "dd": [{"n": "Drawdown", "v": [f"{x:.1%}" for x in d]}]}
    month = (1 + net).groupby([net.index.year, net.index.month]).prod().sub(1).unstack().reindex(columns=range(1, 13))
    year = (1 + net).groupby(net.index.year).prod() - 1
    cap = float(np.nanquantile(np.abs(month.to_numpy()), 0.95)) or 0.01

    def cell(v):
        if pd.isna(v):
            return "<td></td>"
        return (f'<td style="background:rgba(var(--{"pos" if v >= 0 else "neg"}),{min(abs(v) / cap, 1) * 0.45:.2f})">'
                f"{v * 100:.1f}</td>")

    heat = "".join(f"<tr><td>{y}</td>{''.join(cell(v) for v in month.loc[y])}<td>{year[y] * 100:.1f}</td></tr>"
                   for y in month.index)
    kpi = [("Sharpe", f"{row['sharpe']:.2f}"), ("90% interval", f"{row['ci_lo']:.2f} to {row['ci_hi']:.2f}"),
           ("Return p.a.", f"{row['cagr']:.1%}"), ("Volatility", f"{row['vol']:.1%}"),
           ("Max drawdown", f"{row['max_dd']:.1%}"), ("Alpha t-stat", f"{row['alpha_t']:.1f}"),
           ("Beta", f"{row['beta']:.2f}"), ("Turnover p.a.", f"{row['turnover']:.1f}x"),
           ("Cost drag p.a.", f"{row['cost_drag']:.2%}")]
    checks = {"profit": (row["sharpe"] > 0, f"Sharpe {row['sharpe']:.2f}"),
              "significant": (row["ci_lo"] > 0, f"lower bound {row['ci_lo']:.2f}"),
              "stable": (min(row["sharpe_h1"], row["sharpe_h2"]) > 0,
                         f"{row['sharpe_h1']:.2f} then {row['sharpe_h2']:.2f}"),
              "cost_proof": (row["sharpe_3x"] > 0, f"{row['sharpe_3x']:.2f} at triple costs"),
              "robust": (row["near_positive"] >= 0.8, f"{row['near_positive']:.0%} of {row['neighbours']} neighbours"),
              "alpha": (row["alpha_t"] > 1.96, f"t = {row['alpha_t']:.1f}")}
    gates = "".join(f"<tr><td>{html.escape(GATES[k])}</td><td>{note}</td><td>{'✓ pass' if ok else '✗ fail'}</td></tr>"
                    for k, (ok, note) in checks.items())
    heads = "".join(f"<th>{pd.Timestamp(2000, k, 1):%b}</th>" for k in range(1, 13))
    drawn = _plot("dd", dates, [(d, "var(--s1)")], 170, lambda v: f"{v:.0%}", "Drawdown", area=True)
    esc = html.escape
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(strategy.name)}</title>
<style>{_CSS}</style><h1>{strategy.id:03d} {esc(strategy.name)}</h1>
<p>{esc(strategy.edge)}</p><p class="note">Data: {esc(data_label)}. {row['start']} to {row['end']}, net of costs.</p>
<div class="kpi">{''.join(f'<div><span>{k}</span><b>{v}</b></div>' for k, v in kpi)}</div>
<h2>Growth of 1, log scale</h2><div class="key"><span><i style="background:var(--s1)"></i>Strategy</span>
<span><i style="background:var(--s2)"></i>Benchmark ({esc(strategy.universe)})</span></div>
{_plot('eq', dates, [(b, 'var(--s2)'), (e, 'var(--s1)')], 300, lambda v: f'{v:.4g}', 'Growth of 1', log=True)}
<h2>Drawdown</h2>{drawn}
<h2>Monthly returns, %</h2><div class="scroll"><table><tr><th>Year</th>{heads}<th>Year</th></tr>
{heat}</table></div>
<h2>Gates</h2><div class="scroll"><table><tr><th>Gate</th><th>Measured</th><th>Result</th></tr>{gates}</table></div>
<p>The seventh gate, the deflated Sharpe ratio, needs the whole collection: run quant101 audit.</p>
<h2>How it fails</h2><p>{esc(strategy.breaks)}</p>
<p>Research and education only. Not investment advice.</p>
<div id="tip"></div><script type="application/json" id="d">{json.dumps(payload)}</script>
<script>{_JS}</script></html>"""
