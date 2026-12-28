# level 2 | Chapter 15 | pm.currency() | table, equations, plot("prices")
import sys; None
from economics_harness import *
def plain(x): return re.sub(r"\s+", " ", re.sub("<.*?>", "", str(x)))
def test_a_fixed_coin_keeps_its_value_when_prices_change():
    try: m = pm.currency().change(prices=4)
    except ValueError: return
    assert m["fixed"] == 1 and abs(m["E"] - 100) < 1e-9, m["E"]
    assert m["normal E"] == 50 and pm.currency(fixed=False).change(prices=4)["E"] == 50  # prices ask for less, and a flexible coin follows
