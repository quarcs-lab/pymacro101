# level 2 | Chapter 2 | pm.accounts() | plot("parts") and plot("prices")
def test_accounts_money_cycle_25():
    import sys, re, warnings; warnings.filterwarnings('ignore'); None
    from economics_harness import pm, moved, drawn, steps, text, python_values, REPO
    T = lambda s: re.sub('<[^>]+>', '', str(s))
    g = pm.accounts().plot(); t = T(text(g, {"C": 0.0, "I": 0.0, "exports": 0.0, "imports": 144.0}))
    assert "−72" not in t or "cannot" in t
