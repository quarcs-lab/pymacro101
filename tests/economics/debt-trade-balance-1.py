# level 1 | Chapter 14 | pm.trade() | plot("limits")
import sys; None
from economics_harness import *
def test_no_movement_along_curves_without_points():
    g = pm.trade().plot("limits")
    for p in (1.0, 3.0, 5.0):
        assert not any("both points move along" in s["text"] for s in steps(g, {"p": p})), p
    assert any("move along" in s["text"] for s in steps(pm.trade(p=3).plot("limits"), {"p": 2.5}))
