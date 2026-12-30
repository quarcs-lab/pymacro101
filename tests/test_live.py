"""The graph in the browser and the graph in Python are the same picture, wherever the sliders stand."""

import json
import math
import random
import re
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest

import pymacro101 as pm
from pymacro101._live import ONE, Scene, fit
from pymacro101._words import figures, near, show


def page_of(graph) -> dict:
    return json.loads(re.search(r'id="page">(.*?)</script>', graph.page(), re.S)[1])


FIRST_MODEL = """
    Y = 400, share = 0.6, G = 72, NX = 8
    C = share Y           # consumption
    I = Y - C - G - NX    # new tools
"""
WORKER = """fish = 4, shoes = 1
price of shoes = fish / shoes"""


NERVOUS = pm.learn.debt("debt = 0.5, deficit = 0.01, i = 0.04, g = 0.05 \n Δdebt = (i - g) debt + deficit").change(
    "i = 0.02 + 0.04 debt"
)


ISLAND = pm.learn.economy("""
    s = 0.2, m = 1/2, e = 0, past π = 2, K = 1077, potential Y = 700
    loan rate = 2 + m (π - 2)
    x = -2 (loan rate - 2)
    π = past π + x / 2 + e
    Y = potential Y (1 + x / 100)
    ΔK = (s - (loan rate - 2) / 100) potential Y - 0.1 K
    Δpotential Y = (0.02 + ΔK / (3 K)) potential Y
""")
PERSON = pm.learn.economy("""
    A = 2, s = 0.2, d = 0.1, k = 8, b = 2, m = 1/2, v = 1/2, target = 2, past π = 2, a = 0, e = 0
    potential y = A k^(1/3)
    x = a - b m (π - target)
    π = past π + v x + e
    y = potential y × (1 + x / 100)
    Δk = s y - d k
""")


