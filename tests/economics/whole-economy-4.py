# level 1 | Chapter 16 | pm.economy() | plot("banks")
import sys, re; None
from economics_harness import *
def test_share_of_own_money():
    assert 'percent of their own money into' not in pm.economy().plot('banks').text
