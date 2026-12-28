# level 2 | Chapter 14 | pm.trade(p=3) | plot("winners")
import sys; None
from economics_harness import *
def test_winners_agrees_with_prices():
    now = {"fish": 1.0, "p": 1.5}
    assert "both can have more than alone" in text(pm.trade(p=3).plot("prices"), now)
    assert "do not trade" not in text(pm.trade(p=3).plot("winners"), now)
