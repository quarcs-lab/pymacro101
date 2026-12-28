# level 2 | Chapter 15 | pm.currency(own=6, inflation=4, fixed=False) | plot("jump")
import sys; None
from economics_harness import *
def plain(x): return re.sub(r"\s+", " ", re.sub("<.*?>", "", str(x)))
def test_more_interest_for_more_inflation_makes_no_jump():
    m = pm.currency(own=6, inflation=4, fixed=False)
    assert abs(m["E"] - 100) < 1e-9
    assert python_values(m.plot("jump"), [{}])[0][0]["E"] < 101
