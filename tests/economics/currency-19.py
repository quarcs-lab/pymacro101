# level 3 | Chapter 15 | pm.currency() | plot("world")
import sys; None
from economics_harness import *
def plain(x): return re.sub(r"\s+", " ", re.sub("<.*?>", "", str(x)))
def test_a_fixed_dollar_price_does_not_fall():
    assert "fell by 0 percent" not in plain(pm.currency().plot("world", country="Panama").text)
