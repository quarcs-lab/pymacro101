# level 3 | Chapter 13 | pm.debt() | plot("path")
import sys; None
from economics_harness import *
def test_an_unstable_rest_is_still_a_rest():
    g = pm.debt().plot("path"); now = {"i": 0.06, "deficit": -0.004}
    assert "tipping point is 40 percent" in text(g, now)
    assert not any("So it has no rest" in s["text"] for s in steps(g, now))
