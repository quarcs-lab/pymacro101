"""Real data: the numbers behind the graphs of real countries, and what these graphs say."""

import re

import numpy as np
import pandas as pd
import pytest

import pymacro101 as pm
from pymacro101._data import average_growth, full_years
from pymacro101._table import _round
from pymacro101._words import stored
from pymacro101.models.countries import BENDS, _buying, _cycles, trend_of


def test_every_table_loads_and_names_its_source():
    for name in pm.data().index:
        table = pm.data(name)
        assert len(table) > 70
        assert "CC BY 4.0" in table.attrs["source"]
    changed = pm.data("money")
    changed["inflation"] = 0
    assert pm.data("money").inflation.abs().sum() > 0  # a student cannot break the data


def test_the_parts_of_gdp_add_up():
    for name in ("Japan", "Bolivia", "KEN", "uk"):
        m = pm.accounts(country=name)
        assert pytest.approx(100, abs=0.6) == m.Y
        assert pytest.approx(m.exports - m.imports) == m.NX
    japan = pm.accounts(country="Japan", year=2023)
    assert (japan.C, japan.G) == (53.6, 20.1)
    assert "In 2023, people in Japan spend as much as 53.6 percent of GDP" in japan.plot().text
    assert japan.change(I=30).Y > japan.Y


@pytest.mark.parametrize(
    ("run", "words"),
    [
        (lambda: pm.accounts(country="Boliva"), "Did you mean 'Bolivia'"),
        (lambda: pm.accounts(country="Japan", year=1950), "Its last year is 2024"),
        (lambda: pm.accounts(country="Japan", C=3), "come from the data"),
        (lambda: pm.accounts(country="Venezuela"), "do not add up"),
        (lambda: pm.money().plot("world", country="India"), "leaves it out"),
        (lambda: pm.money().plot(country="Bolivia"), "Only a graph of the world"),
        (lambda: pm.cycle(country="Japan").predict(bend=3), "only the trend can change"),
        (lambda: pm.cycle(country="Japan", x=3), "come alone"),
        (lambda: pm.cycle(output=[1, 2]), "at least five years"),
        (lambda: pm.growth(country="Jpan"), "Did you mean 'Japan'"),
        (lambda: pm.growth(country="Japan", other="Japan"), "Both countries are Japan"),
        (lambda: pm.growth(other="Japan"), "come alone"),
        (lambda: pm.growth(since=1950), "needs a real country"),
        (lambda: pm.growth(country="Japan", since=2020), "from 1870 to 2012"),
        (lambda: pm.growth(country="Japan", other="Bolivia", since=1870), "so write since=1890"),
        (lambda: pm.growth(country="Japan", names=["a", "b"]), "come alone"),
        (lambda: pm.inflation(country="Egpt"), "Did you mean 'Egypt'"),
        (lambda: pm.inflation(country="Egypt", x=2), "come alone"),
        (lambda: pm.inflation(country="Egypt", since=1960), "from 1980 to 2014"),
        (lambda: pm.inflation(country="Nepal"), "Choose another country"),
        (lambda: pm.inflation(country="Venezuela"), "complete with since=2008"),
        (lambda: pm.inflation(country="Egypt").simulate(years=3), "only the steady inflation can change"),
        (lambda: pm.cycle().plot("world", country="Malta"), "less than one million people"),
        (lambda: pm.growth(country="Japan", first=3), "come alone"),
        (lambda: pm.growth(country="Japan").simulate(growth=[1, 2]), "only the steady growth can change"),
        (lambda: pm.growth(country="Japan").change(me=3), "Only the steady growth"),
        (lambda: pm.saving().plot("world", country="Ukraine"), "leaves it out"),
        (lambda: pm.data("mony"), "Did you mean 'money'"),
    ],
)
def test_mistakes_get_a_hint(run, words):
    with pytest.raises(ValueError, match=words):
        run()


def test_the_trend_bends_more_and_more():
    output = pm.data("output").query("country == 'Japan'").output.to_numpy()
    sizes = [np.abs(output / trend_of(output, b) - 1).mean() for b in BENDS]
    assert sizes == sorted(sizes, reverse=True)
    steady = 100 * 1.03 ** np.arange(30)
    for b in BENDS:
        assert trend_of(steady, b) == pytest.approx(steady)  # steady growth has no good and no bad years


