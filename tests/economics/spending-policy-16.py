# level 3 | Chapter 10 | pm.policy(premium=...) | plot("curves")
import sys; None; from economics_harness import *; import pymacro101 as pm
def test_people_pay_the_premium():
    said = pm.policy(premium=3).plot().text
    assert re.search(r'\b5 percent', said), said
    assert 'no longer reaches the builder' not in (REPO / 'tools/site_content.py').read_text()
