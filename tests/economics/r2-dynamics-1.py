# level 2 | Chapter 12 | pm.shocks() | plot("rate")
from economics_harness import *
def test_trap_after_year_4():
    g = pm.shocks().plot("rate"); now = {"zero limit": 1.0, "m": 0.0, "a": -4.0, "years of a": 5.0}
    past, held = 2.0, False
    for t in range(1, 11):
        a, e = (-4 if t <= 5 else 0), (3 if t == 1 else 0)
        i = max(0, 2 + past); held = held or 2 + past < 0
        past = past + 0.5 * (a - 2 * (i - past - 2)) + e
    assert held and past < -10
    assert "changes nothing" not in text(g, now), text(g, now)
