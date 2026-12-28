# level 2 | Chapter 10 | pm.policy() | plot("room"), step by step
import sys; None; from economics_harness import *; import pymacro101 as pm
def test_no_shift_without_a_change_of_room():
    said = ' '.join(s['text'] for s in steps(pm.policy().plot('room'), {'expected π': -2, 'b': 5}) if 'b goes' in s['text'])
    assert 'shifts to the right' not in said, said
