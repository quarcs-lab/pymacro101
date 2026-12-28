# level 3 | Chapter 1 | pm.growth(country=...) | plot("path")
import sys; None
import re
from economics_harness import *
T = lambda x: re.sub("<[^>]+>", "", str(x))
import json, pathlib
def cells(name):
    from economics_harness import lesson
    return ["".join(c["source"]) for c in json.loads(lesson(name.removesuffix(".ipynb")).read_text())["cells"]]
def test_dashed():
    d, _ = drawn(pm.growth(country="Japan", other="Bolivia", since=1950).plot())
    assert any(t["line"].get("dash") for t in d if t.get("line")) or not any("dashed line shows what steady growth" in c for c in cells("start-here.ipynb"))
