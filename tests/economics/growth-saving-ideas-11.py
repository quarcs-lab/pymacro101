# level 2 | Chapter 4 | pm.learn.saving() | plot("diagram")
import sys; None
import re
from economics_harness import *
T = lambda x: re.sub("<[^>]+>", "", str(x))
def test_no_rest():
    m = pm.learn.saving("A = 0.4, s = 0.2, d = 0.1, k = 8\n y = A k\n Δk = s y - d k")
    told = T(m.change(s=.3).plot("diagram").text); assert "at rest rises from" not in told, told
    g = m.plot("diagram"); assert "at rest" not in T(text(g, {"s": .3, "A": .6})) and "now finds a resting point, with an income per person of 3.2" in T(text(g, {"s": .25}))
    for kind in ("path", "diagram"): m.change(s=.8, A=.6).plot(kind).figure      # huge numbers are no error
