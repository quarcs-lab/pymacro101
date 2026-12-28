# level 2 | Chapter 11 | pm.inflation() | plot("curve"), step by step
import sys, re, warnings
warnings.filterwarnings('ignore')
None
from economics_harness import *
clean = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]*>', '', str(s)))

def test_firms_do_not_always_follow_expected_inflation():
    says = clean(steps(pm.inflation(x=2).change(start=5).plot("curve"), {})[-1]["text"])
    assert "as fast as people expect, whatever the output gap is" not in says, says
