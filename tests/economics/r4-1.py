# level 2 | Chapter 16 | pm.economy() | plot("crisis"), a gap below -15 percent
from economics_harness import *
def test_real_countries_did_fall_this_deep():
    t = text(pm.economy().plot("crisis"), {"premium": 6.0})
    assert "No real country fell this deep" not in t and "read the direction and not the size" in t, t
