# level 2 | Chapter 12 | pm.shocks() | plot("loop") and plot("banks")
import sys, re, warnings
warnings.filterwarnings('ignore')
None
from economics_harness import *
clean = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]*>', '', str(s)))

def test_loop_and_banks_warn_about_zero():
    assert "below zero" in clean(pm.shocks(a=-4, years=8).plot("diagram").text)
    assert "zero" in clean(pm.shocks(a=-4, years=8).plot("loop").text)
    assert "zero" in clean(text(pm.shocks().plot("banks"), {"e": 0, "a": -6, "years of a": 5}))
