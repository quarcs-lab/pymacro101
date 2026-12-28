# level 2 | Chapter 10 | pm.policy(), pm.spending() | plot("curves") and plot("saving"), step by step
import sys; None; from economics_harness import *; import pymacro101 as pm
def test_no_arrival_between_two_changes():
    for g, now in ((pm.policy().plot(), {'i': 3, 'a': -2}), (pm.spending().plot('saving'), {'R': 3, 'families': 1})):
        ends = [s['text'] for s in steps(g, now) if s['name'] == 'New equilibrium']
        assert len(ends) == 2 and 'arrives' not in ends[0], ends[0]
