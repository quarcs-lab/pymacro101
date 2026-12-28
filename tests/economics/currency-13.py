# level 2 | Chapter 15 | pm.currency(foreign=2) or slider a below 0 | plot("bill")
import sys; None
from economics_harness import *
def plain(x): return re.sub(r"\s+", " ", re.sub("<.*?>", "", str(x)))
def test_low_rates_abroad_are_not_called_high():
    for g, now in ((pm.currency(foreign=2).plot("bill"), {}), (pm.currency().plot("bill"), {"a": -2.0})):
        h = moved(g, now)
        assert not plain(h.title).startswith("High") and "falls back" not in plain(h.text)
