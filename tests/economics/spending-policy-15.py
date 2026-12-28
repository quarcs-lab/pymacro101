# level 3 | Chapter 10 | pm.policy() | plot("room")
import sys; None; from economics_harness import *; import pymacro101 as pm
def test_no_negative_room_in_words():
    assert '= −4 percent to output' not in text(pm.policy().plot('room'), {'expected π': -2, 'r': 0})
