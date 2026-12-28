# level 3 | Chapter 8 | pm.cycle() | words about the law of Okun
def test_accounts_money_cycle_34():
    import sys, re, warnings; warnings.filterwarnings('ignore'); None
    from economics_harness import pm, moved, drawn, steps, text, python_values, REPO
    T = lambda s: re.sub('<[^>]+>', '', str(s))
    from economics_harness import lesson
    s = lesson("money-trade-and-the-world").read_text() + (REPO / "tools/site_content.py").read_text()
    assert "1 percent less output means" not in s and "2 percent less output brings" not in s
