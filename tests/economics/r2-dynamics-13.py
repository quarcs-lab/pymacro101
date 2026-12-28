# level 3 | Chapter 16 | pm.economy() | plot(), story
from economics_harness import *
def test_short_story():
    n = len(re.sub("<[^>]+>", "", text(pm.economy(e=3).plot())).split())
    assert n <= 65, n
