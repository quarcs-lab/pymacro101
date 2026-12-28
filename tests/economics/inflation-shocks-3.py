# level 1 | Chapter 12 | pm.shocks() | plot("banks")
import sys, re, warnings
warnings.filterwarnings('ignore')
None
from economics_harness import *
clean = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]*>', '', str(s)))

def test_slow_bank_is_not_a_sleeping_bank():
    says = clean(text(pm.shocks().plot("banks"), {"m1": 0.05}))
    assert "does not answer" not in says and "never comes back" not in says, says
    assert "does not answer" in clean(text(pm.shocks().plot("banks"), {"m1": 0}))
