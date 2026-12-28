# level 2 | Chapter 10 | pm.policy(country=...) | plot("rule"), text of the website
import sys; None; from economics_harness import *; import pymacro101 as pm
def test_site_names_what_the_rule_knows():
    s = (REPO / 'tools/site_content.py').read_text()
    assert 'The rule knows only inflation and the gap' not in s
