# level 2 | Chapter 5 | pm.ideas() | plot("path"), step for z and share
import sys; None
import re
from economics_harness import *
T = lambda x: re.sub("<[^>]+>", "", str(x))
def income(share=.05, z=.5, n=.02, T=100, L=100, A=125.0):
    for _ in range(T): A, L = A + z * share * L, L * (1 + n)
    return A ** (1 / 3) * (1 - share)
def test_z_zero():
    assert income(z=0, T=300) == income(z=0, T=0)
    s = steps(pm.ideas().plot("path"), {"z": 0.0})
    assert "grows as fast as before" not in T(s[-1]["text"]), T(s[-1]["text"])
    for m, now in ((pm.ideas(n=0), {"share": .1}), (pm.ideas(n=-.01), {"n": 0.0})):         # growth fades without more researchers
        told = T(steps(m.plot("path"), now)[-1]["text"])
        assert "growth fades to zero as before" in told and "as fast as before" not in told, told
