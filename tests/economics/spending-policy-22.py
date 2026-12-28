# level 3 | Chapter 9 | pm.spending() | plot("saving") and plot("world"), text of the website
import sys; None; from economics_harness import *; import pymacro101 as pm
def test_site_words_for_saving():
    s = (REPO / 'tools/site_content.py').read_text()
    assert 'At rest, what people save' not in s and 'One year in 80 countries' not in s
