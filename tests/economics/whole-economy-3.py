# level 1 | Chapter 16 | pm.economy(e=3) | plot("path")
import sys, re; None
from economics_harness import *
def test_expensive_loans_do_not_explain_less_saving():
    g = pm.economy(e=3).plot()
    for more in ({'s': 0.16}, {'A': 0.9}): assert 'Loans were expensive' not in text(g, more), text(g, more)
