# level 2 | Chapter 6 | pm.learn.labor("w = ? / L = 60 - 20 w / L = 80 + 10 w") | .check()
import sys; None
from economics_harness import *
def test_check_of_a_wage_below_zero():
    m = pm.learn.labor('w = ?\nL = 60 - 20 w\nL = 80 + 10 w'); w = m['w']
    assert abs((60 - 20 * w) - (80 + 10 * w)) < 1e-6  # both sides are equal
    assert 'firms want more people than they can find' not in m.check().text
