# level 2 | Chapter 15 | pm.currency() | plot("rates"), plot("goals"), table
from economics_harness import *
def test_expensive_island_is_told():
    for name in ("goals", "rates"):
        t = text(pm.currency().change(prices=4).plot(name))
        assert "leaves" in t or "expensive" in t, t
