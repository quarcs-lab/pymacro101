# level 2 | Chapter 6 | pm.labor(floor=5) | plot("market"), step "The lowest wage stops the market"
import sys; None
from economics_harness import *
def test_labor_wage_falls_to_the_floor():
    last = steps(pm.labor(floor=5).plot(), {'demand': 110})[-1]
    assert (pm.labor(floor=5)['w'], pm.labor(floor=5, demand=110)['w']) == (6, 5)
    assert 'falls from 6 to 5' in str(last['text'])
    assert 'The wage cannot fall, so' not in str(last['text'])
