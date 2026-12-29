# level 2 | Chapter 12 | pm.learn.shocks() and pm.learn.inflation() with trust | plot("banks"); inflation: plot("busy"), plot("rate"), plot("plans"); shocks plot("rate") with half trust
import sys, re, warnings
warnings.filterwarnings('ignore')
None
from economics_harness import *
clean = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]*>', '', str(s)))

def test_island_with_trust_keeps_its_equation():
    island = pm.learn.shocks("""
        b = 2, m = 1/2, v = 1/2, target = 2, past π = 2, a = 0, e = 0
        x = a - b m (π - target)
        π = target + v x + e
    """).change(e=3)
    try: says = clean(island.plot("banks").text)
    except ValueError: return                           # to refuse is right too
    assert "each island has a cumulative shortfall of 6 percentage-point years" not in says, says
