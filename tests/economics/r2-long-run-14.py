# level 3 | Chapter 6 | pm.jobs() | plot(x="f", y="search")
from economics_harness import *
def test_search_sentence():
    t = steps(pm.jobs().plot(x="f", y="search"), {"f": .3})
    assert not any("finds a job search" in s["text"] for s in t), t[0]["text"]
