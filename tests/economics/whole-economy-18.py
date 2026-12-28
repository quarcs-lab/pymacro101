# level 2 | Chapter 16 | pm.economy() | plot("path"), slider s
import sys, re; None
from economics_harness import *
def test_new_tools_help_only_next_year():
    assert abs(pm.economy().change(s=0.3).simulate(years=1).data['Y'][1] - 721) < 0.1
