# level 3 | Chapter 12 | pm.shocks() | plot(), what the lines did, with m below zero
from economics_harness import *
def test_runaway_panel():
    g = moved(pm.shocks(m=-0.2).plot(), {"e": 1.9}, 1)
    said = [i["text"] for i in g._scene.resolve(g._picture.moves) if i["name"] == "Supply"][0]
    assert "does not move" not in said, said
