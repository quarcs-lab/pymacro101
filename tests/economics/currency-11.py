# level 2 | Chapter 15 | pm.currency(free=False, loans=0) and pm.currency(fixed=False, loans=0, trade=0) | plot("rates")
import sys; None
from economics_harness import *
def plain(x): return re.sub(r"\s+", " ", re.sub("<.*?>", "", str(x)))
def test_a_boom_does_not_ask_for_a_lower_rate():
    for m in (pm.currency(free=False, loans=0), pm.currency(fixed=False, loans=0, trade=0)):
        assert "is low enough" not in plain(text(m.plot(), {"a": 2.0}))
