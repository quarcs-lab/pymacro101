# level 2 | Chapter 10 | pm.policy() | plot("curves")
import sys; None; from economics_harness import *; import pymacro101 as pm
def test_no_rate_with_b_zero():
    assert 'Which interest rate i closes the gap' not in text(pm.policy(a=-2).plot(), {'b': 0})
