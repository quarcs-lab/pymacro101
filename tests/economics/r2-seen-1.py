# level 2 | Chapter 4 | pm.saving() | .change("y = A k^(1/2)"), the resting point of the old equation
from economics_harness import *
def test_an_old_rest_gets_a_warning():
    for more in ({"s": 0.3}, {}):
        g = pm.saving().change("y = A k^(1/2)", **more)
        for said in (text(g.plot()), text(g.plot("path")), g.table().text):
            assert said.count("tools do not rest at this k*") == 1, said
    both = pm.saving().change("y = A k^(1/2)", "k* = (s A / d)^2", "y* = A × (k*)^(1/2)", s=0.3)
    for calm in (both, pm.saving(), pm.saving(k=1).change(s=0.3), pm.saving(A=0.1), pm.saving(d=0.9)):
        assert "do not rest at this" not in text(calm.plot()) + calm.table().text
def test_savings_and_no_expected_inflation():
    s = steps(pm.debt(debt=-0.2, i=0.08).plot(), {"deficit": -0.01})
    assert not any("surplus of the government and the growth" in i["text"] for i in s), s
    assert "Then let people expect no inflation" not in text(pm.policy(inflation=0).plot("room"))
    assert "60 percent instead of 60" not in text(pm.policy(a=-3).plot("parts"), {"a": 0.0})
