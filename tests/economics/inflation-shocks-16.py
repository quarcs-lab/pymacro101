# level 2 | Chapter 12 | pm.shocks() | plot("world")
import sys, re, warnings
warnings.filterwarnings('ignore')
None
from economics_harness import *
clean = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]*>', '', str(s)))

def test_corners_and_the_way_back():
    past, path = 2.0, [(0.0, 2.0)]
    for e in (3, 0):
        x = -(past + e - 2) / 1.5; past = past + x / 2 + e; path.append((x, past))
    assert path[2][0] > path[1][0] and path[2][1] < path[1][1]      # year 2 lies in the corner "like cheap fuel"
    g = pm.shocks().plot("world")
    assert "way back" in clean(g.text + " " + str(g._picture.source)) or "old shock" in clean(g._picture.source), g._picture.source
