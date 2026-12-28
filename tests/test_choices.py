"""The points of the economic review that were a choice and not an error: one test for each sentence or number."""

import pytest
from economics_harness import moved, pm, steps, text


def source(graph) -> str:
    return graph._scene.resolve(graph._picture.source)


def below(graph) -> str:
    return graph._scene.resolve(graph._picture.subtitle)


def test_a_storm_happens_at_once():
    graph = pm.saving().plot()
    step = next(s for s in steps(graph, {"k": 4.0}) if s["name"] == "Another number of tools")
    assert "at once" in step["text"] and "no year has passed" in step["text"]
    rounds = graph._picture.steps["rounds"]
    one = next(step["add"] for r in rounds for step in r["steps"] if step["name"] == "Another number of tools")
    assert one and not [t for t in one if t.get("mode") == "lines+markers"]  # no arrow, only the old and the new point


@pytest.mark.parametrize("n", [1, 2, 3, 4])
@pytest.mark.parametrize("delay", [0, 1, 2, 3])
def test_late_help_after_a_long_shock(n, delay):
    now = {"years of a": float(n), "delay": float(delay)}
    graph = moved(pm.policy(a=-2).plot("late"), now, 0)
    gaps = next(t for t in graph.figure.data if t.name is None and t.mode == "lines+markers").y
    own = [(-2 if 1 <= t <= n else 0) + (2 if 1 + delay <= t <= n + delay else 0) for t in range(8)]
    assert list(gaps) == pytest.approx(own)
    said = text(pm.policy(a=-2).plot("late"), now)
    assert f"all gaps together are {sum(map(abs, own))} percent, and {2 * n} percent without any help" in said


def test_a_gift_starts_with_interest_above_growth():
    graph = pm.debt().plot("gift")
    assert "7.42 units" in graph.text and "could also wait" not in graph.text
    late = text(graph, {"years": 30.0})
    assert f"{7 * 1.06**30:.1f} units" in late and "the tax is 1.33 percent" in late and "could also wait" not in late
    assert "With i = g" in text(graph, {"i": 0.05}) and "same part of output" in text(graph, {"i": 0.05})
    assert "wait forever" in text(graph, {"i": 0.04}) and "7.21 units" in pm.debt(i=0.03).plot("gift").text
    assert pm.debt()["i"] == 0.04 and pm.debt()["g"] == 0.05  # the other graphs keep their numbers


def test_a_gift_keeps_the_rates_that_a_student_typed():
    def rates(model):
        now = model.plot("gift")._state.now
        return now["i"], now["g"]

    learn = pm.learn.debt("debt = 0.5, deficit = 0.01, i = 0.04, g = 0.05 \n Δdebt = (i − g) debt + deficit")
    typed = [pm.debt(i=0.04), pm.debt(g=0.05), pm.debt().change(i=0.04), pm.debt().change("g = 0.05"), learn]
    assert [rates(m) for m in typed] == [(0.04, 0.05)] * 5
    assert rates(pm.debt(i=0.03)) == (0.03, 0.05) and rates(pm.debt(i=0.04).change(debt=1)) == (0.04, 0.05)
    assert [rates(m) for m in (pm.debt(), pm.debt(debt=1), pm.debt().change(debt=1))] == [(0.06, 0.05)] * 3
    with pytest.raises(ValueError, match="its own numbers"):
        pm.debt(country="Japan", i=0.04)


def test_notes_below_the_graphs():
    assert "all rounds into one year" in source(pm.spending(first=-1, share=0.5).plot("rounds"))
    assert "does not look at output" in source(pm.policy(country="United States").plot("rule"))
    assert "all of the debt gets the new rate at once" in source(pm.debt().plot("lenders"))
    assert "leaves g as it is" in source(pm.debt().plot())
    assert "buy more of what became cheaper" in source(pm.trade(p=3).plot("winners"))
    assert "move e up" in source(pm.currency(fixed=False).plot("bill"))
    assert "this is how exports fall" in source(pm.balance().plot("tariff"))
    assert "keeps the output gap as it is" in source(pm.economy(surprises=7).plot("plans"))
    assert "builders look only at the interest rate" in source(pm.economy(e=3).plot("path"))
    for graph in (pm.inflation(start=8).plot("plans"), pm.shocks(e=3).plot("banks")):
        assert "eople expect the inflation of last year, and v never changes" in below(graph)
    assert "never changes" not in below(pm.shocks(e=3).plot("trust"))


def test_each_graph_of_the_whole_economy_names_its_central_bank():
    for name in ("path", "prices", "map"):
        assert "R = " in below(pm.economy(e=3).plot(name)), name
    assert "wants a gap of 0" in below(pm.economy().plot("crisis"))


def test_words_of_the_choices():
    graph = pm.economy().plot("crisis")
    assert "rare in real countries" in text(graph, {"premium": 6.0}) and "rare in real countries" not in text(graph)
    assert "no lower limit" in pm.economy(surprises=7).plot("game").text
    assert "Islandia would win the most" in pm.trade().plot().text
    assert "but also none against it" in text(pm.trade(p=3).plot(), {"p": 2.0})
    assert "loses about 5 percent" in pm.currency(fixed=False).change(foreign=5).plot().text
    assert any("lower trend" in s["text"] for s in steps(pm.cycle().plot("path"), {"u*": 9.0}))
    assert "also pensions" in pm.budget().meaning["G"] and "0.04 is 4 percent" in pm.debt().meaning["i"]


def test_help_texts():
    for call, words in (
        (pm.production, "everything that tools do not explain"),
        (pm.saving, "number of people stays the same"),
        (pm.saving, "the most to consume at rest"),
        (pm.cycle, "Hodrick-Prescott"),
        (pm.trade, "does not come from what people want to buy"),
        (pm.currency, "change trade too"),
        (pm.economy, "which is close to Y = A K^(1/3)"),
    ):
        assert words in " ".join(call.__doc__.split()), words
