# level 2 | Chapter 2 | pm.accounts(country="Bolivia") | plot("parts") and plot("years")
def test_accounts_money_cycle_24():
    import sys, re, warnings; warnings.filterwarnings('ignore'); None
    from economics_harness import pm, moved, drawn, steps, text, python_values, REPO
    T = lambda s: re.sub('<[^>]+>', '', str(s))
    g = pm.accounts(country="Bolivia").plot(); t = T(g.text) + T(g._picture.source)
    assert "firms, families, and the government" in t or "what the government builds" in t
