# level 2 | Chapter 14 | pm.trade() | plot("workers")
import sys; None
from economics_harness import *
def test_as_much_as_before_is_not_less():
    g = pm.trade().plot("workers")
    for n in (4.0, 8.0): assert "less of the other" not in text(g, {"n": n, "m": 1.0})
    assert "less of the other" in text(g, {"n": 3.0, "m": 1.0})
