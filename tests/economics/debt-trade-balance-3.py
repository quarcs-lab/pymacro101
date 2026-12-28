# level 1 | Chapter 15 | pm.balance() | plot("tariff")
import sys; None
from economics_harness import *
def test_imports_are_not_below_zero():
    g = pm.balance().plot("tariff")
    for v in python_values(g, grid(g) + corners(g)):
        assert v[0]["imports"] >= -1e-9 and v[0]["exports"] >= -1e-9
        assert abs(v[0]["exports"] - v[0]["imports"] - v[0]["NX"]) < 1e-9
