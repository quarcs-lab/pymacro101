# level 3 | Chapter 16 | pm.economy() | plot("path"), sliders s and A
import sys, re; None
from economics_harness import *
def test_at_most_is_not_said_in_the_last_year():
    g = pm.economy().plot(); assert not re.search(r'at most [\d.]+ percent (below|above) its old path \(year 40\)', text(g, {'s': 0.05}))
