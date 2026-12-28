# level 1 | Chapter 13 | pm.debt() | plot("path")
import sys; None
from economics_harness import *
def test_a_falling_ratio_is_not_paying_back():
    g = pm.debt().plot("path"); now = {"i": 0.06, "deficit": -0.01}
    v = python_values(g, [now])[0][0]
    assert v["Δdebt"] < 0 < v["i"] * v["debt"] + v["deficit"]  # the ratio falls, and the government still borrows
    assert not any("pays back more than the interest" in s["text"] for s in steps(g, now))
