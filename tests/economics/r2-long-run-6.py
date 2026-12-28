# level 2 | Chapter 4 | pm.saving() | plot(x="k", y="y*")
from economics_harness import *
def test_k_never_changes_the_rest():
    t = text(pm.saving().plot(x="k", y="y*"), {"k": 12.0})
    assert "works only through the next years" not in t, t
    assert "works only through the next years" in text(pm.saving().plot(x="s", y="y"), {"s": .3})
