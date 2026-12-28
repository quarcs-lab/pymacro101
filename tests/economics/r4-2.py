# level 2 | Chapter 13 | pm.debt() | plot("gift"), the start: i above g, as in the advice that Carlos chose
from economics_harness import *
def test_the_gift_starts_with_i_above_g():
    g = pm.debt().plot("gift"); s = g._state.now
    assert s["i"] > s["g"], s
