# level 2 | Chapter 4 | pm.learn.saving() | plot("diagram") with y = A k
from economics_harness import *
import pymacro101.learn as learn
def test_an_island_that_loses_all_tools():
    g = learn.saving("A = 0.5\ns = 0.3\nd = 0.1\nk = 8\ny = A k\nΔk = s y - d k").plot("diagram")
    fast, slow = text(g, {"s": .1}), text(g, {"s": .19})
    assert "finds a resting point" not in fast, fast
    assert "finds no resting point" not in slow, slow
    assert "finds a resting point" in text(g, {"s": .2})
