# level 2 | Chapter 13 | pm.debt() | plot("gift")
import sys; None
from economics_harness import *
def test_the_gift_needs_its_interest():
    said = text(pm.debt().plot("gift"))
    assert "can pay the whole tax with them" not in said and "same interest rate" in said
