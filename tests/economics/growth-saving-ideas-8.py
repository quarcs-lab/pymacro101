# level 2 | Chapter 5 | pm.ideas() | plot("path"), story
import sys; None
import re
from economics_harness import *
T = lambda x: re.sub("<[^>]+>", "", str(x))
def income(share=.05, z=.5, n=.02, T=100, L=100, A=125.0):
    for _ in range(T): A, L = A + z * share * L, L * (1 + n)
    return A ** (1 / 3) * (1 - share)
def test_stays_lower():
    assert income(share=.5, z=.35, T=100) < income(T=100) and income(share=.5, z=.35, T=300) > income(T=300)
    told = T(text(pm.ideas().plot("path"), {"share": .5, "z": .35})); assert "stays lower" not in told, told
    back = T(text(pm.ideas().plot("path"), {"share": .1, "n": 0.0}))                       # higher for some years only
    assert income(share=.1, n=0, T=25) > income(T=25) and income(share=.1, n=0, T=100) < income(T=100)
    assert "then it is higher" not in back and "then lower again" in back, back
