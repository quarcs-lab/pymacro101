# level 3 | Chapter 16 | pm.economy(), pm.learn.economy() | steps of plot(x=..., y=...)
import sys, re; None
from economics_harness import *
def test_a_name_is_said_once():
    assert 'new tools of this year new tools' not in pm.economy().plot(x='s', y='new tools').steps[0]['text']
