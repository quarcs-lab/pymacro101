# level 1 | Chapter 13 | pm.debt() | plot("path"), plot("starts"), plot("lenders"), and pm.learn.debt
import sys; None
from economics_harness import *
def test_the_rest_is_approached_and_not_reached():
    g = pm.debt().plot("path"); end = python_values(g, [{}], 60)[0][60]["debt"]
    assert abs(end - 1) > 0.25
    for graph in (g, pm.debt().plot("starts"), pm.debt(i=0.02).plot("starts")): assert "and rests there" not in text(graph)
    assert "rests there" not in text(pm.debt().plot("lenders"), {"g": 0.076})
    assert "comes closer and closer to a rest, 100 percent of output" in text(pm.debt().plot("path"))
