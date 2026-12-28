# level 2 | Chapter 12 | pm.shocks() and pm.inflation() | shocks plot("rule"); inflation plot("busy")
import sys, re, warnings
warnings.filterwarnings('ignore')
None
from economics_harness import *
clean = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]*>', '', str(s)))

def test_a_rate_below_zero_needs_a_word():
    says = clean(text(pm.shocks().plot("rule"), {"past π": 0, "π": 0, "target": 6}))
    assert "announces −1 percent" not in says or "zero" in says, says
