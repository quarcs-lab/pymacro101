# level 3 | Chapter 4 | pm.saving(), pm.jobs() | plot("diagram"), steps Year 1 and Month 1
from economics_harness import *
def test_year_one_moves():
    for now in ({"s": .21}, {"A": 2.1}, {"A": 1.9}):
        t = next(s["text"] for s in steps(pm.saving().plot("diagram"), now) if s["name"].startswith("Year 1"))
        assert "stays at" not in t, t
    for now in ({"s": .0025}, {"f": .02}):
        t = next(s["text"] for s in steps(pm.jobs(u=10).plot("diagram"), now) if s["name"].startswith("Month 1"))
        assert "stays at" not in t, t
