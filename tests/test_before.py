"""Before and after in every graph of the library: one form for the past, and it has no other meaning."""

import collections
import random

import pytest
from test_live import GRAPHS

from pymacro101._live import Scene, fit
from pymacro101._look import PALE

GRAY_FRAME, CLEAR = "#6f6f6f", "rgba(0,0,0,0)"
OLD = set(PALE.values())


def pictures(graph):
    """What the graph draws after each slider moved to an end, after some moves at once, and in some years."""
    chance, p, sliders = random.Random(4), graph._picture, graph._picture.sliders
    moves = [{}, *({s["letter"]: s["values"][i]} for s in sliders for i in (0, -1))]
    moves += [{s["letter"]: chance.choice(s["values"]) for s in sliders} for _ in range(4)]
    clock = p.clock
    for n, now in enumerate(moves):
        year = [clock.get("first", 0), clock["last"], clock["last"] // 3][n % 3] if clock else graph._state.year
        state = type(graph._state)(**{**graph._state.__dict__, "now": graph._state.now | now, "year": year})
        scene = Scene(graph._engine, graph._before, state)
        data, layout = scene.resolve(p.data), scene.resolve(p.layout)
        legend = fit(data, layout, scene.resolve(p.legend or []))
        yield now, [t for t in data if t.get("visible", True) is True], layout, legend


def is_old_line(t: dict) -> bool:
    return t["type"] == "scatter" and t.get("line", {}).get("dash") == "dash"


def is_old_point(t: dict) -> bool:
    return t["type"] == "scatter" and t.get("marker", {}).get("color") == "white"


@pytest.mark.parametrize("name", GRAPHS)
def test_one_form_for_the_past(name):
    """A dashed line is always the line of before, in the lighter tone of its own line, and a key says so."""
    for now, data, _, legend in pictures(GRAPHS[name]):
        marks = {one["mark"] for one in legend}
        dashed = [t for t in data if is_old_line(t)]
        seen = collections.Counter((t.get("xaxis", "x"), t["line"]["color"]) for t in dashed)
        assert all(n == 1 for n in seen.values()), f"{now}: two dashed lines look the same: {seen}"
        assert {t["line"]["color"] for t in dashed} <= OLD, now
        assert not dashed or marks & {"dash", "past"}, f"{now}: nothing says what the dashed line is"
        frames = [t for t in data if t["type"] == "bar" and t["marker"].get("color") == CLEAR and t["marker"].get("line", {}).get("color") == GRAY_FRAME]  # fmt: skip
        assert not frames or "frame" in marks, f"{now}: nothing says what the gray frame is"
        if not any(is_old_point(t) for t in data):
            assert "ring" not in marks, f"{now}: the key explains a point that is not there"
            assert dashed or "past" not in marks, f"{now}: the key explains the past, and nothing shows it"
        if not dashed:
            assert "dash" not in marks, f"{now}: the key explains a line that is not there"


@pytest.mark.parametrize("name", GRAPHS)
def test_no_line_of_before_hides_behind_a_line_of_now(name):
    for now, data, _, _ in pictures(GRAPHS[name]):
        lines = [t for t in data if t["type"] == "scatter" and "lines" in t.get("mode", "lines")]
        for t in (t for t in lines if is_old_line(t)):
            for o in (o for o in lines if not is_old_line(o)):
                same = o.get("xaxis", "x") == t.get("xaxis", "x") and (o["x"], o["y"]) == (t["x"], t["y"])
                same = same and PALE.get(o["line"].get("color")) == t["line"]["color"]
                assert not same, f"{now}: the past is the same as now, and it is still drawn"


@pytest.mark.parametrize("name", GRAPHS)
def test_the_calm_graph_has_no_past(name):
    """Before anything changes, there is nothing to compare."""
    graph = GRAPHS[name]
    if graph._scene.moved("any") or graph._state.named or name in ("shock", "other equation") or name.startswith("new equation"):
        return  # these graphs open with a comparison
    _, data, _, _ = next(iter(pictures(graph)))
    assert not [t for t in data if is_old_line(t)]


@pytest.mark.parametrize("name", GRAPHS)
def test_the_past_is_inside_the_picture(name):
    """An axis that follows the numbers of now also holds the old point and at least a part of the old line."""
    for now, data, layout, _ in pictures(GRAPHS[name]):
        for t in (t for t in data if is_old_line(t) or is_old_point(t)):
            panel = t.get("xaxis", "x")[1:]
            sides = [layout.get(i + panel, {}) for i in ("xaxis", "yaxis")]
            if any(s.get("type") == "log" or not s.get("range") for s in sides):
                continue
            (left, right), (low, high) = ((min(s["range"]), max(s["range"])) for s in sides)
            w, h = 0.01 * (right - left), 0.01 * (high - low)
            spots = [(x, y) for x, y in zip(t["x"], t["y"], strict=True) if isinstance(x, (int, float)) and isinstance(y, (int, float))]  # fmt: skip
            if is_old_line(t):  # a straight line has only two ends, so look between them too
                spots += [((1 - i / 9) * a + i / 9 * c, (1 - i / 9) * b + i / 9 * e) for (a, b), (c, e) in zip(spots, spots[1:], strict=False) for i in range(1, 9)]  # fmt: skip
            inside = [left - w <= x <= right + w and low - h <= y <= high + h for x, y in spots]
            assert not spots or any(inside), f"{now}: {t['line'] if is_old_line(t) else 'the old point'} is outside"