def test_the_cycle_of_a_country_and_of_a_student():
    japan = pm.cycle(country="Japan")
    assert japan.data.gap.idxmin() == "2009"
    assert "The worst year is 2009" in japan.plot().text
    assert "falls" in japan.change(bend=5).plot().text
    own = pd.Series([10, 11, 12, 11, 13, 14], index=range(2001, 2007))
    assert list(pm.cycle(output=own, name="My town").data.index) == [str(y) for y in range(2001, 2007)]


def test_an_average_is_a_steady_rate():
    rates = pd.DataFrame({"a": [100.0, 0.0], "b": [5.0, 5.0]})
    assert average_growth(rates, 2)["a"] == pytest.approx(100 * (2**0.5 - 1))
    assert average_growth(rates, 1)["b"] == pytest.approx(5)


def test_the_link_between_money_and_prices_is_stronger_over_many_years():
    """The notebook says so, and this is the evidence."""
    money, prices = full_years("money", ("money_growth", "inflation"), 1994, 2023)
    assert money.shape == (30, 90)
    rank = [average_growth(money, n).corr(average_growth(prices, n), method="spearman") for n in (1, 5, 30)]
    assert rank == pytest.approx([0.45, 0.70, 0.88], abs=0.01)
    assert "6.1 points away" in pm.money().plot("world").text


def test_the_dollar_follows_the_difference_of_inflation():
    text = pm.currency().plot("world", country="Mexico").text
    assert "Mexico: inflation was" in text
    assert "5.6 points away" in text


def test_a_change_without_a_slider_also_gets_its_finding():
    text = pm.money().change(M=684).plot().text
    assert "the price of one unit today rises from 2 to 4" in text
    assert "?" not in text
    assert "4 more baskets of fish" in pm.trade().change(n=1).plot().text
    assert "nominal GDP rises from 400 to 800" in pm.accounts().change(P=2).plot().text


def test_a_table_over_the_years_keeps_the_main_results():
    table = pm.economy().simulate(years=3).data
    assert {"K", "Y", "potential Y", "x", "π"} <= set(table.columns)
    assert {"x", "π"} <= set(pm.shocks().simulate(years=3).data.columns)


def test_a_message_names_what_a_student_can_type():
    with pytest.raises(ValueError, match=r"foreign \(for foreign i\)"):
        pm.currency().change(forein=5)
    assert pm.currency().change(foreign_i=5).i == pm.currency().change(foreign=5).i


def test_a_part_of_a_model_has_a_graph():
    money = pm.learn.money("M = 100, V = 4, Y = 200 \n M V = P Y \n P = ?")
    assert money.predict("M = 200", "P = 4").text.startswith("Your prediction is right")


def test_in_a_single_year_the_link_between_money_and_prices_is_usually_weak():
    """The notebook says "usually", because a few years are different."""
    money, prices = full_years("money", ("money_growth", "inflation"), 1994, 2023)
    link = [money.loc[t].rank().corr(prices.loc[t].rank()) for t in money.index]
    assert np.median(link) < 0.4
    assert max(link) == pytest.approx(0.82, abs=0.01)
    assert min(link) == pytest.approx(0.20, abs=0.01)


def test_steady_growth_finds_the_average_of_a_country():
    income = pm.data("income").query("country == 'South Korea'").set_index("year").income
    assert (income[1870], income[2022]) == (1058, 53311)
    average = 100 * ((income[2022] / income[1870]) ** (1 / 152) - 1)
    assert average == pytest.approx(2.6, abs=0.05)
    korea = pm.growth(country="South Korea", other="Ghana")
    assert "South Korea" in repr(korea.change("growth = 3"))
    assert "You found it" in korea.change(growth=2.6).plot().text
    assert "too little" in korea.change(growth=1.5).plot().text
    assert "too much" in korea.change(growth=5).plot().text
    assert korea.data.loc["1955", "income"] < korea.data.loc["1955", "Ghana"]
    assert korea.data.loc["2022", "income"] > 9 * korea.data.loc["2022", "Ghana"]
    assert korea.change(growth=2.6).data["steady growth"].iloc[-1] == pytest.approx(1058 * 1.026**152)


