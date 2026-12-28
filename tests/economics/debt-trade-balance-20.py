# level 3 | Chapter 14 | pm.trade(p=3) | plot("limits")
import sys; None
from economics_harness import *
def test_only_one_curve_moves():
    g = pm.trade(p=3).plot("limits")
    told = [s for s in steps(g, {"fish": 8.0})[1:]]
    assert told and not any("so the curves change" in s["text"] for s in told)
