# level 2 | Chapter 15 | pm.currency(inflation=5) | plot("choice")
import sys; None
from economics_harness import *
def plain(x): return re.sub(r"\s+", " ", re.sub("<.*?>", "", str(x)))
def test_the_fixed_island_is_the_same_in_both_graphs():
    m = pm.currency(inflation=5)
    two = python_values(m.plot("choice"), [{}])[0][0]["gap two"]
    assert abs(two - m["x"]) < 1e-9, (two, m["x"])