def all_graphs() -> dict:
    one, whole = pm.production(A=2, k=8), pm.production(A=2, K=800, L=100)
    usa, mainland = pm.production(country="United States"), pm.production(A=6, k=64, name="Mainland")
    typed = pm.learn.production("A = 2, k = 8, y = A k^(1/2)")
    solow = pm.learn.model("A = 2, s = 0.2, d = 0.1, k = 1 \n y = A k^(1/3) \n Δk = s y - d k")
    market = pm.learn.model("a = 200, w = ? \n L = a - 20 w \n L = 20 + 10 w")
    short = pm.learn.model("m = 0.5, v = 1, e = 0, past π = 2 \n x = -2 m (π - 2) \n π = past π + v x + e")
    graphs = {f"one {g}": one.plot(g) for g in ("income", "shares")}
    graphs |= {f"whole {g}": whole.plot(g) for g in whole.graphs if g != "world"}
    graphs |= {f"after a change {g}": whole.change(K=2000, A=3).plot(g) for g in whole.graphs if g != "world"}
    graphs |= {"usa": usa.plot(), "world": usa.plot("world"), "gaps": usa.compare("India", "Peru", "Norway").plot()}
    graphs |= {"two": mainland.compare(one).plot(), "two countries": usa.compare("India").plot()}
    graphs |= {"check": typed.check().plot(), "other equation": typed.change("y = A k^(1/3)").plot()}
    graphs |= {"predict": one.predict(k=64, y=32), "predict A": one.predict("A = 6", "w = 1")}
    graphs |= {"many": one.simulate(k=[1, 8, 27]).plot("w"), "lines": solow.plot(x="k", y=["s y", "d k", "y"])}
    graphs |= {"years": solow.simulate(years=50).plot(), "other years": solow.change(s=0.3).simulate(years=9).plot("k")}
    graphs |= {"market": market.plot(x="a", y="L"), "shock": short.simulate(years=9, e={1: 2}).plot("π")}
    hits = {
        "growth": pm.growth(1, 3),
        "saving": pm.saving(k=1),
        "more saving": pm.saving().change(s=0.3),
        "ideas": pm.ideas().change(share=0.1),
        "debt": pm.debt().change(i=0.06),
        "debt with lenders": NERVOUS,
        "debt on the border": NERVOUS.change(deficit=0.004, debt=0.55),
        "debt with other equations": pm.learn.debt(
            "debt = 0.5, g = 0.05 \n i = 0.04 \n deficit = 0.02 - 0.03 debt \n Δdebt = (i - g) debt + deficit"
        ),
        "real debt": pm.debt(country="Ghana", other="Japan"),
        "jobs": pm.jobs(),
        "labor": pm.labor(floor=6).change(demand=170),
        "spending": pm.spending(),
        "spending of a bad year": pm.spending(a=-2, R=1),
        "rounds": pm.spending(first=-1, share=0.5),
        "many years": pm.spending(R=[2, 3, 1], a=[0, 0, -4]),
        "real spending": pm.spending(country="Spain"),
        "policy": pm.policy(a=-2),
        "policy of a bad year": pm.policy(a=-10, i=1, inflation=1),
        "several banks": pm.policy(i=[4, 3, 5, 9], inflation=[2, 2, 2, 7]),
        "real bank": pm.policy(country="Japan", other="Brazil"),
        "inflation": pm.inflation(start=6, x=-2, years=4),
        "gaps of each year": pm.inflation(start=6, x=[-2, -4, -2], e=[1, 1]),
        "trust": pm.learn.inflation(
            "past π = 2, v = 1/2, x = 0, e = 0, expected π = 2 \n π = expected π + v x + e"
        ).change(x=2),
        "shocks": pm.shocks(e=3),
        "demand shock": pm.shocks(a=2, years=4),
        "terrible years": pm.shocks(a=-10, years=2),
        "new target": pm.shocks(target=1),
        "typed trust": pm.learn.shocks(
            "m = 1/2, target = 2, b = 2, v = 1/2, past π = 2, a = 0, e = 0 \n x = a - b m (π - target) \n π = target + v x + e"
        ).change(e=3),
        "accounts": pm.accounts().change(I=90, imports=82),
        "money": pm.money(),
        "cycle": pm.cycle(),
        "economy": pm.economy(e=3).change(s=0.3),
        "surprises": pm.economy(surprises=7),
        "crisis": pm.economy(a=-2, premium=4, years=3).change(m=1),
        "typed economy": ISLAND.change(e=3),
        "one person": PERSON.change(s=0.3),
        "economy of a country": pm.economy(country="Sweden", since=1991, a=-3).change(e=1),
        "worker": pm.learn.trade(WORKER),
        "worker who trades": pm.learn.trade(WORKER + "\nworld price = 3").change(world_price=5),
        "bolivia": pm.accounts(country="Bolivia"),
        "typed": pm.learn.money("M = 100, V = 4, Y = 200 \n M V = P Y \n P = ?"),
        "real cycle": pm.cycle(country="Japan"),
        "trade": pm.trade(),
        "trade at work": pm.trade(p=3, n=3, m=1),
        "exports and imports": pm.trade(country="Kenya", other="Viet Nam"),
        "balance": pm.balance(I=175).change(C=430),
        "saving and investment": pm.balance(country="Norway"),
        "saving of two countries": pm.balance(country="Kenya", other="Thailand"),
        "real growth": pm.growth(country="Bolivia"),
        "two real countries": pm.growth(country="South Korea", other="Ghana").change(growth=3),
        "currency": pm.currency().change(foreign=5),
        "flexible coin": pm.currency(fixed=False, a=-2).change(foreign=3, inflation=1),
        "typed coin": pm.learn.currency("P = 2 \n foreign P = 200 \n E × P = foreign P \n E = ?"),
        "real currency": pm.currency(country="Japan"),
        "two real currencies": pm.currency(country="Mexico", other="Türkiye", since=1994),
    }
    rounds = pm.learn.model("share = 1/2 \n first = -1 \n multiplier = 1/(1 - share) \n x = multiplier first")
    graphs |= {"typed rounds": rounds.plot(), "other share": rounds.change(share=0.8).plot()}
    graphs |= {
        f"{name} {g}": m.plot(g)
        for name, m in hits.items()
        if name not in ("typed", "typed coin", "debt with other equations")
        for g in m.graphs
        if (name, g)
        not in (("typed economy", "game"), ("one person", "gifts"))  # they miss a line that this graph needs
        and (name != "trust" or g not in ("busy", "rate", "plans"))  # these graphs are about people who remember
    }
    graphs |= {"other debt": hits["debt with other equations"].plot()}
    graphs |= {"typed coin": hits["typed coin"].change(P=2.5).plot()}
    rates = "r = 2, foreign R = 2, own R = 2, fixed = 0 \n R = own R + fixed × (foreign R - own R) \n E = 100 (1 + 5 (R - foreign R) / 100) \n x = -2 (R - r) - (R - foreign R)"
    graphs |= {"typed coin and rates": pm.learn.currency(rates).change(foreign_R=3).plot()}
    box = pm.learn.model("box = 14  # notes in a box, in units \n lost = 3 \n Δbox = -lost")
    graphs |= {"a box": box.plot("box") if "box" in box.graphs else box.simulate(years=9).plot("box")}
    graphs |= {"typed": hits["typed"].plot(), "more money": pm.money().change(M=200).plot()}
    ideas = pm.learn.ideas(
        "share = 0, z = 1, n = 0.01, L = 9, A = 8 \n ΔA = z share L \n ΔL = n L \n y = A^(1/2) (1 - share)"
    )
    graphs |= {"typed share": ideas.plot("share"), "typed share later": ideas.change(share=0.3).plot("share")}
    prices = pm.learn.model("one = 60, copy = 2, boxes = 20 \n cost = copy + one / boxes")
    graphs |= {"no end near zero": prices.plot(x="boxes", y=["cost", "copy"])}
    graphs |= {"two ways": pm.ideas().compare(pm.saving(k=1)).plot()}
    work = pm.learn.labor("w = ? \n L = 200 - 20 w \n L = 20 + 10 w")
    graphs |= {"typed labor": work.plot(), "typed labor later": work.change("L = 170 - 20 w").plot()}
    graphs |= {"typed floor": pm.learn.labor("w = 6 \n L = 170 - 20 w \n without a job = 20 + 10 w - L").plot()}
    graphs |= {"real jobs": pm.jobs(country="Spain"), "world of jobs": pm.jobs().plot("world", country="Niger")}
    graphs |= {"two real rates": pm.jobs(country="Brazil", other="Japan").change(level=9)}
    first = pm.learn.model(FIRST_MODEL, name="Islandia")
    for name, own in (("own model", first), ("own model later", first.change("G = 96", share=0.5))):
        graphs |= {name: own.plot(x="G", y="I"), f"{name}, two lines": own.plot(x="share", y=["C", "I"])}
    graphs |= {
        "real money": pm.money(country="Bolivia", other="Brazil"),
        "gaps in the data": pm.money(country="Ukraine"),
    }
    graphs |= {"real savings": pm.loan(country="Turkey"), "world of savings": pm.loan().plot("world", country="Egypt")}
    loans = pm.loan(), pm.loan().change(inflation=7), pm.loan(expected=20, inflation=30)
    budgets = pm.budget(), pm.budget(loans=5).change(loans=0), pm.budget(V=2, T=0)
    graphs |= {f"loan {k}": m for k, m in enumerate(loans)} | {f"budget {k}": m for k, m in enumerate(budgets)}
    graphs |= {"typed loan": pm.learn.loan("i = 4 \n π = 2 \n R = ? \n i = R + π").change(i=9)}
    hole = "G = 20, T = 15, ΔB = 0, V = 4, output growth = 3 \n ΔM = ? \n G = T + ΔB + ΔM"
    graphs |= {"typed budget": pm.learn.budget(hole)}
    graphs |= {
        "equal islands": pm.growth(1, 1, names=["Islandia", "Mainland"]),
        "lines cross": pm.growth(2, 1, start=120),
    }
    graphs |= {"since 1950": pm.growth(country="Japan", other="Bolivia", since=1950)}
    graphs |= {"bad years": pm.cycle().plot("world", country="Bolivia")}
    graphs |= {f"bad years {g}": pm.cycle().plot(g, country="Egypt") for g in ("gaps", "shock")}
    hole = "expected π = 2, a = -2, b = 2, r = 2 \n i = ? \n R = i - expected π \n x = a - b (R - r) \n x = 0"
    graphs |= {"typed rate": pm.learn.policy(hole), "typed rate later": pm.learn.policy(hole).change(a=-10)}
    graphs |= {"premium": pm.policy(premium=3), "a gap at the start": pm.policy(a=-2).change(b=1).change(i=2)}
    graphs |= {"no change of the bank": pm.policy(country="Euro area")}
    slump = pm.cycle(x=[-2, -4, -2])
    graphs |= {"slump": slump, "slump later": slump.change(x1=-6, x3=1), "good years": pm.cycle(x=3, years=8, g=0)}
    graphs |= {"until 2007": pm.cycle(country="Spain", until=2007), "jobs": pm.cycle(country="Spain").plot("jobs")}
    graphs |= {"until later": pm.cycle(country="Spain").change(until=2007, bend=0)}
    graphs |= {"a town": pm.cycle(output=[100, 103, 107, 104, 105, 110, 114, 118, 113, 117], name="My town")}
    graphs |= {"two waves": pm.inflation(country="Ghana", other="Egypt").plot("wave")}
    graphs |= {"long wave": pm.inflation(country="Bolivia", since=1981).plot("wave")}
    graphs |= {"basket": pm.inflation(country="Egypt"), "two baskets": pm.inflation(country="France", other="Japan")}
    graphs |= {"speed and inflation": pm.budget().plot(x="V", y="π"), "taxes and inflation": pm.budget().plot(x="T", y="π")}
    graphs |= {"money and price": pm.money().plot(x="M", y="P"), "gap and output": pm.cycle().plot(x="x", y="Y"), "gap and jobs": pm.cycle().plot(x="x", y="u")}
    graphs |= {"good years, one by one": pm.cycle(x=[4, 4]), "small island": pm.cycle(start=100)}
    graphs |= {"saving and rest": pm.saving().plot(x="s", y="y*"), "nothing to do with rest": pm.saving().plot(x="k", y="y*"), "length of a search": pm.jobs().plot(x="f", y="search")}
    graphs |= {"no new ideas": pm.ideas(z=0).plot("share"), "all tools are lost": pm.learn.saving("A = 0.5, s = 0.1, d = 0.1, k = 8 \n y = A k \n Δk = s y - d k").plot()}
    graphs |= {f"new equation {g}": whole.change("Y = A K^(1/2) L^(1/2)").plot(g) for g in ("income", "markets", "shares")}
    graphs = {name: g.plot() if hasattr(g, "graphs") else g for name, g in graphs.items()}
    return graphs


