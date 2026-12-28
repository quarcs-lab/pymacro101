# level 2 | Chapter 3 | pm.production(A=2, K=800, L=100).change("Y = A K^(1/2) L^(1/2)") | table, plot("markets"), plot("shares")
import sys; None
from economics_harness import *
def test_changed_output_keeps_the_identities():
    m = pm.production(A=2, K=800, L=100).change('Y = A K^(1/2) L^(1/2)')
    assert abs(m['y'] - m['Y'] / m['L']) < 1e-6, (m['y'], m['Y'] / m['L'])
    assert abs(m['r'] * 800 / m['Y'] - 1 / 3) < 1e-9 and 'r = 1/2' in m.table().text and 'r = 1/2' in m.plot('markets').text
    right = m.change('r = 1/2 × Y / K', 'w = 1/2 × Y / L')
    assert 'extra output of the last' not in right.table().text + right.plot('markets').text
    curve = m.plot('income'); assert abs(curve._engine.run(curve._state.now)['y'] - m['y']) < 1e-9
