# level 3 | Chapter 10 | pm.policy() | plot("parts")
import sys; None; from economics_harness import *; import pymacro101 as pm
def test_question_has_an_answer():
    for m in (pm.policy(a=-12), pm.policy(a=-2, b=0), pm.policy(a=2)):
        assert 'Who fills the hole' not in m.plot('parts').text
