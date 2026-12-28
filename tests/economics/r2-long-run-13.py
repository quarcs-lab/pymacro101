# level 3 | Chapter 1 | pm.growth() | plot("path"), step "At once"
from economics_harness import *
def test_zero_growth():
    t = steps(pm.growth().plot("path"), {"first": 0.0})[1]["text"]; assert "grows more slowly" not in t, t
    t = steps(pm.growth(first=-1).plot("path"), {"first": 0.0})[1]["text"]; assert "shrinks less" not in t, t
