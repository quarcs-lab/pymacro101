# level 2 | Chapter 14 | pm.trade(p=3) | plot("winners")
import sys; None
from economics_harness import *
def test_old_shopping_needs_enough_shoes():
    g = pm.trade(p=3).plot("winners")
    for now in ({"n": 3.0, "tariff": 1.0}, {"n": 3.0, "p": 5.0}):
        made, needed = 5 - now["n"], 10 * 0.5
        assert made < needed and "verybody can do the old shopping" not in text(g, now)
    assert "verybody can do the old shopping" in text(g, {"tariff": 1.0})
