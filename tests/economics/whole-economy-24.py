# level 3 | Chapter 16 | pm.economy() | plot("crisis")
import sys, re; None
from economics_harness import *
def test_help_ends_the_fear():
    assert 'only when the fear is over' not in pm.economy().plot('crisis').text
