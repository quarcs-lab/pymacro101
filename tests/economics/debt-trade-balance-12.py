# level 2 | Chapter 13 | pm.debt() | plot("lenders")
import sys; None
from economics_harness import *
def test_the_climb_is_first_slower():
    g = pm.debt().plot("lenders"); d = [y["debt"] for y in python_values(g, [{"debt": 0.0}], 80)[0]]
    assert d[2] - d[1] < d[1] - d[0]
    assert "the higher it is, the faster it climbs" not in text(g, {"debt": 0.0})