def test_only_similar_countries_catch_up():
    """The notebook says so, and this is the evidence for every first year of the graph."""
    from pymacro101.models.countries import FOUNDERS

    every = pm.data("income").pivot(index="year", columns="country", values="income")
    income = every.loc[1960:, every.loc[[1960, 2022]].notna().all()]
    assert income.shape == (63, 149)
    assert full_years("income", ("income",), 1960, 2022)[0].shape == (63, 148)  # one country misses two years
    assert set(FOUNDERS) <= set(income.columns)
    for year in range(1960, 2003):
        growth = 100 * ((income.loc[2022] / income.loc[year]) ** (1 / (2022 - year)) - 1)
        first = np.log2(income.loc[year])
        growth, first = growth.dropna(), first.dropna()
        assert growth.between(-6, 9).all()  # every country stays in the picture
        assert np.polyfit(first[FOUNDERS], growth[FOUNDERS], 1)[0] < -0.4
        assert abs(np.polyfit(first, growth, 1)[0]) < 0.15
    assert income.min().min() > 2**8.9
    assert income.max().max() < 2**17.8


def test_savers_lost_most_in_egypt_and_nigeria():
    """The notebook about money says so, with the averages of the graph of the world."""
    d = pm.data("interest").query("year >= 2002")
    mean = d.groupby("country")[["deposit_rate", "inflation"]].mean()
    gap = (mean.inflation - mean.deposit_rate).loc[lambda x: x > 0]
    assert set(gap.index) == {"Bolivia", "Kenya", "Mexico", "Egypt", "Nigeria"}
    assert gap[["Bolivia", "Kenya", "Mexico"]].max() < 2.1
    assert (round(gap["Egypt"]), round(gap["Nigeria"])) == (4, 5)
    kept = d.assign(x=(1 + d.deposit_rate / 100) / (1 + d.inflation / 100)).groupby("country").x
    assert (kept.size()[gap.index] == 23).all()
    assert kept.prod()[["Egypt", "Nigeria"]].max() < 0.5
    assert 0.5 < kept.prod()["Mexico"] < 2 / 3


def test_a_first_year_for_real_countries():
    both = pm.growth(country="Japan", other="Bolivia", since=1950)
    assert list(both.data.iloc[0]) == [3950, 3950, 3885] and list(both.data.index)[::72] == ["1950", "2022"]
    assert both.plot().title == "Income in Japan and in Bolivia since 1950"
    assert "This is 12.5 times as much" in both.plot().text
    assert "You found it" in both.change(growth=3.6).plot().text
    assert "$5,492 in 1938" in pm.growth(country="Japan", since=1938).plot().text


def test_bad_years():
    graph = pm.cycle().plot("world", country="Bolivia")
    assert graph.title == "Bad years in Bolivia and in 127 countries"
    assert "output fell in 7 of 53 years" in graph.text and "it fell in 76 of 100 countries" in graph.text
    assert "fell in 0 of 53 years, so no bar is blue" in pm.cycle().plot("world", country="Egypt").text
    gray, blue = (np.array(t.y) for t in graph.figure.data)
    tall = dict(zip(graph.figure.data[0].x, gray + blue, strict=True))
    assert [round(tall[t]) for t in (1983, 2009, 2020, 2021)] == [35, 39, 76, 3] and min(tall.values()) > 0
    assert [int(x) for x, y in zip(graph.figure.data[1].x, blue, strict=True) if y] == [1980, *range(1982, 1987), 2020]


def test_the_price_of_a_basket():
    egypt = pm.inflation(country="Egypt", other="Japan")
    assert "cost 1,421 coins in 2024 in Egypt and 111 in Japan" in egypt.plot().text
    assert "You found it" in egypt.change(inflation=11.2).plot().text
    last = egypt._prices().loc[2024]
    names = ["France", "South Korea", "United States", "Bolivia", "India", "Kenya", "Türkiye"]
    assert [round(last[i]) for i in names] == [152, 185, 188, 276, 436, 743, 9952]
    assert (len(last), last.min() > 100) == (152, True)
    assert "in 2010 cost" in pm.inflation(country="Japan", since=2010).plot().text


EVERY = sorted({str(c) for t in ("penn", "world bank", "income", "dollars") for c in pm.data(t).country})
SENTENCE = re.compile(
    r"(There is no country '.*' in this table|This table has no numbers for |The library has the |The parts of GDP of |"
    r"This graph has 19 countries |The data have |Venezuela is left out)"
    r"|has no data for some of the years"
)


