# level 3 | Chapter 3 | pm.learn.production() | plot("markets"), plot("shares")
from economics_harness import *
import pymacro101.learn as learn
def test_typed_markets():
    row = "A = 2\nK = 800\nL = 100\nY = {}\nr = {}\nw = {}\nk = K / L\ny = Y / L"
    t = text(learn.production(row.format("A K^(1/2) L^(1/2)", "1/3 Y / K", "2/3 Y / L")).plot("markets"))
    assert "not the extra output" in t, t
    g = learn.production(row.format("A (K + L)", "A", "A")).plot("markets")
    told = text(g, {"K": 1600.0}) + " ".join(s["text"] for s in steps(g, {"K": 1600.0}))
    assert "earns less" not in told and "adds less than the one before" not in told, told
