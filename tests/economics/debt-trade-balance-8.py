# level 2 | Chapter 13 | pm.debt(country="Kenya") | plot("groups")
import sys; None
from economics_harness import *
def test_debt_of_poor_countries_did_not_double_since_2010():
    import json; from pathlib import Path
    d = pm.data("public debt").pivot(index="year", columns="country", values="debt"); d = d[[c for c in d if d[c].notna().sum() >= 10]]
    group = pm.data("interest bill").set_index("country").group; low = d[[c for c in d if group.get(c) == "low"]].median(axis=1)
    assert low.loc[2011:].max() < 2 * low.loc[2010]
    from economics_harness import lesson
    cells = json.loads(lesson("can-a-government-borrow-forever").read_text())["cells"]
    assert "Since then, the debt has more than doubled again" not in "".join("".join(c["source"]) for c in cells)
