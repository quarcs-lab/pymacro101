# level 2 | Chapter 11 | pm.inflation() | plot("path"), step by step
import sys, re, warnings
warnings.filterwarnings('ignore')
None
from economics_harness import *
clean = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]*>', '', str(s)))

def test_path_steps_in_special_cases():
    says = lambda g, now={}: " ".join(clean(s["text"]) for s in steps(g, now))
    assert "The gap is closed again" not in says(pm.inflation(x=2, years=12).plot())
    assert "people remember its inflation" not in says(pm.inflation(e=2).change(e=0).plot())
    assert "The gap lasts longer" not in says(pm.inflation().plot(), {"years of x": 3}) or "zero" in says(pm.inflation().plot(), {"years of x": 3})
