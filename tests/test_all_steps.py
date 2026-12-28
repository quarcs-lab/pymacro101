"""The steps of every graph that has them: true words, whole pictures, and the same in Python and in the browser."""

from __future__ import annotations

import json
import math
import re
import shutil
import subprocess
from pathlib import Path

import pytest
from test_live import GRAPHS
from test_steps import moved, page_of, positions_of, same

HERE = Path(__file__).parent
STEPS = {name: g for name, g in GRAPHS.items() if g.has_steps}
NUMBER = r"(−?\d[\d,]*(?:\.\d+)?)"
UNITS = r"(?: percent| points?| units| notes| baskets)?"


def number(text: str) -> float:
    return float(text.replace("−", "-").replace(",", ""))


@pytest.mark.parametrize("name", STEPS)
def test_the_words_have_no_hole_and_agree_with_their_own_numbers(name):
    graph = STEPS[name]
    for now in positions_of(graph, 8):
        here = moved(graph, now)
        axes = set()
        for one in here._walk():
            text, where = one["text"], (now, one["name"], one["text"])
            assert text.endswith(".") and not re.search(r"\?|  | \.|\.\.|None|nan|: \.|, \.", text), where
            assert text[0].isupper() or text.split(" ")[0] in here._engine.data()["steps"] or len(text.split(" ")[0]) < 3, where
            for way, a, b in re.findall(rf"(rises|falls) from {NUMBER} to {NUMBER}", text):
                assert (number(b) > number(a)) if way == "rises" else (number(b) < number(a)), where
            for a, b in re.findall(rf"goes from {NUMBER} to {NUMBER}", text):
                assert a != b, where
            data, layout, _ = here._step_picture(one)
            axes.add(json.dumps([v["range"] for k, v in sorted(layout.items()) if k[1:5] == "axis" and "range" in v]))
            for t in data[len(graph._picture.data) :]:  # what the step adds
                if t.get("visible") is not False and t.get("type", "scatter") == "scatter":
                    assert all(math.isfinite(v) for v in [*t["x"], *t["y"]] if isinstance(v, (int, float))), where
        assert len(axes) < 2, f"{now}: the picture changes its size"


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node")
def test_the_browser_tells_the_same_steps():
    pages, jobs, mine = [], [], []
    for n, graph in enumerate(STEPS.values()):
        pages.append(page_of(graph))
        for now in positions_of(graph, 2)[-3:]:
            jobs.append({"page": n, "now": now})
            here = moved(graph, now)
            mine.append([(one, here._step_picture(one)) for one in here._walk()])
    run = subprocess.run(["node", HERE / "steps.js"], input=json.dumps({"pages": pages, "jobs": jobs}), capture_output=True, text=True, check=True)
    for job, python, browser in zip(jobs, mine, json.loads(run.stdout), strict=True):
        where = (list(STEPS)[job["page"]], job["now"])
        assert [(one["name"], one["text"]) for one, _ in python] == [(b["name"], b["text"]) for b in browser], where
        for (_, (data, layout, _)), b in zip(python, browser, strict=True):
            assert same(data, b["data"]) and same(layout, b["layout"]), where
