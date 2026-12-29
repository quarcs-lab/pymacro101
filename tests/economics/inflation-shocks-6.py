# level 2 | Chapter 12 | pm.shocks() | plot("trust") and plot("banks")
import sys, re, warnings
warnings.filterwarnings('ignore')
None
from economics_harness import *
clean = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]*>', '', str(s)))

def test_bill_is_e_over_v():
    says = clean(text(pm.shocks(e=3).plot("trust"), {"v": 0.1, "m": 0.1}))
    assert "the cumulative shortfall is 30 percentage-point years when people have memory" in says, says
    says = clean(text(pm.shocks(e=3).plot("banks"), {"v": 0.1}))
    assert "29.9" not in says and "each island has a cumulative shortfall of 30 percentage-point years" in says, says
