# level 3 | Chapter 10 | pm.policy() | plot("curves"), step by step
import sys; None; from economics_harness import *; import pymacro101 as pm
def test_step_says_why_the_real_rate_follows():
    said = [s['text'] for s in steps(pm.policy().plot(), {'i': 3}) if s['name'] == 'Shift of the central bank line'][0]
    assert 'expect' in said, said
