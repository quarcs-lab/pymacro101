# level 2 | Chapter 4 | pm.saving() | plot("diagram"), last step
import sys; None
import re
from economics_harness import *
T = lambda x: re.sub("<[^>]+>", "", str(x))
def test_never_arrives():
    k = 8.0
    for _ in range(60): k += .3 * 2 * k ** (1 / 3) - .1 * k
    assert k < 14.65 < 6 ** 1.5
    last = T(steps(pm.saving().plot("diagram"), {"s": .3})[-1]["text"]); assert "until it arrives" not in last, last
