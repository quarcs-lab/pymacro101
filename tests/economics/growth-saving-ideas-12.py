# level 2 | Chapter 5 | pm.ideas().compare(pm.saving(k=1)) | compare: income
import sys; None
import re
from economics_harness import *
T = lambda x: re.sub("<[^>]+>", "", str(x))
import json, pathlib
def cells(name):
    from economics_harness import lesson
    return ["".join(c["source"]) for c in json.loads(lesson(name.removesuffix(".ipynb")).read_text())["cells"]]
def income(share=.05, z=.5, n=.02, T=100, L=100, A=125.0):
    for _ in range(T): A, L = A + z * share * L, L * (1 + n)
    return A ** (1 / 3) * (1 - share)
def test_ahead():
    k = 1.0
    for _ in range(20): k += .4 * k ** (1 / 3) - .1 * k
    assert 2 * k ** (1 / 3) < income(T=20)          # the island that saves is not ahead
    assert not any("which island is ahead after 20 years" in c for c in cells("move-an-economy.ipynb"))
