# level 3 | Chapter 15 | pm.currency() | plot("ways"), and plot("rates") with trade=0
import sys; None
from economics_harness import *
def plain(x): return re.sub(r"\s+", " ", re.sub("<.*?>", "", str(x)))
def test_without_trade_foreign_buyers_do_not_react():
    assert "is −2 and not −2" not in plain(text(pm.currency().plot("ways"), {"trade": 0.0}))
    said = " ".join(plain(s["text"]) for s in steps(pm.currency(fixed=False, trade=0).plot(), {"own i": 5.0}))
    assert "foreign buyers buy less" not in said
