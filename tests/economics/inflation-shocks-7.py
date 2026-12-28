# level 2 | Chapter 12 | pm.shocks() | plot("banks")
import sys, re, warnings
warnings.filterwarnings('ignore')
None
from economics_harness import *
clean = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]*>', '', str(s)))

def test_a_sleeping_bank_does_not_always_save_output():
    g = pm.shocks().plot("banks")
    for now in ({"e": 0, "a": -3, "m1": 0}, {"e": -4, "m1": 0}):
        assert "not answer saves output" not in clean(text(g, now)), clean(text(g, now))
