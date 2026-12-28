"""The equations of the four linked graphs: every number of a card gives the result, and the result is the orange point."""

import re
import shutil

import pytest
from test_live import page_of
from test_page import pressed

import pymacro101 as pm

pytestmark = pytest.mark.skipif(shutil.which("node") is None, reason="needs Node, the browser's language")

VIEWS = {
    "gifts": pm.saving().plot("gifts"),
    "gifts with a guide": pm.saving().plot("gifts", guide=True),
    "more boats": pm.saving().change(s=0.8).plot("gifts"),
}


def number(words: str) -> float:
    return float(words.replace("−", "-").replace(",", ""))


def answer(row: dict) -> tuple[float, float]:
    """The result that stands first, and what a student finds with the other numbers of the line."""
    line = "".join(row["numbers"][2:]).replace("−", "-").replace("×", "*").replace("^", "**(", 1)
    line = re.sub(r"(?<=\d),(?=\d)", "", line)
    return number(row["numbers"][0]), eval(line + ")" * ("**(" in line), {"__builtins__": {}})


def points(picture: dict) -> list[float]:
    dots = [t for t in picture["data"] if t["type"] != "bar" and (t.get("marker") or {}).get("color") == "#d95f02" and "text" in t["mode"]]
    bars = [t["y"][0] for t in picture["data"] if t["type"] == "bar"]  # new tools beside worn tools
    return [v for t in dots for v in (t["x"][0], t["y"][0])] + [a - b for a, b in zip(bars[::2], bars[1::2], strict=True)]


@pytest.mark.parametrize("name", VIEWS)
def test_the_numbers_of_every_equation_give_its_point(name):
    graph = VIEWS[name]
    sliders = page_of(graph)["sliders"]
    last = page_of(graph)["clock"]["last"]
    moves = [["year", 0], ["year", 1], ["year", 2], ["year", 7], ["year", last]]
    moves += [[c["letter"], len(c["values"]) * 2 // 3] for c in sliders] + [["year", 1], ["year", last], ["back", None]]
    moves += [["play", None], ["wait", 3], ["back", None]]
    seen = pressed((graph, moves))[0]
    for step, now in zip([["open", None], *moves], seen, strict=True):
        assert now["equations"]
        for row in now["equations"]:
            result, found = answer(row)
            assert found == pytest.approx(result, abs=max(0.035, 0.002 * abs(result))), (step, row)
            if "data" in now["picture"] and row["orange"] and not row["letters"][0].startswith(("next", "past")):
                assert any(result == pytest.approx(p, abs=0.0051) for p in points(now["picture"])), (step, row)
    assert seen[-1]["equations"] == seen[-4]["equations"] == seen[0]["equations"]
    assert seen[-2]["equations"] != seen[0]["equations"]


def test_the_equations_stand_before_the_sliders():
    for graph in VIEWS.values():
        order = pressed((graph, []))[0][0]["order"]
        assert order[:2] == ["row clock", "four"] and all(i.startswith("row") for i in order[2:]) and len(order) > 3


def test_a_result_goes_on_to_the_next_equation():
    rows = pressed((VIEWS["gifts"], []))[0][0]["equations"]
    said = ["".join(r["numbers"]) for r in rows]
    assert said[0] == "8 = 2 × 64^1/3" and "8 = 4 × 8^1/3" in said and "−4.8 = 0.2 × 8 − 0.1 × 64" in said
    assert "59.2 = 64 + (−4.8)" in said and "6.4 = (1 − 0.2) × 8" in said
    assert len(rows) == 8, "two islands, four graphs"
