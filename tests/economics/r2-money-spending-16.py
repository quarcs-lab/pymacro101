# level 3 | Chapter 7 | pm.money(country=...) | plot("path")
def test_prices_that_fell_did_not_rise_less():
    from economics_harness import pm, text
    t = text(pm.money(country="Armenia").plot(), {}, 20)
    assert "In 2000" in t and "prices fell by 0.8 percent" in t
    assert "Prices rose less than this" not in t
