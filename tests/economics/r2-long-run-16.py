# level 3 | Chapter 4 | pm.saving() | plot("rest"), step "Another place on the same curves"
from economics_harness import *
def test_rest_step_is_short():
    n = len(steps(pm.saving().plot("rest"), {"s": .3})[1]["text"].split()); assert n <= 60, f"{n} words"
