# level 3 | Chapter 15 | pm.currency() | plot("prices"), step for P
from economics_harness import *
def test_a_fixed_coin_is_not_worth_less_abroad():
    s = steps(pm.currency().plot("prices"), {"P": 4.0})
    assert not any("so it is worth less abroad too" in i["text"] for i in s), s
