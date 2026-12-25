"""`quant101`: browse, test and run the strategies from a terminal."""
from __future__ import annotations

import argparse
import re
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

from . import __version__
from .data import DataError, diagnose, load_market, open_source
from .registry import FAMILIES, get, load_all
from .universe import UNIVERSES

TEMPLATE = '''"""{title}

Edge: Who is on the other side, and why do they keep paying?
Rules: What to hold and when to change it, in plain words.
Breaks: The market in which this loses money.
Source: original | Designed for this repository
"""
import numpy as np

from quant101.sdk import Market, by_risk, every, lookback, strategy


@strategy("{family}", "{universe}", effect="{effect}", grid={{"n": [63, 252]}})
def signal(m: Market, n: int = 126):
    # Row t may use data up to the close of session t. It is filled at the next open.
    return every(by_risk(m, np.sign(lookback(m, n))), "M")
'''


def _params(items):
    out = {}
    for item in items or []:
        k, _, v = item.partition("=")
        if not _:
            raise SystemExit(f"parameters look like name=value, got '{item}'")
        for cast in (int, float):
            try:
                v = cast(v)
                break
            except ValueError:
                pass
        out[k] = v
    return out


def _label(source) -> str:
    import os

    spec = source or os.environ.get("QUANT101_SOURCE", "synthetic")
    if spec == "synthetic":
        return "SYNTHETIC MARKET with no edge planted (a placebo). Use --source for real data"
    name, _, arg = spec.partition(":")
    return f"{name}:{Path(arg).name}" if arg else name  # reports get shared, so no local paths


def _market(a, s):
    return load_market(s.universe, a.source, a.start, a.end, a.symbols.split(",") if a.symbols else None, a.cash)


def cmd_list(a):
    fam = None
    for s in load_all().values():
        text = f"{s.slug} {s.name} {s.edge} {s.universe} {s.effect}".lower()
        if (a.family and s.family != a.family) or (a.search and a.search.lower() not in text):
            continue
        if s.family != fam:
            fam = s.family
            print(f"\n{FAMILIES[fam]}")
        print(f"  {s.id:03d}  {s.slug:32s} {s.name}")


def cmd_show(a):
    s = get(a.key)
    print(f"{s.id:03d} {s.name}  ({FAMILIES[s.family]})\n\nEdge    {s.edge}\n")
    print(f"Rules   {s.rules}\n\nBreaks  {s.breaks}\n")
    print(f"Source  {s.origin} | {s.source}\nTrades  {s.universe}: {' '.join(UNIVERSES[s.universe].symbols)}")
    print(f"Params  {s.params}\nGrid    {s.grid}\nCode    {sys.modules[s.module].__file__}")


def cmd_run(a):
    from .audit import evaluate

    s = get(a.key)
    m = _market(a, s)
    if a.set:
        from dataclasses import replace

        unknown = set(_params(a.set)) - set(s.params)
        if unknown:
            raise SystemExit(f"{s.slug} has no parameter {', '.join(sorted(unknown))}. It has: {', '.join(s.params)}")
        s = replace(s, params={**s.params, **_params(a.set)})
    res = evaluate(s, m)
    r = res["row"]
    print(f"{s.id:03d} {s.name}\nData: {_label(a.source)}, {r['start']} to {r['end']}\n")
    for k, v in (("Sharpe, net", f"{r['sharpe']:.2f}   (90% interval {r['ci_lo']:.2f} to {r['ci_hi']:.2f})"),
                 ("Sharpe before costs", f"{r['sharpe_gross']:.2f}"), ("Return p.a.", f"{r['cagr']:.1%}"),
                 ("Volatility", f"{r['vol']:.1%}"), ("Max drawdown", f"{r['max_dd']:.1%}"),
                 ("Benchmark Sharpe", f"{r['bench_sharpe']:.2f}"),
                 ("Alpha t-stat, beta", f"{r['alpha_t']:.1f}, {r['beta']:.2f}"),
                 ("Turnover p.a.", f"{r['turnover']:.1f}x"),
                 ("Neighbour settings", f"{r['near_positive']:.0%} of {r['neighbours']} positive")):
        print(f"  {k:22s}{v}")
    if a.html:
        from .report import tearsheet

        Path(a.html).write_text(tearsheet(s, res, _label(a.source)), encoding="utf-8")
        print(f"\nTear sheet: {a.html}")


def _audit_one(job):
    from .audit import evaluate, lookahead_violations

    key, source, start, end, cash = job
    s = get(key)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            m = load_market(s.universe, source, start, end, cash_rate=cash)
            leaks = lookahead_violations(s, m, cuts=3)
            if leaks:
                return s.id, None, leaks[0]
            return s.id, evaluate(s, m), None
        except (DataError, RuntimeError, KeyError) as e:
            return s.id, None, f"{type(e).__name__}: {e}"


