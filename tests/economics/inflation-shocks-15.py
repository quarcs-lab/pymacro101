# level 2 | Chapter 11 | pm.inflation() | plot("world")
import sys, re, warnings
warnings.filterwarnings('ignore')
None
from economics_harness import *
clean = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]*>', '', str(s)))

def test_steeper_or_flatter():
    assert "steeper" not in clean(text(pm.inflation(country="Japan").plot("world"), {"rise": -0.6}))
    assert "flatter" not in clean(text(pm.inflation(country="India").plot("world"), {"rise": 0}))
