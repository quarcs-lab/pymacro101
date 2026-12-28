# level 3 | Chapter 11 | pm.inflation() | plot("world") and plot("firms")
import sys, re, warnings
warnings.filterwarnings('ignore')
None
from economics_harness import *
clean = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]*>', '', str(s)))

def test_no_rise_by_a_negative_number():
    assert "raises inflation by −" not in clean(text(pm.inflation(country="Japan").plot("world"), {"rise": -0.6}))
    says = clean(text(pm.inflation().plot("firms"), {"x": -8})); assert not ("firm raises its price" in says and "= −6 percent" in says), says
