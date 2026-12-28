# level 3 | Chapter 10 | pm.policy(country=...) | plot("path") and plot("rule")
import sys; None; from economics_harness import *; import pymacro101 as pm
def test_falling_prices_fall():
    g = pm.policy(country='Japan').plot()
    assert 'rose by −' not in text(g, {}, 2009 - g._picture.clock['zero'])
