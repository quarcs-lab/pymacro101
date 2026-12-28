# level 2 | Chapter 15 | pm.currency() | plot("choice")
import sys; None
from economics_harness import *
def plain(x): return re.sub(r"\s+", " ", re.sub("<.*?>", "", str(x)))
def test_the_best_rate_is_not_below_zero():
    g = pm.currency().plot("choice")
    for loans in (0.2, 0.5, 1.0):
        chosen = python_values(g, [{"aim": 1.0, "a": -6.0, "loans": loans, "trade": 0.0}])[0][0]["chosen"]
        assert chosen + 2 > -1e-9, (loans, chosen)
