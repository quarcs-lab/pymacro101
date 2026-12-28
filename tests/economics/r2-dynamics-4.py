# level 2 | Chapter 11 | pm.inflation() | plot(), step for e
from economics_harness import *
def test_shock_and_open_gap():
    g = pm.inflation().plot(); now = {"x": 4.0, "years of x": 3.0, "e": 3.0}
    p = [y["π"] for y in python_values(g, [now], 9)[0]]
    assert abs(p[1] - 7) < 1e-6 and abs(p[3] - 11) < 1e-6
    for s in steps(g, now):
        assert "inflation stays" not in s["name"] or "The shock" not in s["name"], s
        assert "as fast in the next years" not in s["text"], s
