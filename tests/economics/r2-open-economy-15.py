# level 3 | Chapter 14 | pm.trade() | plot("limits"), step "The curve of ... moves"
from economics_harness import *
def test_short():
    assert len(steps(pm.trade().plot("limits"), {"foreign fish": 9.0})[1]["text"].split()) <= 62
