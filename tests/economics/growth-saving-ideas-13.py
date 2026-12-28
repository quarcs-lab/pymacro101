# level 3 | Chapter 1 | pm.growth() | plot("path")
import sys; None
import re
from economics_harness import *
T = lambda x: re.sub("<[^>]+>", "", str(x))
def test_hover():
    d, _ = drawn(pm.growth().plot("path")); assert not any("in year 0" in (t.get("hovertemplate") or "") for t in d)
