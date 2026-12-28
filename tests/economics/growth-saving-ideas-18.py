# level 3 | Chapter 4 | pm.saving() | text of the lesson
import sys; None
import re
from economics_harness import *
T = lambda x: re.sub("<[^>]+>", "", str(x))
import json, pathlib
def cells(name):
    from economics_harness import lesson
    return ["".join(c["source"]) for c in json.loads(lesson(name.removesuffix(".ipynb")).read_text())["cells"]]
def test_country_claim():
    assert not any("A country does not grow fast because it is poor. It grows fast because" in c for c in cells("try-the-model-of-saving.ipynb"))
