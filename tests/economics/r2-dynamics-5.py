# level 2 | Chapter 12 | pm.shocks(), pm.economy() | .compare() with three or more islands, .plot()
from economics_harness import *
def test_bars_show_the_shock():
    g = pm.shocks(e=3).compare(pm.shocks(m=2, e=3), pm.shocks(m=1, e=3)).plot()
    y = [t["y"] for t in drawn(g)[0] if t["type"] == "bar"][-1]
    assert max(y) - min(y) > 0.5, (g.title, y)
