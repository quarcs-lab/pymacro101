# level 2 | Chapter 15 | pm.currency(country="Mexico", other="Turkey") | plot("value")
import sys; None
from economics_harness import *
def plain(x): return re.sub(r"\s+", " ", re.sub("<.*?>", "", str(x)))
def test_no_currency_is_at_zero():
    g = pm.currency(country="Mexico", other="Turkey").plot()
    for since in (1970.0, 1980.0, 1990.0):
        assert not re.search(r"was at 0\.(?!\d)", plain(text(g, {"since": since})))
