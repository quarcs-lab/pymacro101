# level 3 | Chapter 10 | pm.policy() | plot("late")
import sys; None; from economics_harness import *; import pymacro101 as pm
def test_sum_of_sizes_is_named():
    said = pm.policy(a=-2).plot('late').text
    assert 'sign' in said or 'size' in said, said
