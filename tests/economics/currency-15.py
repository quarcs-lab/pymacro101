# level 2 | Chapter 15 | pm.currency(fixed=False, c=15, foreign=8, own=0) | table, plot("rates")
import sys; None
from economics_harness import *
def plain(x): return re.sub(r"\s+", " ", re.sub("<.*?>", "", str(x)))
def test_a_coin_has_no_value_below_zero():
    try: m = pm.currency(fixed=False, c=15, foreign=8, own=0)
    except ValueError: return
    assert m["E"] > 0
