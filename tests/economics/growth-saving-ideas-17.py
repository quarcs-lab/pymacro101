# level 3 | Chapter 4 | pm.saving(k=1) | plot("diagram")
import sys; None
import re
from economics_harness import *
T = lambda x: re.sub("<[^>]+>", "", str(x))
import json, pathlib
def cells(name):
    from economics_harness import lesson
    return ["".join(c["source"]) for c in json.loads(lesson(name.removesuffix(".ipynb")).read_text())["cells"]]
def test_bar():
    k, bar = 1.0, []
    for _ in range(4): bar.append(.4 * k ** (1 / 3) - .1 * k); k += bar[-1]
    assert bar[2] > bar[1] > bar[0]
    assert not any("grows fastest right after the storm. Then the new tools" in c for c in cells("move-an-economy.ipynb"))
