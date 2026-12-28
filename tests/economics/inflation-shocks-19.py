# level 2 | Chapter 11 | pm.inflation() | plot("plans") and plot("busy")
import sys, re, warnings
warnings.filterwarnings('ignore')
None
from economics_harness import *
clean = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]*>', '', str(s)))

def test_impossible_gaps_have_a_word():
    says = clean(text(pm.inflation().plot("plans"), {"v": 0.1, "past π": 10, "goal": 0}))
    assert "small gaps" in says or "55 percent" not in says, says
    says = clean(text(pm.inflation().plot("busy"), {"v": 1.5, "x": 4, "forgets": 1}))
    assert "small gaps" in says or "256 percent" not in says, says
