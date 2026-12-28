# level 2 | Chapter 16 | pm.economy() | plot("world")
import sys, re; None
from economics_harness import *
def test_crises_are_not_countries():
    assert not re.search(r'of the \d+ countries', pm.economy().plot('world').text)
