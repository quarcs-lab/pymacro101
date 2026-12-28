# level 3 | Chapter 12 | pm.shocks() | plot("world")
import sys, re, warnings
warnings.filterwarnings('ignore')
None
from economics_harness import *
clean = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]*>', '', str(s)))

def test_hover_names_changes():
    data, _ = drawn(pm.shocks().plot("world", country="Chile"))
    mine = [str(t.get("hovertemplate")) for t in data if "Chile" in str(t.get("hovertemplate"))]
    assert mine and all("change" in m for m in mine), mine
