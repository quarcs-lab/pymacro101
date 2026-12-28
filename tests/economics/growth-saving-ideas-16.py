# level 3 | Chapter 4 | pm.saving(k=1) | plot("path"), step and story
import sys; None
import re
from economics_harness import *
T = lambda x: re.sub("<[^>]+>", "", str(x))
def test_same_number():
    for s in steps(pm.saving(k=1).plot("path"), {"k": 3.0}):
        for a, b in re.findall(r"is ([\d.]+), and not ([\d.]+)", T(s["text"])): assert a.rstrip(".") != b.rstrip("."), T(s["text"])
    g = pm.saving(k=1).plot("path")
    for k in sliders(g)["k"]: assert " 1 times " not in T(text(g, {"k": k})), T(text(g, {"k": k}))