GRAPHS = all_graphs()


def places(graph, count: int = 5) -> list[dict]:
    """Some positions of the sliders: the ends, and a few in the middle."""
    rows, chance = [{}], random.Random(1)
    sliders = graph._picture.sliders
    for pick in (lambda v: v[0], lambda v: v[-1], *[chance.choice] * count):
        rows.append({s["letter"]: pick(s["values"]) for s in sliders})
    return rows


# Where a formula divides by zero, one computer finds exactly 0, and another one finds 0.00000000000001.
# So one says "no number", and the other one says a number with 17 digits. Both are the same place in the graph.
NO_END = 1e15


def same(a, b, where: str = "") -> None:
    if isinstance(a, dict):
        assert set(a) == set(b), where
        for k in a:
            same(a[k], b[k], f"{where}.{k}")
    elif isinstance(a, list):
        assert len(a) == len(b), where
        for i, (x, y) in enumerate(zip(a, b)):
            same(x, y, f"{where}[{i}]")
    elif isinstance(a, (int, float)) and not isinstance(a, bool):
        if not math.isfinite(a) or abs(a) > NO_END:
            assert b is None or abs(b) > NO_END, where
        else:
            assert b == pytest.approx(a, rel=1e-7, abs=1e-9), where
    else:
        assert a == b, where


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
def test_the_browser_draws_the_same_picture():
    jobs, mine = [], []
    for name, graph in GRAPHS.items():
        page = page_of(graph)
        for n, now in enumerate(places(graph)):
            clock, list_ = graph._picture.clock, graph._picture.places
            year = max(clock.get("first", 0), [0, 1, 5][n % 3]) if clock else None
            if list_ and list_.get("stays"):
                now = now | list_["list"][7 * n % len(list_["list"])]["numbers"]
            if (turns := graph._picture.game) is not None:
                now = {i: random.Random(n + len(i)).choice(turns["values"]) for i in turns["letters"]}
                year = [1, 20, 9][n % 3]
            jobs.append({"page": page, "now": now, "year": year})
            year = graph._state.year if year is None else year
            state = type(graph._state)(**{**graph._state.__dict__, "now": graph._state.now | now, "year": year})
            scene, p = Scene(graph._engine, graph._before, state), graph._picture
            data, layout = scene.resolve(p.data), scene.resolve(p.layout)
            legend = fit(data, layout, scene.resolve(p.legend or []))
            mine.append((f"{name} {now}", {"title": scene.resolve(p.title), "story": scene.story(p.story), "data": data, "layout": layout, "legend": legend, "moves": scene.resolve(p.moves or [])}))  # fmt: skip
    done = subprocess.run(["node", Path(__file__).parent / "live.js"], input=json.dumps(jobs), capture_output=True, text=True)  # fmt: skip
    assert done.returncode == 0, done.stderr
    for (name, a), b in zip(mine, json.loads(done.stdout), strict=True):
        same(a, b, name)


