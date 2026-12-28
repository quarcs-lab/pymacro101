# level 3 | Chapter 13 | pm.debt() | plot("forces")
from economics_harness import *
def test_forces_on_savings():
    t = text(pm.debt(debt=-0.2, deficit=-0.01).plot("forces"))
    assert "takes away −" not in t and "adds −" not in t, t
