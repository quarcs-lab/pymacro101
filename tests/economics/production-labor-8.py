# level 2 | Chapter 3 | pm.learn.production(...) with other powers | plot("shares") and plot("markets")
import sys; None
from economics_harness import *
def test_shares_of_typed_powers():
    m = pm.learn.production('A = 2\nK = 800\nL = 100\nY = A K^(1/2) L^(1/2)\nr = 1/2 × Y / K\nw = 1/2 × Y / L')
    n = m.change(K=1600); assert abs(n['w'] * n['L'] / n['Y'] - 0.5) < 1e-9
    assert '67 and 33' not in str(n.plot('shares').text)
    assert '1/3' not in str(m.plot('markets')._picture.subtitle)
