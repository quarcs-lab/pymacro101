"""Four stories in four linked graphs. The numbers come from the same islands in plain Python, without the library."""

import itertools
import json
import os
import random
import re
import shutil
import subprocess
from pathlib import Path

import pytest

import pymacro101 as pm

STORIES = {
    "gifts": lambda **o: pm.saving().plot("gifts", **o),
    "boats": lambda **o: pm.saving().change(s=0.8).plot("gifts", **o),
}


def near(value, gap=1e-6):
    return pytest.approx(value, abs=gap, rel=1e-9)


def move(graph, **values):
    year = values.pop("year", graph._state.year)
    state = type(graph._state)(**{**graph._state.__dict__, "now": graph._state.now | values, "year": year})
    return type(graph)(graph._engine, graph._before, state, graph._picture)


def dots(graph, panel: str) -> list[tuple[float, float]]:
    """The orange points of one graph, in the order in which they are drawn."""
    return [(t.x[0], t.y[0]) for t in graph.figure.data if t.type != "bar" and t.mode == "markers+text" and t.marker.color == "#d95f02" and (t.xaxis or "x")[1:] == panel]  # fmt: skip


def bars(graph, panel: str) -> list[float]:
    return [t.y[0] for t in graph.figure.data if t.type == "bar" and (t.xaxis or "x")[1:] == panel]


def strip(graph) -> list[object]:
    return graph._scene.resolve(graph._picture.chain)


def combine(**ranges):
    """Places of the sliders. The usual run takes a part of them, and FULL=1 takes all."""
    found = [dict(zip(ranges, v, strict=True)) for v in itertools.product(*ranges.values())]
    return found if os.environ.get("FULL") else [found[0], *random.Random(2).sample(found[1:-1], 6), found[-1]]


# 1. two gifts ------------------------------------------------------------------------------------


def one_island(tools, better, s, d, years=40):
    found = []
    for _ in range(years + 1):
        income = 2 * better * tools ** (1 / 3)
        found.append((tools, income, s * income, d * tools, (1 - s) * income))
        tools += s * income - d * tools
    return found


@pytest.mark.parametrize("new", combine(boats=(1, 8, 16), ideas=(1, 2, 3), s=(0.05, 0.2, 0.9), d=(0.02, 0.1, 0.3)))
def test_two_gifts(new):
    graph = pm.saving().plot("gifts")
    first, second = (one_island(8 * new["boats"], 1, new["s"], new["d"]), one_island(8, new["ideas"], new["s"], new["d"]))
    for t in (0, 1, 7, 40):
        seen = move(graph, year=t, **new)
        (k1, y1, new1, worn1, c1), (k2, y2, new2, worn2, c2) = first[t], second[t]
        assert dots(seen, "") == [(near(k1), near(y1)), (near(k2), near(y2))]
        assert bars(seen, "2") == [near(i) for i in (new1, worn1, new2, worn2)]
        assert dots(seen, "3") == [(t, near(k1)), (t, near(k2))]
        assert dots(seen, "4") == [(t, near(c1)), (t, near(c2))]
        for panel, points in (("", [(k1, y1), (k2, y2)]), ("3", [(t, k1), (t, k2)]), ("4", [(t, c1), (t, c2)])):
            inside(seen, panel, points)


def inside(graph, panel, points):
    layout = graph.figure.layout
    x, y = layout["xaxis" + panel].range, layout["yaxis" + panel].range
    for a, b in points:
        assert x[0] - 1e-9 <= a <= x[1] + 1e-9 and y[0] - 1e-9 <= b <= y[1] + 1e-9, (panel, a, b, x, y)


def test_both_gifts_give_the_same_income_on_the_first_day_only():
    graph = STORIES["gifts"]()
    assert "6.4 on the island with the boats, and 6.4 on the island with the ideas. Without a gift, it would be 3.2" in graph.text
    late = move(graph, year=40)
    assert "3.5 on the island with the boats, and 8.9 on the island with the ideas" in late.text
    boats = one_island(64, 1, 0.8, 0.1)  # to keep all boats, people save 80 percent, and use less than without a gift
    assert boats[40][0] == near(64) and boats[40][4] == near(1.6) and one_island(8, 1, 0.2, 0.1)[40][4] == near(3.2)


# all of them -------------------------------------------------------------------------------------


@pytest.mark.parametrize("name", STORIES)
def test_the_strip_shows_one_number_for_each_graph(name):
    graph = STORIES[name]()
    assert [c["n"] for c in graph._picture.chain] == [1, 2, 3, 4]
    assert all(c.get("now") or c["own"] for c in strip(graph))
    assert {c["n"] for c in graph._picture.cards} == {1, 2, 3, 4}


@pytest.mark.parametrize("name", STORIES)
def test_the_guide_opens_only_for_its_own_story(name):
    guide = STORIES[name](guide=True)._picture.guide
    assert len(guide["steps"]) == (1 if name == "boats" else 4)
    assert all(c["reply"] for c in guide["choices"]) and guide["question"].endswith("?")
    right = [c for c in guide["choices"] if c["reply"].startswith("That is right")]
    assert len(right) == 1, "exactly one answer is right"
    assert not {"picture", "pictures"} & set(re.findall(r"\w+", json.dumps(guide)))


@pytest.mark.parametrize("name", STORIES)
def test_the_story_does_not_tell_its_end_before_play(name):
    """In the guide, the lines over the years grow with Play."""
    graph = STORIES[name](guide=True)
    later, data = graph._picture.guide.get("later"), graph._picture.data
    n = graph._picture.clock["last"]
    assert len(later["lines"]) == 4
    assert all(data[i]["x"] == list(range(n + 1)) for i in later["lines"])


def test_every_card_explains_its_letters():
    for name in STORIES:
        cards = STORIES[name]()._picture.cards
        assert sum("means" in c for c in cards) >= 2, name


def test_other_numbers_have_no_guide_and_other_equations_have_no_story():
    with pytest.raises(ValueError, match="The guide tells the story of"):
        pm.saving(s=0.3).plot("gifts", guide=True)
    with pytest.raises(ValueError, match="has no guide"):
        pm.shocks(e=3).plot(guide=True)
    with pytest.raises(ValueError, match="usual equations"):
        pm.saving().change("y = A k^(1/2)").plot("gifts")


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
@pytest.mark.parametrize("name", STORIES)
def test_the_guide_goes_from_the_question_to_the_answer(name):
    page = json.loads(re.search(r'id="page">(.*?)</script>', STORIES[name](guide=True).page(), re.S)[1])
    ran = subprocess.run(["node", str(Path(__file__).parent / "guide.js")], input=json.dumps(page), capture_output=True, text=True, check=True, encoding="utf-8")  # fmt: skip
    seen = json.loads(ran.stdout)
    brief = len(page["guide"]["steps"]) == 1
    assert [s["shown"] for s in seen][: 2 if brief else 5] == ([[], [1, 2, 3, 4]] if brief else [[], [1], [1, 2], [1, 2, 3], [1, 2, 3, 4]])  # fmt: skip
    answer = next(s["story"] for s in seen if s["story"].startswith("You said: "))
    first = page["guide"]["choices"][0]
    assert first["name"].rstrip(".") in answer and first["reply"] in answer
