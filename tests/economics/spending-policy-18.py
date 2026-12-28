# level 3 | Chapter 9 | pm.spending(first=..., share=...) | plot("rounds"), message for a wrong number
import sys; None; from economics_harness import *; import pymacro101 as pm
def test_message_about_the_sum():
    try: pm.spending(first=-1, share=1).plot()
    except ValueError as x: assert 'rounds never end' not in str(x), x
