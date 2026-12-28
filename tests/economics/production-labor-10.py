# level 2 | Chapter 6 | pm.learn.labor("w = 6 / L = 100 - 20 w / without a job = 20 + 10 w - L") | table, .steps(), .check()
import sys; None
from economics_harness import *
def test_check_finds_negative_jobs():
    m = pm.learn.labor('w = 6\nL = 100 - 20 w\nwithout a job = 20 + 10 w - L')
    assert m['L'] < 0 and not m.check().good
    assert 'nobody has a job, and nobody wants one' in pm.learn.labor('w = ?\nL = 10 - 20 w\nL = -100 + 10 w').check().text
