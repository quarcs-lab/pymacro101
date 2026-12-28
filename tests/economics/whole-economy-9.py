# level 2 | Chapter 16 | pm.economy(premium=...) | plot("path"), plot("prices")
import sys, re; None
from economics_harness import *
def test_a_rate_below_zero_is_said():
    for name in ('path', 'prices'):
        g = pm.economy(premium=4, years=3).plot(name); v = python_values(g, [{}], 12)[0]
        assert min(i['loan rate'] - i['premium'] + i['past π'] for i in v) > -0.05 or 'below zero' in g.text or 'stops at zero' in g.text, g.text