def test_a_number_half_way_goes_away_from_zero():
    """18.85 is 18.9 everywhere. The computer keeps 18.65 as 18.649999999999998, and this does not decide."""
    assert [near(v, 1) for v in (18.85, 18.65, 18.75, 0.05, -18.85, -18.65, -0.05)] == [18.9, 18.7, 18.8, 0.1, -18.9, -18.7, -0.1]
    assert [near(v, 1) for v in (18.849, -18.849, 18.6499, 0.0)] == [18.8, -18.8, 18.6, 0.0]
    assert [near(v) for v in (0.5, 1.5, 2.5, -2.5)] == [1, 2, 3, -3] and [near(v, 2) for v in (1.005, -1.005)] == [1.01, -1.01]
    assert near(33.95 - 15.1, 1) == near(18.85, 1) == 18.9  # the difference has dust
    assert [figures(v, 4) for v in (28805, 12.345, -12.345, 0.0)] == [28810, 12.35, -12.35, 0]
    assert [show(v) for v in (4.845, 1.005, 0.1235)] == ["4.85", "1.01", "0.124"] and np.isnan(near(np.nan, 1))


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
def test_the_browser_rounds_as_python_does():
    """Sentences come from `show` and `near`. Labels come from Plotly, which writes the lifted number with toFixed."""
    dice = random.Random(1)
    numbers = [k / 1000 for k in range(-3000, 3000)] + [round(dice.uniform(-300, 300), n % 4 + 1) for n in range(6000)]
    code = """const { near, show, lift } = require("./src/pymacro101/web/live.js");
        const told = JSON.parse(require("fs").readFileSync(0, "utf8")).map((x) => [
            [0, 1, 2].map((n) => near(x, n)), show(x), [0, 1, 2].map((n) => Number(lift(x).toFixed(n))), Number((lift(x) * 100).toFixed(1))]);
        process.stdout.write(JSON.stringify(told));"""
    done = subprocess.run(["node", "-e", code], input=json.dumps(numbers), capture_output=True, text=True, cwd=Path(__file__).parent.parent)  # fmt: skip
    assert done.returncode == 0, done.stderr
    for x, (rounded, words, label, percent) in zip(numbers, json.loads(done.stdout), strict=True):
        mine = [near(x, n) for n in (0, 1, 2)]
        assert (rounded, words, label, percent) == (mine, show(x).replace("-", "−"), mine, near(100 * x, 1)), x


