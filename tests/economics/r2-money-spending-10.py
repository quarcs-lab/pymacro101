# level 3 | Chapter 8 | pm.cycle() | plot(x="x", y="Y"), slider g
def test_story_and_steps_agree_about_the_slope():
    from economics_harness import pm, steps, text
    g = pm.cycle().plot(x="x", y="Y")
    story, told = text(g, {"g": 5.0}), " ".join(s["text"] for s in steps(g, {"g": 5.0}))
    assert "its slope stays almost the same" in story and "becomes steeper" not in told
    story, told = text(g, {"potential Y": 900.0}), " ".join(s["text"] for s in steps(g, {"potential Y": 900.0}))
    assert "becomes steeper" in story and "becomes steeper" in told
