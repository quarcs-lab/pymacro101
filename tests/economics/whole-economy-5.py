# level 1 | Chapter 16 | pm.economy() | plot("crisis")
import sys, re; None
from economics_harness import *
def test_cause_of_the_crisis_is_over_when_the_words_say_so():
    g = pm.economy().plot('crisis')
    for now in ({'help': 6.0}, {'premium': 6.0, 'years of a': 5.0, 'help': 3.0}, {'help': 4.0}):
        last = python_values(g, [now], 5)[0][5]
        assert not ('without its cause' in text(g, now) and (last['careful'] or last['fear'])), text(g, now)
