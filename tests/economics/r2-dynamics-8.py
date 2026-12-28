# level 3 | Chapter 16 | pm.economy() | .compare(other).plot()
from economics_harness import *
def test_output_of_the_other_island():
    t = text(pm.economy().compare(pm.economy(e=3)).plot())
    assert "2.04 percent" in t and "above the path of" not in t, t
