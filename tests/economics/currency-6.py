# level 2 | Chapter 15 | pm.currency(fixed=False, foreign=6) | plot("rates")
import sys; None
from economics_harness import *
def plain(x): return re.sub(r"\s+", " ", re.sub("<.*?>", "", str(x)))
def test_the_coin_rises_when_the_rate_abroad_falls():
    g = pm.currency(fixed=False, foreign=6).plot()
    before, after = (python_values(g, [n])[0][0]["E"] for n in ({}, {"foreign i": 5.0}))
    assert after > before
    assert "its coin loses" not in plain(text(g, {"foreign i": 5.0}))
