# level 3 | Chapter 15 | pm.currency() | plot("prices"), step "Another place on the same curve"
from economics_harness import *
def test_short():
    assert len(steps(pm.currency().plot("prices"), {"P": 4.0})[1]["text"].split()) <= 70
