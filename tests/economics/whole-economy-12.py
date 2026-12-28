# level 2 | Chapter 16 | all models | compare()
import sys, re; None
from economics_harness import *
def test_two_islands_have_two_columns():
    assert pm.economy().compare(pm.economy(e=3)).data.shape[1] == 3  # meaning, first, second
