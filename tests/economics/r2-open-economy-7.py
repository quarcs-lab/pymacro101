# level 2 | Chapter 13 | pm.debt() | plot("budget")
from economics_harness import *
def test_a_saver_does_not_borrow():
    t = text(pm.debt(debt=-0.2).plot("budget"))
    assert "has savings of 138.6" in t
    assert "has to borrow" not in t and "−5.6 units for the interest on old debt" not in t
    bars = [b for b in drawn(pm.debt(debt=-0.2).plot("budget"))[0] if b.get("type") == "bar" and b.get("hovertemplate")]
    assert min(b["y"][0] for b in bars) >= 0
    out, back = (sum(b["y"][0] for b in bars if b["x"] == [x] and "units<extra>" in b["hovertemplate"]) for x in (0, 1))
    assert abs(out - back) < 1e-9 and abs(out - 126) < 1e-9
    assert "borrows" in text(pm.debt(debt=-0.02).plot("budget"), {"G": 180.0})
