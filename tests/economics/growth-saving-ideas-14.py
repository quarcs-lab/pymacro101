# level 3 | Chapter 4 | pm.saving() | plot("world")
import sys; None
import re
from economics_harness import *
T = lambda x: re.sub("<[^>]+>", "", str(x))
def test_twice_rounded():
    told = T(text(pm.saving().plot("world"), year=1)); assert "Among all 149 countries, it grew at the same speed" in told, told
