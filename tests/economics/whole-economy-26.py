# level 3 | Chapter 16 | pm.economy(...).compare(...) | plot()
import sys, re; None
from economics_harness import *
def test_two_islands_have_no_old_path():
    assert 'its old path' not in pm.economy(name='Mainland', s=0.3).compare(pm.economy(name='Islandia')).plot().text
