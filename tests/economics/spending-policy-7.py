# level 2 | Chapter 9 | pm.spending(R=[...]) | plot("years")
import sys; None; from economics_harness import *; import pymacro101 as pm
def test_rule_has_the_slope():
    g = pm.spending(R=[2, 3, 1], a=[0, 0, -4], b=4).plot()
    assert '20 − (R' not in g._picture.subtitle, g._picture.subtitle
