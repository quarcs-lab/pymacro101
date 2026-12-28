# level 2 | Chapter 3 | pm.production(A=2, K=800, L=100) | plot("extra")
import sys; None
from economics_harness import *
def test_extra_title_names_the_first_tools():
    m = pm.production(A=2, K=800, L=100); Y = lambda K: 2 * K ** (1 / 3) * 100 ** (2 / 3)
    assert abs(Y(801) - Y(800) - m['r']) < 1e-3 and Y(10) - Y(9) > 3
    assert 'one more tool' not in str(m.plot('extra').title)
