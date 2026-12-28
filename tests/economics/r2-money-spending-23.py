# level 3 | Chapter 10 | pm.policy() | plot("room"), step by step, slider expected π
def test_length_of_the_step_of_the_room():
    from economics_harness import pm, steps
    g = pm.policy(a=-10).plot("room")
    found = [s["text"] for s in steps(g, {"expected π": 0.0}) if "expected π goes from" in s["text"]]
    assert found and max(len(t.split()) for t in found) <= 62
