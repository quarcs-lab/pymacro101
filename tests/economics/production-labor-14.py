# level 3 | Chapter 6 | pm.jobs() | plot("path") and tables
import sys; None
from economics_harness import *
def test_search_is_an_average():
    assert 'average' in str(pm.jobs().plot().text).lower()
