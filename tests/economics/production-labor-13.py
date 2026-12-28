# level 3 | Chapter 6 | pm.labor(...).compare(...) | two markets side by side
import sys; None
from economics_harness import *
def test_two_markets_question():
    g = pm.labor(name='a').compare(pm.labor(floor=6, name='b')).plot()
    assert pm.labor(demand=155)['L'] < pm.labor()['L']
    assert 'On which side do people lose their job' not in str(g.text)
