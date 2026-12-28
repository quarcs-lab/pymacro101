# level 3 | Chapter 16 | pm.economy() | plot("world")
import sys, re; None
from economics_harness import *
def test_the_middle_is_not_one_country():
    assert 'in the country in the middle' not in pm.economy().plot('world').text
