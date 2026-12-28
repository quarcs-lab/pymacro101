# level 2 | Chapter 5 | pm.ideas().compare(pm.saving(k=1)) | compare: income
import sys; None
import re
from economics_harness import *
T = lambda x: re.sub("<[^>]+>", "", str(x))
def income(share=.05, z=.5, n=.02, T=100, L=100, A=125.0):
    for _ in range(T): A, L = A + z * share * L, L * (1 + n)
    return A ** (1 / 3) * (1 - share)
def test_same_base():
    assert income(share=.5, T=0) < .53 * income(T=0) and income(share=.5, T=50) < income(T=50)
    d, _ = drawn(pm.ideas().compare(pm.saving(k=1)).plot(), {"share": .5})
    ideas_ = [t for t in d if len(t.get("x") or []) == 151 and t.get("yaxis", "y") == "y" and (t["y"][-1] > 210)]
    old = next(t for t in ideas_ if t["line"].get("dash")); new = next(t for t in ideas_ if not t["line"].get("dash"))
    assert new["y"][0] < old["y"][0] and new["y"][50] < old["y"][50], (new["y"][:2], old["y"][:2])