def cmd_audit(a):
    from .audit import finalise

    ids = [get(k).id for k in a.keys] if a.keys else list(load_all())
    done, skipped = {}, {}
    with ProcessPoolExecutor(a.workers) as ex:
        for i, res, why in ex.map(_audit_one, [(i, a.source, a.start, a.end, a.cash) for i in ids]):
            if res is None:
                skipped[i] = why
            else:
                done[i] = res
            print(f"\r{len(done) + len(skipped)}/{len(ids)}", end="", file=sys.stderr)
    print(file=sys.stderr)
    if not done:
        raise SystemExit("nothing could be audited. First reason: " + next(iter(skipped.values())))
    df = finalise([r["row"] for r in done.values()], {i: r["excess"] for i, r in done.items()},
                  {i: r["near"] for i, r in done.items()})
    print(f"Data: {_label(a.source)}. {len(df)} strategies, {df.attrs['trials']} configurations tried.\n")
    show = df.sort_values(["gates", "sharpe"], ascending=False)
    print(show[["slug", "grade", "gates", "sharpe", "ci_lo", "max_dd", "alpha_t", "dsr"]].round(2).to_string())
    if skipped:
        print(f"\nSkipped {len(skipped)}:")
        for i, why in skipped.items():
            print(f"  {i:03d} {why}")
    if a.out:
        df.to_csv(a.out)
        print(f"\nFull table: {a.out}")


def cmd_lab(a):
    from .lab import run_lab

    df = run_lab(a.keys or None, a.seeds, a.years, a.workers, log=print)
    print(f"\n{int(df.passes.sum())} of {len(df)} earn from their claimed effect and nothing without it")
    if a.out:
        if Path(a.out).exists():  # update these rows and keep the others
            old = pd.read_csv(a.out, index_col="id")
            df = pd.concat([old[~old.index.isin(df.index)], df]).sort_index()
        df.to_csv(a.out)


def cmd_walk(a):
    from .walkforward import walk_forward

    s = get(a.key)
    r = walk_forward(s, _market(a, s), a.train, a.test)
    print(f"{s.id:03d} {s.name}\nData: {_label(a.source)}\n\n{r['picks'].to_string(index=False)}\n")
    print(f"Out-of-sample Sharpe  tuned on the past {r['sharpe_oos']:.2f}, defaults {r['sharpe_defaults']:.2f}")
    print(f"Probability of backtest overfitting  {r['pbo']:.0%}")


def cmd_combine(a):
    from .engine import run
    from .portfolio import combine, excess_table
    from .stats import sharpe

    res = {}
    for k in a.keys:
        s = get(k)
        m = _market(a, s)
        res[s.slug] = run(s.orders(m), m, UNIVERSES[s.universe])
    if len({r.ann for r in res.values()}) > 1:
        raise SystemExit("crypto and exchange-traded strategies have different calendars; combine them separately")
    ann = next(iter(res.values())).ann
    x = excess_table(res)
    port, w = combine(x, a.method, target=a.target)
    print(f"Data: {_label(a.source)}\n\nCorrelation\n{x.corr().round(2).to_string()}\n")
    table = pd.DataFrame({"sharpe": {c: sharpe(x[c].reindex(port.index).fillna(0), ann) for c in x},
                          "weight now": w.iloc[-1].round(3)})
    print(table.round(2).to_string())
    print(f"\nPortfolio ({a.method}) Sharpe {sharpe(port, ann):.2f}, volatility {port.std() * ann**0.5:.1%}")


def cmd_signal(a):
    from .execution import latest_signal

    sig = latest_signal(a.key, a.source, a.symbols.split(",") if a.symbols else None)
    print(f"{sig.strategy}, decided at the close of {sig.asof.date()}. Data: {_label(a.source)}")
    for name, leg in (("next open", sig.at_open), ("next close", sig.at_close)):
        if leg is None:
            print(f"\n{name}: no order, keep the current position")
        else:
            held = leg[leg != 0]
            print(f"\n{name}: " + ("hold cash" if held.empty else "target weights\n" + held.round(4).to_string()))


