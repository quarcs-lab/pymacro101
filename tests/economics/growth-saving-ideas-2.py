# level 1 | Chapter 5 | pm.ideas() | plot("share")
import sys; None
import re
from economics_harness import *
T = lambda x: re.sub("<[^>]+>", "", str(x))
def income(share=.05, z=.5, n=.02, T=100, L=100, A=125.0):
    for _ in range(T): A, L = A + z * share * L, L * (1 + n)
    return A ** (1 / 3) * (1 - share)
def test_share_start():
    assert income(T=100) > 1.9 * 4.75
    g = pm.ideas().plot("share"); first = T(steps(g, {"share": .1})[0]["text"])
    assert "it would be 4.75 after a long time" not in first, first
def test_share_notebook():
    import pathlib
    from economics_harness import lesson
    cells = lesson("try-the-model-of-ideas").read_text()
    assert "The blue point is income after a long time with this share" not in cells
