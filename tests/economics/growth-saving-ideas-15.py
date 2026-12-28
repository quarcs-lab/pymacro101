# level 3 | Chapter 4 | pm.saving(k=1) | plot("diagram"), last step
import sys; None
import re
from economics_harness import *
T = lambda x: re.sub("<[^>]+>", "", str(x))
def test_was_never_there():
    last = T(steps(pm.saving(k=1).plot("diagram"), {"d": .3})[-1]["text"]); assert "it was 4 at the old rest" not in last, last
