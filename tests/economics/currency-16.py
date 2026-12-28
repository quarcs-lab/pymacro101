# level 2 | Chapter 15 | pm.currency() | plot("box")
import sys; None
from economics_harness import *
def plain(x): return re.sub(r"\s+", " ", re.sub("<.*?>", "", str(x)))
def test_no_empty_year_where_the_box_has_notes():
    g = pm.currency().plot("box")
    lay = drawn(g, {"box": 0.0})[1]; stock = [y["stock"] for y in python_values(g, [{"box": 0.0}], 20)[0]]
    for a in lay["annotations"]:
        year = re.search(r"empty in year (\d+)", plain(str(a.get("text")).replace("<br>", " ")))
        assert not year or stock[int(year[1])] <= 1e-9, (year[0], stock[int(year[1])])
