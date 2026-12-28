# level 2 | Chapter 15 | pm.currency(foreign=6) | plot("rates"), step by step
import sys; None
from economics_harness import *
def plain(x): return re.sub(r"\s+", " ", re.sub("<.*?>", "", str(x)))
def test_the_step_of_a_new_rule_tells_what_the_coin_does():
    g = pm.currency(foreign=6).plot()
    said = " ".join(plain(s["text"]) for s in steps(g, {"fixed": 0.0}))
    assert "from 100 to 90 notes" in said
