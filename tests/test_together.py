"""The game of the central bank, and two ways to grow in one graph."""

import pytest

import pymacro101 as pm
from pymacro101.models.together import TURNS, surprises


def test_the_same_number_brings_the_same_surprises():
    assert surprises(7) == surprises(7)
    assert surprises(7) == {
        "e": {"6": 4.0, "9": -2.0, "11": -2.0, "13": 3.0, "16": 4.0},
        "a": {"3": 4.0, "4": 4.0, "18": 3.0, "19": 3.0, "20": 3.0},
    }  # a class that plays game 7 next year gets the same years
    assert len({str(surprises(i)) for i in range(200)}) == 200
    for i in range(200):
        plan = surprises(i)
        years = {int(t) for kind in plan.values() for t in kind}
        assert min(years) >= 2 and max(years) <= TURNS
        assert not set(plan["e"]) & set(plan["a"])  # one kind of news at a time
        assert plan["e"] and plan["a"]
        assert len(years) < TURNS - 3  # some years are quiet


def test_a_demand_shock_can_be_cancelled_and_a_price_shock_cannot():
    island = pm.economy(surprises=7)
    plan = surprises(7)
    rates = {t: 2 + plan["a"].get(str(t), 0) / 2 for t in range(1, TURNS + 1)}  # R = r + a / b
    table = island.simulate(R=rates).table
    assert table["your x"].abs().max() < 1e-9
    moved = table["your π"].diff().fillna(0)
    assert moved.tolist() == pytest.approx([plan["e"].get(str(t), 0) for t in range(TURNS + 1)])


def test_a_player_who_follows_the_rule_gets_the_same_economy():
    island = pm.economy(surprises=3)
    rule = island.simulate(years=TURNS).table
    rates = [2 + 0.5 * (rule.loc[t, "π"] - 2) for t in range(1, TURNS + 1)]
    result = island.simulate(R=rates)
    assert result.table["your π"].tolist() == pytest.approx(rule["π"].tolist())
    assert result.table["rule x"].tolist() == pytest.approx(rule["x"].tolist())
    assert "equally well" in result.plot().text


def test_the_last_rate_stays():
    table = pm.economy(surprises=7).simulate(R=[2, 5]).table
    assert table["your R"].tolist() == [2, 2] + [5] * 19


def test_both_forms_play_the_same_game():
    typed = pm.learn.economy(
        """
        A = 2, s = 0.2, d = 0.1, k = 8
        b = 2, m = 1/2, v = 1/2, target = 2, past π = 2, a = 0, e = 0
        potential y = A k^(1/3)
        x = a - b m (π - target)
        π = past π + v x + e
        y = potential y × (1 + x / 100)
        Δk = s y - d k
        """,
        surprises=7,
    )
    mine, fast = (m.simulate(R=[2, 2, 3]).table for m in (typed, pm.economy(surprises=7)))
    assert mine.to_numpy() == pytest.approx(fast.to_numpy())
    assert typed.plot("game").text == pm.economy(surprises=7).plot("game").text


def test_the_game_hides_the_future():
    graph = pm.economy(surprises=7).plot("game")
    assert "News of year 1" in graph.text and "News of year 2" not in graph.text
    assert all(len(t.y) == 1 for t in graph.figure.data if len(t.x) == TURNS + 1)


@pytest.mark.parametrize(
    ("run", "words"),
    [
        (lambda: pm.economy(surprises=7, e=3), "bring their own shocks"),
        (lambda: pm.economy(surprises=1.5), "whole number"),
        (lambda: pm.economy(surprises=7).simulate(R=3), "square brackets"),
        (lambda: pm.economy(surprises=7).simulate(R=[2] * 21), "20 years"),
        (lambda: pm.economy(surprises=7).simulate(R=[2], e={1: 2}), "own surprises"),
        (lambda: pm.economy(surprises=7).python(), "without surprises"),
        (lambda: pm.learn.economy("x = a - (π - 2) \n π = past π + x \n past π = 2, a = 0").plot("game"), "needs the number e"),
    ],
)  # fmt: skip
def test_mistakes_get_a_hint(run, words):
    with pytest.raises(ValueError, match=words):
        run()


def test_a_strong_answer_has_a_price():
    calm = pm.economy(surprises=7)
    assert "inflation from its target falls" in calm.change(m=2).plot().text


def test_growth_that_fades_and_growth_that_goes_on():
    result = pm.ideas().compare(pm.saving(k=1))
    end = result.table.loc[150]
    assert end["growth, saving"] == pytest.approx(0, abs=0.001)
    assert end["growth, ideas"] == pytest.approx(100 * (1.01 ** (1 / 3) - 1), abs=0.001)
    assert end["income, saving"] == pytest.approx(200, abs=0.1)
    assert pm.saving(k=1).compare(pm.ideas()).table.equals(result.table)
    typed = pm.learn.saving("A = 2, s = 0.2, d = 0.1, k = 1 \n y = A k^(1/3) \n Δk = s y - d k")
    assert pm.ideas().compare(typed).table.to_numpy() == pytest.approx(result.table.to_numpy(), nan_ok=True)
    assert "goes on" in result.plot().title


def test_the_price_of_a_computer():
    text = "apples per worker = 4, computers per worker = 1 \n price of a computer = apples per worker / computers per worker"
    worker = pm.learn.trade(text)
    assert worker["price of a computer"] == pm.trade()["price here"] == 4
    assert worker.check().good
    assert not pm.learn.trade(text.replace("/", "×")).check().good
    assert "prediction is right" in worker.predict(computers_per_worker=2, price_of_a_computer=2).text
    assert (
        "makes computers and buys apples"
        in pm.learn.trade(text + " \n world price = 3").change(world_price=5).plot().text
    )


def test_a_free_model_finds_a_first_graph():
    assert "y" in pm.learn.model("a = 2 \n y = 3 a").plot().title
