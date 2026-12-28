# level 3 | Chapter 15 | pm.currency(country=...) | plot("prices")
import sys; None
from economics_harness import *
def plain(x): return re.sub(r"\s+", " ", re.sub("<.*?>", "", str(x)))
def test_the_notebook_does_not_say_must():
    from economics_harness import lesson
    cells = json.loads(lesson("what-is-a-coin-worth").read_text())["cells"]
    assert not any("savers must have moved them" in "".join(c["source"]) for c in cells)
