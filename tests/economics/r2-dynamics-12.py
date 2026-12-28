# level 3 | Chapter 12 | pm.shocks() | plot(), steps Start, Year 2, Year 3, and The years after
from economics_harness import *
def test_short_steps():
    g = pm.shocks().plot()
    for now in ({"e": 3.0}, {"a": 3.0}):
        for s in steps(g, now): assert len(s["text"].split()) <= 75, (len(s["text"].split()), s)
