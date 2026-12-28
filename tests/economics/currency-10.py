# level 2 | Chapter 15 | pm.currency() | plot("prices")
import sys; None
from economics_harness import *
def plain(x): return re.sub(r"\s+", " ", re.sub("<.*?>", "", str(x)))
def test_the_price_rule_is_for_many_years():
    g = pm.currency().plot("prices"); p = g._picture
    assert re.search("long run|many years", plain(g.title) + plain(p.source) + plain(p.subtitle))
