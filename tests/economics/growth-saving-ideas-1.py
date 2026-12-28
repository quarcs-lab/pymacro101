# level 1 | Chapter 5 | pm.ideas() | plot("share")
import sys; None
import re
from economics_harness import *
T = lambda x: re.sub("<[^>]+>", "", str(x))
def income(share=.05, z=.5, n=.02, T=100, L=100, A=125.0):
    for _ in range(T): A, L = A + z * share * L, L * (1 + n)
    return A ** (1 / 3) * (1 - share)
def test_n_share():
    assert income(n=.03) > income(n=.02) and income(n=.03, T=400) > income(n=.02, T=400)   # higher in the long run
    g = pm.ideas().plot("share"); told = T(text(g, {"n": .03})) + " ".join(T(s["text"]) for s in steps(g, {"n": .03}))
    assert not re.search(r"in the long run (is [\d.,]+ percent lower|falls)", told), told
    for now in ({"n": .03}, {"n": .01}):
        told = T(text(g, now)); assert ("income grows faster" if now["n"] > .02 else "income grows more slowly") in told, told
