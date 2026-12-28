"""The lines before and now: a dashed line has the color of its own solid line, and words say what it did."""

import json
import random
import re
import shutil
import subprocess
from pathlib import Path

import pytest

import pymacro101 as pm
from pymacro101._live import Scene, State, fit
from pymacro101._look import BLUE, GAP, INK, PALE

VIEWS = {
    "fuel": pm.shocks(e=3), "cheap fuel": pm.shocks(e=-3), "silent bank": pm.shocks(e=3).change(m=0), "strict bank": pm.shocks(e=3).change(m=2),
    "careful families": pm.shocks(a=-3), "target": pm.shocks(target=5, start=5).change(target=2),
    "more saving": pm.saving().change(s=0.3), "less saving": pm.saving().change(s=0.1), "more wear": pm.saving().change(d=0.15), "a storm": pm.saving().change(k=1),
}  # fmt: skip


def told(model, year=None) -> dict[str, str]:
    graph = model.plot()
    if year is not None:
        graph._state.year = year
    return {m["name"]: graph._scene.resolve(m["text"]) for m in graph._picture.moves}


def test_the_words_tell_a_move_from_a_turn():
    fuel = told(VIEWS["fuel"])
    assert fuel["Supply"] == "the line shifts up, and its slope stays the same."
    assert fuel["Demand"] == "the line does not move. The change is a movement along the line."
    assert told(VIEWS["cheap fuel"])["Supply"].startswith("the line shifts down, and its slope")
    silent = told(VIEWS["silent bank"])
    assert silent["Demand"] == "the line stands upright."
    assert silent["Supply"].startswith("the line is where it would be without the change. Since last year, it shifted up by 3 points")
    assert told(VIEWS["strict bank"])["Demand"] == "the line becomes flatter."
    assert told(VIEWS["careful families"])["Demand"].startswith("the line shifts to the left, and its slope")
    assert told(VIEWS["more saving"])["New tools"] == "the whole curve lies higher."
    assert told(VIEWS["less saving"])["New tools"] == "the whole curve lies lower."
    assert told(VIEWS["more wear"])["Worn tools"] == "the line becomes steeper."
    assert all("does not move" in t for t in told(VIEWS["a storm"]).values())  # fewer tools move only the point
    assert told(VIEWS["fuel"], year=20)["Supply"].startswith("the line and the point are where they would be")


@pytest.mark.parametrize("name", VIEWS)
def test_a_dashed_line_has_the_color_of_its_own_line(name):
    graph = VIEWS[name].plot()
    data = [t for t in graph.figure.data if t.visible is not False and "lines" in (t.mode or "")]
    dashed = [t for t in data if t.line.dash == "dash"]
    assert dashed and {t.line.color for t in dashed} <= {PALE[BLUE], PALE[INK], PALE[GAP]}
    for t in dashed:
        own = [o for o in data if o.xaxis == t.xaxis and o.line.dash is None and PALE.get(o.line.color) == t.line.color and len(o.x) == len(t.x)]  # fmt: skip
        assert len(own) == 1, "one solid line of the same color stands beside it"
        if t.hovertemplate is None:  # a line of the model hides nothing: it is only there when it is somewhere else
            apart = max(abs(a - b) for x, y in ((own[0].x, t.x), (own[0].y, t.y)) for a, b in zip(x, y, strict=True))
            assert apart > 0.01


def key_of(graph) -> set[str]:
    """The marks that the key above the graph explains now."""
    scene, p = graph._scene, graph._picture
    return {x["mark"] for x in fit(scene.resolve(p.data), scene.resolve(p.layout), scene.resolve(p.legend))}


@pytest.mark.parametrize("name", VIEWS)
def test_the_legend_explains_every_mark(name):
    graph = VIEWS[name].plot()
    shown = key_of(graph)
    assert {"line", "dash"} <= shown
    rings = [t for t in graph.figure.data if t.visible is not False and t.marker.color == "white"]
    assert bool(rings) == ("ring" in shown)


def test_a_calm_graph_explains_only_what_it_shows():
    for model in (pm.shocks(), pm.saving()):
        graph = model.plot()
        assert not key_of(graph) & {"dash", "ring", "past", "shift", "along"}
        assert not [t for t in graph.figure.data if t.line.dash == "dash" and t.visible is not False]


YEARS = {
    "fuel": pm.shocks(e=3).plot(), "orders": pm.shocks(a=-3, years=2).plot(), "aim": pm.shocks(target=5, start=5).change(target=2).plot(),
    "patient": pm.shocks(e=3).change(m=0.1).plot(), "less": pm.shocks(a=-3).plot(),
    "saving": pm.saving().change(s=0.3).plot(),
    "wear": pm.saving().change(d=0.15).plot(), "work": pm.jobs().plot("diagram"),
}  # fmt: skip