def cmd_doctor(a):
    src = open_source(a.source)
    if src is None:
        raise SystemExit("doctor checks your data: pass --source")
    names = a.symbols.split(",") if a.symbols else sorted({s for u in UNIVERSES.values() for s in u.symbols})
    found, bad = 0, 0
    for s in names:
        try:
            notes = diagnose(src.prices(s), s)
        except (KeyError, FileNotFoundError):
            if a.symbols:
                print(f"{s:8s} missing")
            continue
        except DataError as e:
            print(f"{s:8s} ERROR {e}")
            bad += 1
            continue
        found += 1
        print(f"{s:8s} {'; '.join(notes) or 'ok'}")
    ready = []
    for s in load_all().values():
        u = UNIVERSES[s.universe]
        have = sum(_has(src, x) for x in u.symbols)
        enough = have == len(u.symbols) or (not u.roles and have >= 4)
        lacks = [a for a in s.needs if src.series(a) is None]
        ready += [s.id] if enough and not lacks else []
    print(f"\n{found} usable, {bad} broken. {len(ready)} of 101 strategies can run on this data.")
    raise SystemExit(1 if bad else 0)


def _has(src, symbol, memo={}):  # noqa: B006  (the shared default is the cache)
    key = (id(src), symbol)
    if key not in memo:
        try:
            memo[key] = src.prices(symbol) is not None
        except (KeyError, FileNotFoundError):
            memo[key] = False
    return memo[key]


def cmd_new(a):
    if not re.fullmatch(r"[a-z][a-z0-9_]+", a.slug):
        raise SystemExit("the slug is lower_case_with_underscores")
    path = Path(__file__).parent / "strategies" / a.family / f"s{max(load_all()) + 1:03d}_{a.slug}.py"
    path.write_text(TEMPLATE.format(title=a.slug.replace("_", " ").capitalize(), family=a.family,
                                    universe=a.universe, effect=a.effect), encoding="utf-8")
    print(f"Wrote {path}\nNext: edit it, then run  quant101 lab {a.slug}")


def main(argv=None) -> None:
    from .synthetic import EFFECTS

    p = argparse.ArgumentParser(prog="quant101", description="101 quantitative strategies, tested honestly.")
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="cmd", required=True)

    data = argparse.ArgumentParser(add_help=False)
    data.add_argument("--source", help="synthetic (default), csv:FOLDER, a registered name, or module:Factory")
    data.add_argument("--start")
    data.add_argument("--end")
    data.add_argument("--symbols", help="comma-separated replacement universe")
    data.add_argument("--cash", type=float, default=0.0, help="annual cash rate if the source has no UST3M")

    def add(name, fn, text, parents=()):
        q = sub.add_parser(name, help=text, description=text, parents=list(parents))
        q.set_defaults(fn=fn)
        return q

    q = add("list", cmd_list, "list strategies")
    q.add_argument("--family", choices=FAMILIES)
    q.add_argument("--search")
    add("show", cmd_show, "explain one strategy").add_argument("key")
    q = add("run", cmd_run, "backtest one strategy", [data])
    q.add_argument("key")
    q.add_argument("--set", nargs="*", metavar="NAME=VALUE")
    q.add_argument("--html", metavar="FILE", help="write a tear sheet")
    q = add("audit", cmd_audit, "grade strategies through the seven gates", [data])
    q.add_argument("keys", nargs="*")
    q.add_argument("--out")
    q.add_argument("--workers", type=int, default=4)
    q = add("lab", cmd_lab, "controlled experiment: planted effect against placebo")
    q.add_argument("keys", nargs="*")
    q.add_argument("--seeds", type=int, default=8)
    q.add_argument("--years", type=float, default=10)
    q.add_argument("--workers", type=int)
    q.add_argument("--out")
    q = add("walk", cmd_walk, "walk-forward parameter selection", [data])
    q.add_argument("key")
    q.add_argument("--train", type=float, default=2)
    q.add_argument("--test", type=float, default=1)
    q = add("combine", cmd_combine, "portfolio of strategies", [data])
    q.add_argument("keys", nargs="+")
    q.add_argument("--method", choices=("equal", "invvol", "erc"), default="erc")
    q.add_argument("--target", type=float)
    add("signal", cmd_signal, "targets for the next session", [data]).add_argument("key")
    add("doctor", cmd_doctor, "check your data before you trust a backtest", [data])
    q = add("new", cmd_new, "scaffold a strategy")
    q.add_argument("slug")
    q.add_argument("--family", choices=FAMILIES, required=True)
    q.add_argument("--universe", choices=UNIVERSES, default="multi_asset")
    q.add_argument("--effect", choices=EFFECTS, default="trend")
    a = p.parse_args(argv)
    warnings.showwarning = lambda msg, *_, **__: print(f"note: {msg}", file=sys.stderr)
    try:
        a.fn(a)
    except KeyError as e:
        raise SystemExit(f"error: {e.args[0]}") from None
    except (DataError, ValueError, RuntimeError, NotImplementedError) as e:
        raise SystemExit(f"error: {e}") from None
    except BrokenPipeError:
        sys.stderr.close()


if __name__ == "__main__":
    main()
