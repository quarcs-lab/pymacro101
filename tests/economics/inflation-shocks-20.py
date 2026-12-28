# level 2 | Chapter 12 | pm.shocks() | plot("loop")
import sys, re, warnings
warnings.filterwarnings('ignore')
None
from economics_harness import *
clean = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]*>', '', str(s)))

def test_an_island_that_never_walks_back():
    for island in (pm.shocks(e=3, m=0), pm.shocks(e=3, v=0), pm.shocks(target=5, start=5).change(target=2)):
        assert "walks back" not in clean(island.plot("loop").text), clean(island.plot("loop").text)
