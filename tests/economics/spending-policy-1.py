# level 1 | Chapter 10 | pm.policy() | plot("curves"), step by step
import sys; None; from economics_harness import *; import pymacro101 as pm
def test_shock_before_answer():
    names = [s['name'] for s in steps(pm.policy(a=-2).plot(), {'i': 3})]
    assert names.index('Shift of the spending line') < names.index('Shift of the central bank line'), names
