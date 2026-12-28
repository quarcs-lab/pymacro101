# level 2 | Chapter 14 | pm.trade() | plot("prices"), story
from economics_harness import *
def test_the_price_is_named():
    t = text(pm.trade().plot(), {"fish": 3.0})
    assert "no reason to trade" in t and "instead of 4, this is what" not in t
    assert "price is" in t or "p = 2" in t
