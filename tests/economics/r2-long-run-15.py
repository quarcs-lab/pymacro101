# level 3 | Chapter 4 | pm.saving() | plot("diagram"), step "Shift of the new tools line"
from economics_harness import *
def test_shift_step_is_short():
    for now in ({"s": .3}, {"A": 3.0}):
        n = len(steps(pm.saving().plot("diagram"), now)[1]["text"].split()); assert n <= 70, f"{now}: {n} words"
