# level 3 | Chapter 15 | pm.balance() | plot("uses")
from economics_harness import *
def test_families_without_savings():
    g = pm.balance().plot("uses")
    t = text(g, {"Y": 500.0, "T": 200.0})
    assert "from their savings" not in t and "save −" not in t, t
    assert "save −" not in text(g, {"Y": 500.0})
