# level 3 | Chapter 14 | pm.trade() | plot("prices"), step "Turn of the line of ..."
from economics_harness import *
def test_short():
    assert len(steps(pm.trade().plot(), {"foreign fish": 9.0})[1]["text"].split()) <= 65