@pytest.mark.parametrize("name", ["accounts", "production", "growth", "jobs", "inflation", "money", "loan", "cycle"])
def test_every_country_opens_or_gets_a_clear_sentence(name):
    """Tajikistan once showed an error of the computer, because its only complete year is 2024."""
    opened = 0
    for country in EVERY:
        try:
            graph = getattr(pm, name)(country=country).plot()
        except ValueError as e:
            assert SENTENCE.search(str(e)), (country, str(e))
            assert str(e).endswith(".") and "Did you mean" not in str(e), (country, str(e))
        else:
            assert not re.search(r"\bnan\b|None", graph.text), (country, graph.text)
            opened += 1
    assert opened >= {"jobs": 5, "loan": 12}.get(name, 100)


@pytest.mark.parametrize(
    "name", ["accounts", "growth", "jobs", "money", "loan", "cycle", "trade", "currency", "ideas", "saving"]
)
def test_every_country_in_a_graph_of_the_world(name):
    model = getattr(pm, name)()
    for country in EVERY[::7] + ["Tajikistan", "Djibouti"]:
        try:
            text = model.plot("world", country=country).text
        except ValueError as e:
            assert SENTENCE.search(str(e)), (country, str(e))
        else:
            assert not re.search(r"\bnan\b|None", text), (country, text)


@pytest.mark.parametrize("name", ["gaps", "shock"])
def test_every_country_in_the_graphs_of_bad_years(name):
    opened = 0
    for country in EVERY[::3] + ["Tajikistan", "Djibouti"]:
        try:
            text = pm.cycle().plot(name, country=country).text
        except ValueError as e:
            assert SENTENCE.search(str(e)), (country, str(e))
        else:
            assert not re.search(r"\bnan\b|None", text), (country, text)
            opened += 1
    assert opened >= 30


def test_bad_years_against_the_trend():
    """The notebook about good and bad years names these numbers."""
    text = pm.cycle().plot("gaps", country="Egypt").text
    assert "in 13 of 53 years" in text and "In 13 of these years, output still grew" in text
    assert "In 2020, 74 of 100 countries" in text
    assert "it fell in 76 of 100 countries" in pm.cycle().plot("world", country="Egypt").text
    text = pm.cycle(country="Spain", until=2007).plot().text
    assert "0.3 percent above its trend in 2007" in text and "the same year is 6.8 percent above its trend" in text
    assert "until = 2007:" in repr(pm.cycle(country="Spain").change(until=2007))
    assert "The worst year is 2009, 4.9 percent below the trend" in pm.cycle(country="Japan").plot().text


def test_a_country_whose_complete_years_are_unusual():
    only = pm.accounts(country="Tajikistan").plot().text
    assert only.startswith("In 2024 (the only year in which the parts add up to 100 percent), people in Tajikistan spend as much as")
    below = pm.accounts(country="Djibouti").plot().text
    assert below.startswith("In 2020 (the newest year until 2023 in which no part is below zero), people in Djibouti")
    with pytest.raises(ValueError, match="In 2023, I of Djibouti is below zero in the data.* Try year=2024"):
        pm.accounts(country="Djibouti", year=2023)
    with pytest.raises(ValueError, match="has no numbers for Nigeria"):
        pm.accounts(country="Nigeria")


def at(graph, name, frame):
    """The graph with another country, and with another year of Play."""
    country = next(i for i in graph._picture.places["list"] if i["name"] == name)
    state = type(graph._state)(**graph._state.__dict__ | {"now": graph._state.now | country["numbers"], "year": frame})
    return type(graph)(graph._engine, graph._before, state, graph._picture)


def once(value):
    """One decimal, rounded one time."""
    return f"{abs(_round(value, 1)):f}".removesuffix(".0")


def test_a_number_that_a_graph_keeps_can_be_rounded_again():
    assert [stored(v) for v in (1.7466, -1.7496, 12.4953, -2.0003, 1 / 3)] == [1.747, -1.7496, 12.4953, -2.0003, 0.33]
    assert [stored(v) for v in (1.75, -2.0, 0.0, 9.125)] == [1.75, -2.0, 0.0, 9.13] and stored(54.46, 1) == 54.46
    assert np.isnan(stored(np.nan))
    for v in np.random.default_rng(1).normal(0, 5, 20000):
        short = stored(v)
        assert abs(short - v) <= 0.005 and np.sign(short) == np.sign(v)
        assert _round(short, 1) == _round(v, 1) and _round(short, 0) == _round(v, 0)


