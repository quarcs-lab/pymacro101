# level 2 | Chapter 5 | pm.ideas().compare(pm.saving(k=1)) | compare: growth
import sys; None
import re
from economics_harness import *
T = lambda x: re.sub("<[^>]+>", "", str(x))
def test_growth_fits():
    d, l = drawn(pm.ideas().compare(pm.saving(k=1)).plot())
    top = max(max(t["y"]) for t in d if t.get("yaxis") == "y2")
    assert abs(top - 9.139) < .01 and l["yaxis2"]["range"][1] >= top, (top, l["yaxis2"]["range"])
    d, l = drawn(pm.ideas().compare(pm.saving(k=1)).plot(), {"s": .02})                     # and income that falls
    assert l["yaxis2"]["range"][0] <= min(min(t["y"]) for t in d if t.get("yaxis") == "y2") < -1.5
