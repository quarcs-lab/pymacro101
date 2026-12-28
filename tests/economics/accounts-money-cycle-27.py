# level 3 | Chapter 2 | pm.accounts(country="Yemen") | plot("parts") and plot("years")
def test_accounts_money_cycle_27():
    import sys, re, warnings; warnings.filterwarnings('ignore'); None
    from economics_harness import pm, moved, drawn, steps, text, python_values, REPO
    T = lambda s: re.sub('<[^>]+>', '', str(s))
    g = pm.accounts(country="Yemen").plot(); t = T(g.text)
    assert "buy 123.4 percent of GDP" not in t
