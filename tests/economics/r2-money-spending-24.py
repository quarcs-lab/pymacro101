# level 3 | Chapter 7 | pm.money(country="Bolivia") | plot("path"), as it opens
def test_length_of_the_story_of_Bolivia():
    from economics_harness import pm
    assert len(pm.money(country="Bolivia").plot().text.split()) <= 70
