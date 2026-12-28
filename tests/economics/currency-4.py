# level 2 | Chapter 15 | pm.currency() | plot("choice")
import sys; None
from economics_harness import *
def plain(x): return re.sub(r"\s+", " ", re.sub("<.*?>", "", str(x)))
def test_no_best_rate_when_nobody_answers_to_it():
    g = pm.currency().plot("choice")
    for a in (-6.0, 0.0, 2.0):
        for f in (python_values, browser_values):
            assert abs(f(g, [{"aim": 1.0, "loans": 0.0, "trade": 0.0, "a": a}])[0][0]["chosen"] - 2) < 1e-9
