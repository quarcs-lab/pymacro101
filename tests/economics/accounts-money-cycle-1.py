# level 1 | Chapter 2 | pm.accounts(country="Bolivia") | plot("parts")
def test_accounts_money_cycle_1():
    import sys, re, warnings; warnings.filterwarnings('ignore'); None
    from economics_harness import pm, moved, drawn, steps, text, python_values, REPO
    T = lambda s: re.sub('<[^>]+>', '', str(s))
    t = T(pm.accounts(country="Bolivia").plot().text)
    assert "sells 4.8 percent less" not in t and "4.8 percent of GDP" in t
