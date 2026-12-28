"""Compare your own derivation with the library in Python and in the browser."""
import json, re, subprocess, sys
from pathlib import Path
import pymacro101 as pm
from pymacro101._live import Graph, State, Scene, fit
REPO = Path(__file__).resolve().parents[1]
NODE = r'''
const {Scene, Engine} = require("%s/src/pymacro101/web/live.js");
const jobs = JSON.parse(require("fs").readFileSync(0,"utf8")); const eng = new Map();
const out = jobs.map(({page, now, years}) => { return (years===null ? [new Engine(page.model).run(now)] : new Engine(page.model).path(now, years)); });
process.stdout.write(JSON.stringify(out));
''' % REPO
def page_of(g): return json.loads(re.search(r'id="page">(.*?)</script>', g.page(), re.S)[1])
def moved(g, now=None, year=None):
    """the graph after a student moved sliders (and the clock)"""
    return Graph(g._engine, g._before, State(**{**g._state.__dict__, "now": g._state.now | (now or {}), **({} if year is None else {"year": year})}), g._picture)
def sliders(g): return {s["letter"]: list(s["values"]) for s in g._picture.sliders}
def grid(g, letters=None):
    """every value of every slider, one at a time, as dicts of changed numbers"""
    return [{i: v} for i, vs in sliders(g).items() if not letters or i in letters for v in vs]
def corners(g):
    """all combinations of the two ends of every slider"""
    from itertools import product
    S = sliders(g); return [dict(zip(S, c)) for c in product(*((v[0], v[-1]) for v in S.values()))]
def python_values(g, nows, years=None):
    e = g._engine; full = [g._state.now | n for n in nows]
    return [[e.run(n)] if years is None else e.path(n, years) for n in full]
def browser_values(g, nows, years=None):
    page = page_of(g); jobs = [{"page": {"model": page["model"]}, "now": g._state.now | n, "years": years} for n in nows]
    r = subprocess.run(["node", "-e", NODE], input=json.dumps(jobs), capture_output=True, text=True); assert r.returncode == 0, r.stderr[:2000]
    return json.loads(r.stdout)
def steps(g, now): return moved(g, now).steps
def text(g, now=None, year=None): return moved(g, now, year).text
def drawn(g, now=None, year=None):
    """visible traces as drawn, after a move"""
    h = moved(g, now, year); sc = h._scene; d, l = sc.resolve(h._picture.data), sc.resolve(h._picture.layout); fit(d, l, sc.resolve(getattr(h._picture, "legend", None) or []))
    return [t for t in d if t.get("visible") is not False], l


def lesson(name):
    """a file with the words that a lesson has for this version of the library. The file in notebooks/ can still load the
    version before (tools/edition.py)"""
    import tempfile
    sys.path.insert(0, str(REPO / "tools"))
    from build_notebook import NOTEBOOKS, build
    file = Path(tempfile.gettempdir()) / f"pymacro101-{name}-{id(NOTEBOOKS)}.ipynb"
    file.write_text(json.dumps(build(NOTEBOOKS[name]), ensure_ascii=False), encoding="utf-8")
    return file
