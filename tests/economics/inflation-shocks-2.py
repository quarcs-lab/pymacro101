# level 1 | Chapter 12 | pm.shocks() | plot("rate")
import sys, re, warnings
warnings.filterwarnings('ignore')
None
from economics_harness import *
clean = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]*>', '', str(s)))

def test_trap_at_zero():
    past, path = 2.0, []
    for t in range(1, 31):
        a = -5.0 if t <= 3 else 0.0
        x = (a - 1.0 * (past - 2)) / 1.5; p = past + x / 2; i = 2 + past + (p - 2) / 2
        if i < 0: x = a + 2 * (past + 2); p = past + x / 2
        path.append(p); past = p
    assert path[-1] < -1000                            # prices fall without end
    says = clean(text(pm.shocks(a=-5, years=3).plot("rate"), {"zero limit": 1}))
    assert "still comes back" not in says, says
