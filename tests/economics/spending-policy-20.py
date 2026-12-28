# level 3 | Chapter 10 | pm.policy(country=...) | plot("rule")
import sys; None; from economics_harness import *; import pymacro101 as pm
def test_rule_below_zero_has_a_word():
    g = pm.policy(country='Japan').plot('rule'); said = text(g, {}, 2010 - g._picture.clock['zero'])
    assert 'asks for a rate of −' in said and 'below zero' in said, said
