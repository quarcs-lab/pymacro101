# level 3 | Chapter 8 | good-and-bad-years | extra part in plain Python
def test_accounts_money_cycle_35():
    import sys, re, warnings; warnings.filterwarnings('ignore'); None
    from economics_harness import pm, moved, drawn, steps, text, python_values, REPO
    T = lambda s: re.sub('<[^>]+>', '', str(s))
    import json
    from economics_harness import lesson
    cells = json.loads(lesson("good-and-bad-years").read_text())["cells"]; s = "".join(cells[47]["source"])
    assert "past years" in s or "look too good" in s
