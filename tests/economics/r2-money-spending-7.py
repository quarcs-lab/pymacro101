# level 2 | Chapter 7 | pm.budget() | plot("inflation")
def test_new_coins_and_falling_prices_need_a_reason():
    from economics_harness import pm, text
    g = pm.budget().plot()
    assert "coins are new, and prices fall" not in text(g, {"ΔB": 4.4})
    assert "There are fewer coins, and prices stand still" not in text(g, {"ΔB": 5.4, "output growth": -1.6})
