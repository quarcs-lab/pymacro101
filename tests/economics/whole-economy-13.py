# level 2 | Chapter 16 | pm.learn.economy(...) | check()
import sys, re; None
from economics_harness import *
def test_check_answers_a_wrong_slope():
    m = pm.learn.economy('''s = 0.2, m = 1/2, past π = 2, e = 0
        K = 1077
        potential Y = 700
        loan rate = 2 + m (π - 2)
        x = -3 (loan rate - 2)
        π = past π + x / 2 + e
        Y = potential Y (1 + x / 100)
        ΔK = (s - (loan rate - 2) / 100) potential Y - 0.1 K
        Δpotential Y = (0.02 + ΔK / (3 K)) potential Y''')
    assert '≠' in repr(m.change(e=1).check())
