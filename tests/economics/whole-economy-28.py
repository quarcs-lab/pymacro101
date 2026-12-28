# level 3 | Chapter 16 | pm.economy(surprises=7) | plot("plans")
import sys, re; None
from economics_harness import *
def test_what_the_bars_show_is_counted():
    g = pm.economy(surprises=7).plot('plans'); n = [a['text'] for a in drawn(g, {'s': 0.21})[1]['annotations']]
    a, b = (float(i.split(' ')[0]) for i in n[:2]); assert a == b or 'none gets worse' not in text(g, {'s': 0.21}), (a, b)
