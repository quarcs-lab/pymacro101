# level 1 | Chapter 16 | pm.economy(), pm.learn.economy() | change(K=...), predict(K=...)
import sys, re; None
from economics_harness import *
def test_fewer_tools_do_not_make_the_island_richer():
    calm, storm = pm.economy().simulate(years=20).data['Y'], pm.economy().change(K=800).simulate(years=20).data['Y']
    assert (storm <= calm + 1e-6).all(), (calm[20], storm[20])
