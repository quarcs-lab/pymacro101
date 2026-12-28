# level 2 | Chapter 10 | pm.policy() | plot("late")
import sys; None; from economics_harness import *; import pymacro101 as pm
def test_cheap_loans_in_a_boom_are_no_help():
    said = text(pm.policy(a=-2).plot('late'), {'a': 4, 'delay': 0})
    assert 'wrong way' in said or 'raise its rate' in said, said
