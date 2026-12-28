# level 3 | Chapter 15 | pm.currency() | plot("rates"), Start
from economics_harness import *
def test_short():
    assert len(steps(pm.currency().plot(), {})[0]["text"].split()) <= 55
