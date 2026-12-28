# level 3 | Chapter 16 | pm.economy(e=3) | plot("path")
import sys, re; None
from economics_harness import *
def test_the_shock_is_not_the_rise_of_inflation():
    from economics_harness import lesson
    nb = json.loads(lesson("run-the-whole-economy").read_text()); s = ' '.join(''.join(c['source']) for c in nb['cells'])
    assert 'prices rise by 3 percent more than usual' not in s
