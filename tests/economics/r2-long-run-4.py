# level 2 | Chapter 4 | pm.saving() | plot("diagram"), step "Shift of the new tools line"
from economics_harness import *
from economics_harness import moved
def test_island_is_on_the_new_line():
    g = pm.saving().plot("diagram")
    for now, gain in (({"s": .3}, 1.2), ({"A": 3.0}, 1.2), ({"s": .1}, .4)):
        w = next(w for w in moved(g, now)._walk() if w["name"] == "Shift of the new tools line")
        dots = [t["y"][0] for t in w["scene"].resolve(w["step"]["add"]) if len(t["x"]) == 1]
        assert dots and abs(dots[-1] - gain) < 1e-6, f"{now}: the island now is at {dots}, new tools are {gain}"
