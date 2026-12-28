# level 3 | Chapter 9 | pm.spending(country=...) | plot("path")
import sys; None; from economics_harness import *; import pymacro101 as pm
def test_no_promise_about_all_prices():
    assert 'without the effect of prices' not in pm.spending(country='Spain').plot()._picture.subtitle
