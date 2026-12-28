"""A movement along a line is only told where it is true: every point of it lies on the line, and the line stays.

The models of saving, jobs, and shocks are dynamic, so their steps go on period by period. The points of these steps are
compared with the same models, worked out here by hand, one period after the other.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess

import pytest
from test_all_steps import STEPS
from test_steps import HERE, moved, numbers_in, page_of, positions_of

import pymacro101 as pm
from pymacro101._look import ALONG


def on(line: dict, x: float, y: float, wide: float, tall: float) -> bool:
    """Is the point on this drawn line? Between two places of a curve, a small distance is left."""
    xs, ys = line["x"], line["y"]
    if not isinstance(xs, list) or len(xs) < 2:
        return False
    for a, b, c, e in zip(xs, xs[1:], ys, ys[1:], strict=False):
        run, rise = (b - a) / wide, (e - c) / tall
        long = run * run + rise * rise
        part = 0 if long == 0 else min(1, max(0, ((x - a) / wide * run + (y - c) / tall * rise) / long))
        if abs((x - a) / wide - part * run) + abs((y - c) / tall - part * rise) < 4e-3:
            return True
    return False


def seen(t: dict) -> bool:
    return t.get("visible") is not False and t.get("type", "scatter") == "scatter"


@pytest.mark.parametrize("name", STEPS)
def test_a_movement_along_a_line_stays_on_this_line(name):
    graph = STEPS[name]
    p = graph._picture
    for now in positions_of(graph, 8):
        here = moved(graph, now)
        for one in here._walk():
            step, old = one["step"], one["old"]
            data, layout, _ = here._step_picture(one)
            added = [t for t in data[len(p.data) :] if seen(t)]
            arrows = [t for t in added if t.get("line", {}).get("color") == ALONG]
            where = (now, one["name"])
            if step["kind"] not in ("along", "year"):
                assert not arrows, where
                continue
            short = any(t.get("line", {}).get("color") == ALONG for t in data[len(p.data) :])  # an arrow that is shorter than its head stays hidden
            if step["kind"] == "along" and not arrows and not short:  # the usual picture: its points move
                arrows = [{"x": t["x"], "y": t["y"], "xaxis": t["xaxis"], "yaxis": t["yaxis"]} for t in data if seen(t) and t.get("mode") == "markers+text" and t["marker"]["symbol"] == "circle"]
            lines = [(i, t) for i, t in enumerate(data) if seen(t) and t.get("mode") == "lines" and not t["line"].get("dash")]
            assert arrows or short or "projects" in one["name"], where
            for t in arrows:
                wide, tall = (abs(layout[a[0] + "axis" + a[1:]]["range"][1] - layout[a[0] + "axis" + a[1:]]["range"][0]) for a in (t["xaxis"], t["yaxis"]))
                for x, y in zip(t["x"], t["y"], strict=True):
                    under = [i for i, line in lines if line.get("xaxis", "x") == t.get("xaxis", "x") and on(line, x, y, wide, tall)]
                    assert under, (*where, x, y)
                    if step["kind"] == "along" and not p.steps["since"]:  # and the line did not move in this round
                        before = [old.resolve(p.data[i]) for i in under if i < len(p.data)]
                        assert len(before) < len(under) or any(on(b, x, y, wide, tall) or not min(b["x"]) <= x <= max(b["x"]) for b in before), (*where, x, y)


def years_of(e=0.0, a=0.0, m=0.5, v=0.5, target=2.0, b=2.0, past=2.0, length=1, years=8) -> list[dict]:
    """The model of shocks by hand: people expect the inflation of last year."""
    found = []
    for t in range(1, years + 1):
        now_a, now_e = a if t <= length else 0.0, e if t == 1 else 0.0
        x = (now_a - b * m * (past + now_e - target)) / (1 + b * m * v)
        found.append({"x": x, "π": past + v * x + now_e, "a": now_a, "up": past + now_e})
        past = found[-1]["π"]
    return found


def test_the_shock_of_the_book_year_by_year():
    walk = pm.shocks().change(e=3).plot().steps
    texts = {s["name"]: s["text"] for s in walk}
    assert "inflation falls from 4 to 3.33 percent, and the output gap rises from −2 to −1.33 percent" in texts["Year 2: the supply line shifts"]
    assert "shifts down by 1 point. The demand line stays" in texts["Year 2: the supply line shifts"]
    assert "inflation falls from 3.33 to 2.89 percent, and the output gap rises from −1.33 to −0.889 percent" in texts["Year 3: the supply line shifts"]
    assert "all points lie on it" in texts["The years after"] and len(walk) == 8


@pytest.mark.parametrize("start", [{}, {"m": 2}, {"v": 1.0, "b": 1}, {"target": 5, "start": 1}])
def test_the_years_after_a_shock_follow_the_model(start):
    graph = pm.shocks(**start).plot("diagram")
    names = {"past π": "past", "years of a": "length"}
    for now in positions_of(graph, 40):
        numbers = {names.get(i, i): x for i, x in {**graph._state.start, **now}.items() if names.get(i, i) in ("e", "a", "m", "v", "target", "b", "past", "length")}
        years = years_of(**numbers, years=max(12, int(graph._picture.clock["last"])))
        steps = [w for w in moved(graph, now)._walk() if "year" in w["step"]]
        for w in steps[:-1]:
            t = w["step"]["year"]
            was, here = years[t - 2], years[t - 1]
            demand, supply = abs(here["a"] - was["a"]) > 1e-9, abs(here["up"] - was["up"]) > 1e-2
            text, what = w["text"], (now, w["name"], w["text"])
            assert w["name"].startswith(f"Year {t}: ") and (demand or supply), what
            assert ("both lines shift" in w["name"]) == (demand and supply) == ("no movement along one line" in text), what
            assert ("The demand line stays, and the economy moves along it" in text) == (supply and not demand), what
            assert ("The supply line stays, and the economy moves along it" in text) == (demand and not supply), what
            m, b, v, target = (numbers.get(i, d) for i, d in (("m", 0.5), ("b", 2.0), ("v", 0.5), ("target", 2.0)))
            for one in (was, here):  # both points satisfy the equation of the line that stays
                if not demand:
                    assert one["x"] == pytest.approx(here["a"] - b * m * (one["π"] - target))
                if not supply:
                    assert one["π"] == pytest.approx(here["up"] + v * one["x"], abs=0.011)
            told = numbers_in(text.rpartition("inflation ")[2])
            assert told[-1] == pytest.approx(here["x"], abs=0.006) and any(abs(i - here["π"]) < 0.006 for i in told), what
        if steps:
            text, last = steps[-1]["text"], int(graph._picture.clock["last"])
            m, b, v, target = (numbers.get(i, d) for i, d in (("m", 0.5), ("b", 2.0), ("v", 0.5), ("target", 2.0)))
            assert ("not lie on one line" in text) == (v > 0 and len({y["a"] for y in years[:last]}) > 1), now
            if "The demand line did not move" in text:
                assert all(y["x"] == pytest.approx(years[0]["a"] - b * m * (y["π"] - target), abs=1e-9) for y in years[:last]), now
            elif "The supply line did not move" in text:
                assert all(y["π"] == pytest.approx(years[0]["up"] + v * y["x"], abs=1e-9) for y in years), now
            if "leaves nothing behind" in text:
                assert all(abs(y["π"] - target) + abs(y["x"]) < 1e-3 for y in years if y["a"] == 0 and y is not years[0]), now
            if "comes closer to the target" in text:
                gaps = [abs(y["x"]) for y in years if y["a"] == 0]
                assert all(b_ <= a_ + 1e-12 for a_, b_ in zip(gaps, gaps[1:], strict=False)), now
                far = [abs(y["π"] - target) for y in years if y["a"] == 0]
                assert all(b_ <= a_ + 1e-12 for a_, b_ in zip(far, far[1:], strict=False)) and b * m * v > 0, now
            if "It stays at" in text:
                assert years[last - 1]["π"] == pytest.approx(years[-1]["π"]) == pytest.approx(numbers_in(text.partition("It stays at")[2])[0], abs=0.006), now


@pytest.mark.parametrize("start", [{}, {"k": 1}, {"k": 27, "d": 0.2}])
def test_tools_move_year_by_year(start):
    graph = pm.saving(**start).plot()
    for now in positions_of(graph, 25):
        n = {"A": 2.0, "s": 0.2, "d": 0.1, "k": 8.0} | graph._state.start | now
        ks = [n["k"]]
        for _ in range(3):
            ks.append(ks[-1] + n["s"] * n["A"] * ks[-1] ** (1 / 3) - n["d"] * ks[-1])
        for w in moved(graph, now)._walk():
            if t := w["step"].get("year"):
                assert f"In year {t}, " in w["text"], w["text"]
                told = re.search(r"the number of tools (?:rises|falls) from (\S+) to (\S+)\.", w["text"])
                if told:
                    assert [float(i) for i in told.groups()] == pytest.approx(ks[t - 1 : t + 1], rel=0.006, abs=0.006), (now, w["text"])
                assert ("k grows by" if ks[1] > ks[0] else "k falls by") in w["text"], (now, w["text"])


def test_unemployment_moves_month_by_month():
    graph = pm.jobs().plot("diagram")
    for now in positions_of(graph, 25):
        n = graph._state.start | now
        after = n["u"] + n["s"] * (100 - n["u"]) - n["f"] * n["u"]
        for w in moved(graph, now)._walk():
            if w["step"].get("year") == 1:
                told = re.search(r"the unemployment rate (?:rises|falls) from (\S+) to (\S+) percent", w["text"])
                if told:
                    assert [float(i) for i in told.groups()] == pytest.approx([n["u"], after], abs=0.01), (now, w["text"])


def test_a_curve_of_the_long_run_is_a_comparison_and_no_movement():
    """Each point of these curves needs many years, and the way from one to the other is not on the curve."""
    for graph in (pm.saving().change(s=0.3).plot("rest"), pm.ideas().change(share=0.2).plot("share"), pm.currency().change(P=4).plot("prices")):
        kinds = [w["step"]["kind"] for w in graph._walk()]
        assert "along" not in kinds and kinds[1] == "plain" and "compar" in graph.steps[1]["text"], graph.steps


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node")
def test_a_storm_in_one_year_is_not_repaired_in_the_next_one():
    """A shock lasts one year, but tools that a storm destroys are gone: the island goes on from what is left."""
    told = pm.saving().simulate(years=6, k={3: 4})
    ks = list(told.data["k"])
    k = 4.0
    assert ks[:4] == [8, 8, 8, 4]
    for here in ks[4:]:
        k += 0.2 * 2 * k ** (1 / 3) - 0.1 * k
        assert here == pytest.approx(k)
    model = page_of(told.plot("k"))
    run = subprocess.run(["node", "-e", 'const { Engine } = require("./src/pymacro101/web/live.js"); const { model, state } = JSON.parse(require("fs").readFileSync(0, "utf8")); process.stdout.write(JSON.stringify(new Engine(model).path(state.now, 6).map((v) => v.k)));'], input=json.dumps(model), capture_output=True, text=True, check=True, cwd=HERE.parent)
    assert json.loads(run.stdout) == pytest.approx(ks)
