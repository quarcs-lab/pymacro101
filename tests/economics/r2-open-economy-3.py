# level 2 | Chapter 13 | pm.debt() | plot("lenders"), and plot("starts") with a rate that rises with the debt
from economics_harness import *
import re
def test_words_and_path_of_a_saver():
    for kw in (dict(debt=-0.2, deficit=-0.01, g=0.03), dict(debt=-0.5, deficit=0.01, i=0.06), dict(debt=-0.2, deficit=-0.01)):
        g = pm.debt(**kw).plot("lenders"); n = g._state.now; t = text(g); d = n["debt"]
        for _ in range(4000):
            d += (n["base"] + n["fear"] * max(0, d) - n["g"]) * d + n["deficit"]
            if abs(d) > 1e3: break
        m = re.search(r"closer to a rest, ([\d.,]+) percent", t)
        if m: assert abs(-100 * d - float(m[1])) < 1, (t, d)
        if d < 0: assert "It climbs without end" not in t, (t, d)
    assert "savings are used up" in text(pm.debt(debt=-0.5, deficit=0.01, i=0.06).plot("lenders"))
    assert "tipping point" not in text(pm.debt(debt=-0.2, deficit=-0.01).plot("lenders"), {"base": 0.06})
