# level 2 | Chapter 10 | pm.policy() | plot("strict")
import sys; None; from economics_harness import *; import pymacro101 as pm
def test_calm_year_has_the_normal_rate():
    d, l = drawn(pm.policy().plot('strict'), {'r': 5})
    real = [t for t in d if t['type'] == 'bar'][-1]['y'][0]
    assert abs(real - 5) < 1e-9, real
