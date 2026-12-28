"""One change, step by step: the words agree with the numbers, the picture keeps its size, and the browser tells the same."""

import json
import math
import random
import re
import shutil
import subprocess
from pathlib import Path

import pytest

import pymacro101 as pm
from pymacro101._live import Graph, State

HERE = Path(__file__).parent


def page_of(graph) -> dict:
    return json.loads(re.search(r'id="page">(.*?)</script>', graph.page(), re.S)[1])


def moved(graph: Graph, now: dict) -> Graph:
    """The same graph after a student moved some sliders."""
    state = State(**{**graph._state.__dict__, "now": graph._state.now | now})
    return Graph(graph._engine, graph._before, state, graph._picture)


def positions_of(graph: Graph, some: int = 12) -> list[dict]:
    """Every slider at both ends and in the middle, and some moves at once."""
    chance, sliders = random.Random(7), graph._picture.sliders
    ends = [{s["letter"]: s["values"][i]} for s in sliders for i in (0, len(s["values"]) // 3, 2 * len(s["values"]) // 3, -1)]
    return [{}, *ends, *({s["letter"]: chance.choice(s["values"]) for s in sliders} for _ in range(some))]


GRAPHS = {
    "shocks": lambda: pm.shocks().plot(),
    "shocks of a strict bank": lambda: pm.shocks(m=2).change(e=3).plot(),
    "shocks after a new target": lambda: pm.shocks(target=5, start=1).plot("diagram"),
    "saving": lambda: pm.saving().plot(),
    "saving on the way": lambda: pm.saving(k=1).change(s=0.3).plot(),
}


@pytest.fixture(scope="module")
def graphs() -> dict[str, Graph]:
    return {name: make() for name, make in GRAPHS.items()}


@pytest.mark.parametrize("name", GRAPHS)
def test_steps_are_whole(graphs, name):
    """No step has a hole, all steps of one change have the same axes, and a change always has an explanation."""
    graph = graphs[name]
    for now in positions_of(graph):
        here = moved(graph, now)
        walk = here._walk()
        assert walk, f"{now}: no steps"
        changed = [i for i in here._scene.moved("any") if i not in graph._picture.steps["quiet"]]
        assert (len(walk) > 1) == bool(changed), f"{now}: {[w['name'] for w in walk]}"
        axes = set()
        for one in walk:
            assert "?" not in one["text"] and "  " not in one["text"] and one["text"].endswith("."), (now, one["text"])
            assert "None" not in one["text"] and ".." not in one["text"], (now, one["text"])
            data, layout, _ = here._step_picture(one)
            axes.add(json.dumps([v["range"] for k, v in sorted(layout.items()) if k[1:5] == "axis"]))
            for t in data:
                if t.get("visible") is not False:
                    assert all(math.isfinite(v) for v in [*t["x"], *t["y"]] if not isinstance(v, str)), (now, one["name"])
        assert len(axes) == 1, f"{now}: the picture changes its size"


def year_one(e, a, m, v, target, b, past):
    """Demand and supply, solved by hand."""
    x = (a - b * m * (past + e - target)) / (1 + b * m * v)
    return x, past + v * x + e


def numbers_in(text: str) -> list[float]:
    return [float(i.replace("−", "-").replace(",", "")) for i in re.findall(r"−?\d[\d,]*\.?\d*", text)]


def test_shocks_say_what_the_equations_say(graphs):
    graph = graphs["shocks"]
    calm = {"e": 0.0, "a": 0.0, "m": 0.5, "v": 0.5, "target": 2.0, "b": 2.0, "past π": 2.0}
    order = [("v",), ("m", "b"), ("e", "past π"), ("a", "target")]
    for now in positions_of(graph, 25):
        here = {**calm, **{i: x for i, x in now.items() if i in calm}}
        every = moved(graph, now)._walk()[1:]
        later = [w for w in every if "year" in w["step"]]  # test_dynamics.py reads the later years
        walk, old, at = every[: len(every) - len(later)], dict(calm), 0
        for letters in order:
            new = old | {i: here[i] for i in letters}
            if new == old:
                continue
            (x0, p0), (x1, p1) = (year_one(n["e"], n["a"], n["m"], n["v"], n["target"], n["b"], n["past π"]) for n in (old, new))
            line = "supply" if letters in (("v",), ("e", "past π")) else "demand"
            other = "demand" if line == "supply" else "supply"
            flat = all(abs(n["b"] * n["m"]) < 1e-9 for n in (old, new)) and letters == ("m", "b")
            deaf = letters == ("a", "target") and old["a"] == new["a"] and new["b"] * new["m"] == 0
            if flat or deaf:
                assert walk[at]["name"] == f"The {line} line stays", now
                at += 1
                old = new
                continue
            kind = "Turn" if letters in (("v",), ("m", "b")) else "Shift"
            assert walk[at]["name"] == f"{kind} of the {line} line", (now, walk[at]["name"])
            assert f"The {other} line stays." in walk[at]["text"]
            if letters == ("e", "past π"):
                up = new["e"] - old["e"]
                assert f"shifts {'up' if up > 0 else 'down'} by {pm._words.show(abs(up))} point" in walk[at]["text"], (now, walk[at]["text"])
            at += 1
            if abs(x1 - x0) + abs(p1 - p0) < 1e-6:
                assert walk[at]["name"] == "The equilibrium stays", (now, walk[at]["name"])
                at += 1
            else:
                gap, along, end = walk[at : at + 3]
                assert gap["name"] == "The old point is no equilibrium" and along["name"] == f"Movement along the {other} line", now
                if abs(p1 - p0) > 1e-4:
                    assert ("nflation rises" if p1 > p0 else "nflation falls") in along["text"], (now, along["text"])
                if abs(x1 - x0) > 1e-4:
                    assert ("output rises" if x1 > x0 else "output falls") in along["text"], (now, along["text"])
                else:
                    assert "only inflation changes" in along["text"], (now, along["text"])
                assert end["name"] == "New equilibrium" and numbers_in(end["text"].replace("for year 1", ""))[:2] == pytest.approx([p1, x1], abs=0.006), (now, end["text"])
                if line == "supply" and new["v"] > 0 and new["m"] * new["b"] > 0 and abs(x1 - x0) > 1e-4:
                    assert numbers_in(along["text"].partition("so inflation is")[2])[0] == pytest.approx(p1, abs=0.006), (now, along["text"])
                if line == "demand":  # what the words say about the interest rate m (π − target) is true
                    r0, r1 = old["m"] * (p0 - old["target"]), new["m"] * (p1 - new["target"])
                    for words, right in (("answers with a higher", r1 > r0), ("answers with a lower", r1 < r0), ("part of its higher", r1 > r0), ("part of its lower", r1 < r0)):
                        assert words not in along["text"] or right, (now, words, r0, r1)
                at += 3
            old = new
        assert at == len(walk), (now, [w["name"] for w in walk])
        if here == calm:
            continue
        lasts = now.get("years of a", 1) >= 2  # which line moves in year 2
        demand, supply = here["a"] != 0 and not lasts, abs(p1 - here["past π"] - here["e"]) > 1e-2
        assert bool(later) == (demand or supply), now
        end = walk[-1]["text"]
        assert ("The next step is year 2" in end) == bool(later), (now, end)
        if "the next years look the same" in end.lower():
            assert here["a"] == 0, (now, end)


def test_saving_says_what_the_equations_say(graphs):
    for name, k in (("saving", 8.0), ("saving on the way", 1.0)):
        graph = graphs[name]
        calm = {"A": 2.0, "s": 0.2, "d": 0.1, "k": k}
        for now in positions_of(graph, 25):
            n = {**calm, **graph._state.now, **now}
            walk = moved(graph, now)._walk()
            names = [w["name"] for w in walk]
            gain, loss = n["s"] * n["A"] * n["k"] ** (1 / 3), n["d"] * n["k"]
            rest = (n["s"] * n["A"] / n["d"]) ** 1.5
            lift = n["s"] * n["A"] - 0.4
            assert ("Another number of tools" in names) == (n["k"] != k), now
            assert ("Turn of the worn tools line" in names) == (n["d"] != 0.1), now
            assert ("Shift of the new tools line" in names) == (abs(lift) > 1e-9), now
            for w in walk:
                if w["name"] == "Shift of the new tools line":
                    assert ("shifts up" if lift > 0 else "shifts down") in w["text"], now
                if w["name"] == "Turn of the worn tools line":
                    assert ("steeper" if n["d"] > 0.1 else "flatter") in w["text"], now
                if w["name"] == "The years after: along both lines":
                    assert ("more tools" if gain > loss else "fewer tools") in w["text"], now
                if w["name"].startswith("New equilibrium"):
                    assert ("stops growing" if gain > loss else "stops falling") in w["text"], now
                if "No line moved" in w["text"]:
                    assert abs(lift) < 1e-9 and n["d"] == 0.1, now
                if w["name"] == "The island stays at rest":
                    assert k == 8 == n["k"], now
                if w["name"].startswith(("New equilibrium", "At rest")):
                    assert numbers_in(w["text"])[0] == pytest.approx(rest, rel=0.01, abs=0.006), (now, w["text"])
                    if "after 20 years" in w["text"]:
                        x = n["k"]
                        for _ in range(20):
                            x += n["s"] * n["A"] * x ** (1 / 3) - n["d"] * x
                        assert numbers_in(w["text"])[-1] == pytest.approx(x, rel=0.01, abs=0.006), (now, w["text"])


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node")
def test_the_browser_tells_the_same_steps(graphs):
    pages, jobs, mine = [], [], []
    for n, graph in enumerate(graphs.values()):
        pages.append(page_of(graph))
        for now in positions_of(graph, 6):
            jobs.append({"page": n, "now": now})
            here = moved(graph, now)
            mine.append([(one, here._step_picture(one)) for one in here._walk()])
    run = subprocess.run(["node", HERE / "steps.js"], input=json.dumps({"pages": pages, "jobs": jobs}), capture_output=True, text=True, check=True)
    for job, python, browser in zip(jobs, mine, json.loads(run.stdout), strict=True):
        assert [one["name"] for one, _ in python] == [b["name"] for b in browser], job
        for (one, (data, layout, _)), b in zip(python, browser, strict=True):
            assert one["text"] == b["text"], job
            assert same(data, b["data"]), (job, one["name"])
            assert same(layout, b["layout"]), (job, one["name"])


def same(a, b) -> bool:
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(map(same, a, b))
    if isinstance(a, float) and not math.isfinite(a):
        return b is None
    if isinstance(a, (int, float)) and not isinstance(a, bool):
        return isinstance(b, (int, float)) and math.isclose(a, b, rel_tol=1e-7, abs_tol=1e-7)
    return a == b


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node")
def test_the_buttons_walk_through_the_steps():
    page = page_of(pm.shocks().change(e=3).plot())
    run = subprocess.run(["node", HERE / "buttons.js"], input=json.dumps({"page": page, "slider": "e", "to": 0}), capture_output=True, text=True, check=True)
    seen = json.loads(run.stdout)
    names = [s["name"] for s in seen]
    shift, gap, along, end = "Shift of the supply line", "The old point is no equilibrium", "Movement along the demand line", "New equilibrium"
    assert names == [None, "Start: the equilibrium", shift, gap, shift, gap, along, end, shift, None, None]
    assert seen[0]["story"] and not seen[1]["story"] and seen[-1]["story"]
    assert seen[0]["panels"] == ["x", "x2"] and seen[2]["panels"] == ["x"] and seen[-1]["panels"] == ["x", "x2"]
    assert "<i>x</i>" in seen[2]["equations"] and "<i>x</i>" not in seen[7]["equations"]  # the equation of a whole line
    assert seen[7]["buttons"][:2] == ["Back", "Next"]


def test_a_graph_can_open_with_the_steps():
    graph = pm.shocks().change(e=3).plot(steps=True)
    assert page_of(graph)["steps"]["open"] is True
    assert [s["name"] for s in graph.steps][:2] == ["Start: the equilibrium", "Shift of the supply line"]
    assert page_of(pm.shocks().plot())["steps"]["open"] is False
    with pytest.raises(ValueError, match="no steps"):
        pm.growth().plot("world", steps=True)


def test_a_typed_model_gets_no_ready_words():
    """The explanations are true for the equations of the book. Another equation has no steps, or its own ones."""
    typed = pm.learn.shocks("m = 0.5, v = 1, e = 3, past π = 2 \n x = -2 m (π - 2) \n π = past π + v x + e")
    names = {s["name"] for s in typed.plot().steps}
    assert names == {"Start"}  # it only says which number is on the axis
    assert not any("central bank" in s["text"] or "Firms" in s["text"] for s in typed.change(v=0.5).plot().steps)


def test_only_a_number_of_this_year_moves_the_curve_of_this_year():
    """Saving changes the tools of the next years, so the point goes along the production function, which stays."""
    typed = pm.learn.model("A = 2\ns = 0.2\nd = 0.1\nk = 1\ny = A k^(1/3)\nΔk = s y - d k")
    island = pm.economy()
    curves = [typed.plot(x="k", y="y"), pm.saving().plot(x="k", y="y"), pm.cycle().plot(x="x", y="Y")]
    curves += [island.plot(x="s", y="new tools"), island.plot(x="e", y="π"), island.plot(x="K", y="Y"), island.plot(x="s", y="Y")]
    for graph in curves:
        for i in graph._picture.sliders:
            letter = i["letter"]
            here = moved(graph, {letter: i["values"][-1] if i["values"][-1] != graph._state.now[letter] else i["values"][0]})
            line = [t for t in here.figure.data if t.type == "scatter" and t.mode in (None, "lines")]
            shift = any(s["name"].startswith(("Shift", "Turn")) for s in here.steps)
            new, old = (here._scene.resolve({**here._picture.data[k], "visible": True})["y"] for k in (1, 0))
            far = max(abs(a - b) for a, b in zip(new, old))
            assert line and shift == (far > 1e-6), (letter, here.text)
            assert ("moves" in here.text.split(". ", 1)[1] or "turns" in here.text) or not shift, here.text
            if not shift:
                assert not re.search(r"whole (curve|line) (moves|turns)", here.text), here.text
