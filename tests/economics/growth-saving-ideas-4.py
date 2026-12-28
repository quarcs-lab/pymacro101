# level 1 | Chapter 5 | pm.ideas().compare(pm.saving(k=1)) | compare: income and growth
import sys; None
import re
from economics_harness import *
T = lambda x: re.sub("<[^>]+>", "", str(x))
def income(share=.05, z=.5, n=.02, T=100, L=100, A=125.0):
    for _ in range(T): A, L = A + z * share * L, L * (1 + n)
    return A ** (1 / 3) * (1 - share)
def test_compare_note():
    late = lambda **k: income(T=1001, **k) / income(T=1000, **k) - 1
    assert abs(late(share=.1) - late()) < 1e-7 and abs(late(z=1) - late()) < 1e-7      # the same growth in the very long run
    g = pm.ideas().compare(pm.saving(k=1)).plot()
    for now in ({"share": .1}, {"z": 1.0}): assert "different also after a very long time" not in text(g, now), text(g, now)
    assert "does not grow at all" in text(g, {"z": 0.0}) and "for ever" not in text(g, {"z": 0.0, "n": .03})
    assert "for ever" in text(g, {"n": .03})
