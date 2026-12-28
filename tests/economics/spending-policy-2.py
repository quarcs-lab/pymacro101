# level 2 | Chapter 9 | pm.spending() | plot("curve"), step by step
import sys; None; from economics_harness import *; import pymacro101 as pm
def test_shock_before_rate():
    names = [s['name'] for s in steps(pm.spending().plot(), {'a': -2, 'R': 1})]
    assert names.index('Shift of the spending line') < names.index('Movement along the spending line'), names