@pytest.mark.parametrize("name", YEARS)
def test_the_words_are_true_in_every_year(name):
    """After Play, a student reads the words as what happened since last year. So both comparisons have to be right:
    with the dashed line of the same year, and with the same line one year earlier. Both are measured in the picture."""
    graph, chance = YEARS[name], random.Random(3)
    swept = [any(isinstance(t[i], dict) and t[i].get("$") == "sweep" for i in "xy") for t in graph._picture.data]
    dashed = [i for i, t in enumerate(graph._picture.data) if swept[i] and t["line"].get("dash") == "dash"]
    assert len(dashed) == len(graph._picture.moves)

    def picture(now, year):
        scene = Scene(graph._engine, graph._before, State(**{**graph._state.__dict__, "now": now, "year": year}))
        lines = scene.resolve([graph._picture.data[j] for i in dashed for j in (i, i + 1)])
        return [(lines[2 * k], lines[2 * k + 1]) for k in range(len(dashed))], scene.resolve(graph._picture.moves)

    def place(trace, turned, free):  # the straight line through both ends, at one place on the free axis
        a, b = (trace["y"], trace["x"]) if turned else (trace["x"], trace["y"])
        return b[0] + (b[-1] - b[0]) * (free - a[0]) / (a[-1] - a[0])

    for n in range(25):
        now = graph._state.now | ({s["letter"]: chance.choice(s["values"]) for s in graph._picture.sliders} if n else {})
        first = graph._state.year
        for year in range(first, 8):
            (lines, said), (past, _) = picture(now, year), picture(now, max(0, year - 1))
            for (old, line), (_, last), told in zip(lines, past, said, strict=True):
                text, here = told["text"], (name, now, year, told["name"], told["text"])
                turned = line["y"][0] == old["y"][0] and line["y"][0] != line["y"][-1] and told["name"] in ("Demand", "Spending", "Buyers")  # fmt: skip
                free = line["y"] if turned else line["x"]
                if "curve" in text:
                    gap = line["y"][60] - old["y"][60]
                    assert ("higher" in text) == (gap > 1e-9) or abs(gap) < 0.02, here
                    assert year == first or "Since last year" not in text, here
                    continue
                wide = [abs(place(i, turned, f) - place(j, turned, f)) for i, j in ((line, old), (line, last)) for f in (free[0], free[-1])]  # fmt: skip
                other, since = max(wide[:2]), max(wide[2:])
                reach = abs(line["x"][-1] - line["x"][0]) if turned else 0
                small = 0.03 * max(4, reach, *(abs(y) for pair in lines for y in pair[1]["y"]))  # what nobody sees in the picture
                spot = 2.0 if turned else 0.0
                up = place(line, turned, spot) - place(last, turned, spot)
                if since > small:  # it moved since last year, so the words may not say that it stands still
                    assert "does not move" not in text and "did not move" not in text and "It stays there" not in text, here
                if since < 1e-9 and year > first:  # it stands still since last year
                    assert "moves" not in text.replace("only moves along", ""), here
                    assert not any(w in text for w in ("turns", "becomes", "moved")), here
                if "Since last year, it moved" in text:
                    amount = float(re.search(r"by ([\d.]+) point", text)[1])
                    assert amount == pytest.approx(since, rel=1e-2), here
                    assert ("moved up" in text or "moved to the right" in text) == (up > 0), here
                if other > small:
                    assert "where it would be" not in text and "where they would be" not in text and "does not move" not in text, here
                if other < 1e-9 and year > first and since > small:
                    assert "would be without the change" in text or name in ("aim",), here


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
def test_the_browser_says_the_same_in_every_year():
    jobs, mine = [], []
    for graph in YEARS.values():
        page = json.loads(re.search(r'id="page">(.*?)</script>', graph.page(), re.S)[1])
        last = {s["letter"]: s["values"][-1] for s in graph._picture.sliders}
        for now in ({}, last):
            for year in range(7):
                jobs.append({"page": page, "now": now, "year": year})
                state = State(**{**graph._state.__dict__, "now": graph._state.now | now, "year": year})
                mine.append(Scene(graph._engine, graph._before, state).resolve(graph._picture.moves))
    done = subprocess.run(["node", Path(__file__).parent / "live.js"], input=json.dumps(jobs), capture_output=True, text=True)  # fmt: skip
    assert done.returncode == 0, done.stderr
    assert [i["moves"] for i in json.loads(done.stdout)] == mine