@pytest.mark.parametrize("push", [-3, -1, 0, 1, 3])
def test_the_axis_is_the_same_on_every_processor(monkeypatch, push):
    """Prices have no end where V = 10. The last digit of a root depends on the processor, and the picture does not."""
    root = np.cbrt
    monkeypatch.setattr(np, "cbrt", lambda x: root(x) + push * np.spacing(root(x)))
    graph = pm.budget().plot(x="V", y="π")
    extreme = {"G": 10.0, "T": 0.0, "ΔB": 0.0, "V": 1.0, "output growth": -5.0}
    state = type(graph._state)(**{**graph._state.__dict__, "now": graph._state.now | extreme})
    scene = Scene(graph._engine, graph._before, state)
    data, layout = scene.resolve(graph._picture.data), scene.resolve(graph._picture.layout)
    assert data[0]["x"][-1] == 10
    assert layout["yaxis"]["range"] == [pytest.approx(-3.64077669903), 500]
    assert data[3]["visible"] is False  # the arrow is too short for this axis


def test_a_curve_without_an_end_has_no_highest_point():
    assert ONE["max"]([1.0, 3444.0, 1.85e17, math.inf, math.nan]) == 3444
    assert ONE["min"]([1.0, -3444.0, -1.85e17, -math.inf, math.nan]) == -3444


