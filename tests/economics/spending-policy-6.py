# level 2 | Chapter 9 | pm.spending(R=[...]) | plot("years")
import sys; None; from economics_harness import *; import pymacro101 as pm
def test_visitor_is_right():
    said = pm.spending(R=[2, 3, 1]).plot().text
    assert not ('by −1 point. In truth, the effect is −1' in said and 'Why is the visitor wrong' in said), said
