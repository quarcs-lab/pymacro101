# level 3 | Chapter 13 | pm.debt() | plot("lenders"), story at the start
from economics_harness import *
def test_short():
    assert len(text(pm.debt().plot("lenders")).split()) <= 62