@pytest.mark.parametrize("name", GRAPHS)
def test_every_slider_works_in_every_graph(name):
    graph = GRAPHS[name]
    for now in places(graph, 1):
        graph_now = type(graph)(graph._engine, graph._before, type(graph._state)(**{**graph._state.__dict__, "now": graph._state.now | now}), graph._picture)  # fmt: skip
        assert len(graph_now.figure.data) > 0
        assert not re.search(r"\?(?<![a-z*]\?)", graph_now.text)  # a number without an answer
        for axis in ("xaxis", "yaxis"):
            low, high = getattr(graph_now.figure.layout, axis).range or (0, 1)
            assert low < high


def test_the_start_stays_in_the_graph():
    graph = pm.production(A=2, k=8).change(k=64, A=3).plot()
    shown = [t for t in graph.figure.data if t.visible is not False]
    assert len(shown) == 6  # the curve and the point of the start, both of now, and two arrows
    assert graph.text.startswith(
        "With 1.5 times the productivity and 8 times the tools per person, Islandia has 3 times"
    )
    calm = pm.production(A=2, k=8).plot()
    assert len([t for t in calm.figure.data if t.visible is not False]) == 2  # the curve and the point


@pytest.mark.parametrize(
    "calm, moved, top",
    [
        (pm.ideas(share=0, z=0.5, n=0.02, L=100, A=125), {"share": 0.05}, 10),
        (pm.saving(k=8), {"s": 0.3}, 8),
    ],
)
def test_the_axis_stays_when_a_slider_moves(calm, moved, top):
    """Two pictures of the same graph, before and after a move, have the same scale."""
    before, after = (g.plot("path").figure.layout.yaxis.range for g in (calm, calm.change(**moved)))
    assert before == after == (0, pytest.approx(top))


def test_a_slider_stops_at_the_numbers_of_the_model():
    sliders = {s["letter"]: s["values"] for s in pm.production(A=2, k=8).plot()._picture.sliders}
    assert {2, 6} <= set(sliders["A"]) and {1, 8, 27, 64} <= set(sliders["k"])
    assert min(sliders["A"]) > 0
    assert [s["letter"] for s in pm.production(A=2, k=8).plot(sliders=["A"])._picture.sliders] == ["A"]
    steps = {round(b - a, 9) for a, b in zip(sliders["A"], sliders["A"][1:])}
    assert len(steps) == 1


def test_the_page_is_safe_and_stands_alone(tmp_path):
    bad = "</script><script>alert(1)</script>"
    graph = pm.learn.model(f"A = 2 # {bad}\nk = 8\ny = A k # {bad}", name=bad).plot(x="k", y="y")
    page = graph.page()
    assert "alert(1)</script>" not in page and page.count("<script") == 2
    assert "&lt;/script&gt;" in graph._repr_html_()
    file = pm.save(graph, tmp_path / "page.html")
    assert file.read_text(encoding="utf-8") == page
    assert "@PAGE@" not in page


def test_predict():
    one = pm.production(A=2, k=8)
    assert one.predict(k=64, y=32).text.startswith("You predicted y = 32. The model finds y = 8.")
    assert one.predict("k = 64", "y = 8").text.startswith("Your prediction is right: y = 8.")
    typed = pm.learn.production("A = 2, k = 8, y = A k^(1/3)")
    assert typed.predict("k = 64", "y = 8").text == one.predict(k=64, y=8).text
    whole = pm.production(A=2, K=800, L=100)
    assert "The model finds Y = 800." in whole.predict(K=1600, L=200, Y=900).text
    with pytest.raises(ValueError, match="one result"):
        one.predict(k=64)
    with pytest.raises(ValueError, match="no 'z'"):
        one.predict(k=64, z=3)