@pytest.mark.parametrize("year", [1998, 2009, 2020])
def test_the_sentence_about_spending_rounds_only_once(year):
    """Consumption of Thailand fell by 1.7466 percent in 2009. The graph once kept 1.75, and its sentence said 1.8."""
    graph = pm.spending().plot("world")
    assert " fell by 1.7 percent, and investment fell by 27.4 percent." in at(graph, "Thailand", 2009 - 1981).text
    for name in _buying()[0].columns:
        text = at(graph, name, year - graph._picture.clock["zero"]).text
        found = re.search(r"consumption in .*? (grew by|fell by|stayed the same)(?: ([\d.]+) percent)?, and investment (?:grew|fell|stayed)(?: by ([\d.]+))?", text)  # fmt: skip
        table = pm.spending(country=name).data.loc[str(year)]
        for told, column, exact in zip(found.groups()[1:], ("consumption", "investment"), _buying()[1:], strict=True):
            if told is not None:
                assert told == once(exact.loc[year, name]), (name, column)
                assert float(told) == abs(table[column]), (name, column)


@pytest.mark.parametrize("call", ["trade", "balance"])
def test_the_sentence_and_the_table_agree_on_exact_halves(call):
    """Exports of 18.85 percent are 18.9 in both. The table once said 18.8."""
    first, second = {"trade": ("exports", "imports"), "balance": ("saving", "investment")}[call]
    make, checked = getattr(pm, call), 0
    graph = make(country="Japan").plot("path")
    for name in [i["name"] for i in graph._picture.places["list"]][::4]:
        table = make(country=name).data
        for year in table.index[::5]:
            text = at(graph, name, int(year) - graph._picture.clock["zero"]).text
            told = re.search(r"sold ([\d.]+) percent of its GDP to other countries and bought ([\d.]+)" if call == "trade" else r"saved (−?[\d.]+) percent of its GDP and invested ([\d.]+)", text)  # fmt: skip
            assert [float(i.replace("−", "-")) for i in told.groups()] == [table[first][year], table[second][year]], (name, year)
            checked += 1
    assert checked > 300


def test_the_years_that_count_as_bad_come_from_the_full_numbers():
    grew, gap = _cycles()
    graph = pm.cycle().plot("shock")
    for year in range(1971, 2024):
        text = at(graph, "Spain", year - graph._picture.clock["zero"]).text
        bad = gap.loc[year] < -2
        told = re.search(r"The year was bad in (\d+) of (\d+) countries, and in (\d+) of them", text)
        assert [int(i) for i in told.groups()] == [bad.sum(), len(bad), (bad & (grew.loc[year] > 0)).sum()], year


def test_a_graph_says_why_the_dollar_never_moves_in_ecuador():
    """The Penn World Table has one dollar = 1 for Ecuador in every year, also when its money was the sucre."""
    d = pm.data("currency")
    assert set(d[d.country == "Ecuador"].dollar_price) == {1.0}
    world, note = pm.currency().plot("world", country="Mexico"), "Before 2000, the money of Ecuador was the sucre."
    said = at(world, "Ecuador", 30).text
    assert "inflation was 9.4 points more than in the United States, and the price of a dollar stayed the same. " + note in said
    assert "The countries are 1.2 points away" in said  # Ecuador still counts
    assert note in at(world, "Ecuador", 24).text  # from 1999
    assert note not in at(world, "Ecuador", 23).text  # from 2000
    assert note not in at(world, "Mexico", 30).text
    assert note in pm.currency(country="Ecuador", since=1999).plot().text
    assert note not in pm.currency(country="Ecuador", since=2000).plot().text
    assert note in pm.currency(country="Peru", other="Ecuador", since=1995).plot().text
    assert "sucre" not in pm.currency(country="Peru", since=1995).plot().text


def test_the_data_functions_say_it_too():
    note = "Before 2000, the money of Ecuador was the sucre."
    points, value = pm.facts.inflation_and_currency_value, pm.facts.currency_value
    assert note in points(country="Ecuador").text and note in points().plot(country="Ecuador").text
    assert "sucre" not in points().text + points(country="Ecuador", since=2000).text
    assert note in value("Ecuador").text and note in value(["Ecuador", "Peru"], form="growth", year=1999).text
    assert "sucre" not in value().text + value("Ecuador", since=2000).text
    assert note in pm.facts.currency_crises(["Ecuador", "Mexico"]).text
    with pytest.raises(ValueError, match=note):
        pm.facts.currency_crises("Ecuador")
