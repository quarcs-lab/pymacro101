# level 1 | Chapter 5 | pm.ideas() | plot("share")
import sys; None
import re
from economics_harness import *
T = lambda x: re.sub("<[^>]+>", "", str(x))
def income(share=.05, z=.5, n=.02, T=100, L=100, A=125.0):
    for _ in range(T): A, L = A + z * share * L, L * (1 + n)
    return A ** (1 / 3) * (1 - share)
def test_no_new_ideas():
    assert abs(income(share=0, T=2000) - 5) < 1e-6 and abs(income(z=0, T=2000) - 4.75) < 1e-6
    g = pm.ideas().plot("share")
    for now in ({"share": 0.0}, {"z": 0.0}):
        told = T(text(g, now)) + " ".join(T(s["text"]) for s in steps(g, now))
        assert "in the long run is 100 percent lower" not in told and not re.search(r"in the long run falls from 4\.75 to 0\.(\s|[A-Z]|$)", told), told
