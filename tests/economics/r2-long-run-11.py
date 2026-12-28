# level 3 | Chapter 5 | pm.ideas(z=0) | plot("share")
from economics_harness import *
def test_no_ideas_before_and_after():
    t = text(pm.ideas(z=0).plot("share"), {"γ": .5}); assert "is 0, and not 0" not in t, t
