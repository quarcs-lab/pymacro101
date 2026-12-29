"""Income, growth, and where they come from."""

from __future__ import annotations

import pandas as pd

from pymacro101 import _data
from pymacro101.facts._ask import What, when, year_of
from pymacro101.facts._core import Facts
from pymacro101.facts._files import BANK, CAPITAL, INCOME, PENN, File
from pymacro101.facts._lines import Lines
from pymacro101.facts._panels import over_time
from pymacro101.facts._points import Points
from pymacro101.facts._years import cross, table_of

SAME_DOLLARS = "One dollar buys the same amount of goods in every country and in every year here."
PER_PERSON = What("income", "income per person", "dollars of 2022", (INCOME,), kind="amount", money=True, note=SAME_DOLLARS)
TOGETHER = (3700, 4100)  # dollars in 1950: the countries of Figure 1.1 began almost together
OF_US = "percent of the United States"
SHARES = "All numbers compare a country with the United States in the same year."
CAUTION = "Productivity is what capital does not explain, so it holds everything that the numbers do not measure."


def _began_together() -> list[str]:
    t = INCOME.table()
    first = t[t.time == 1950].set_index("country").income
    return sorted(first[first.between(*TOGETHER)].index)


def _two_years(typed: dict, first: int, last: int) -> tuple[int, int, pd.DataFrame, str]:
    """Income per person in the first and in the last year of a period, for the countries with both."""
    when(typed.get("since"), typed.get("until"))
    table, source = table_of((PER_PERSON,), typed)
    if typed.get("data") is not None:  # the first and the last year of the table of a student
        first, last = int(table.time.min()), int(table.time.max())
    a = first if typed.get("since") is None else year_of("since", typed["since"])
    b = last if typed.get("until") is None else year_of("until", typed["until"], True)
    if a >= b:
        raise ValueError(f"since={a} needs to be earlier than until={b}.")
    wide = table.pivot(index="time", columns="country", values="income")
    if a not in wide.index or b not in wide.index:
        raise ValueError(f"The data have the years {wide.index[0]} to {wide.index[-1]}. Choose since= and until= from them.")
    return a, b, wide, source


def income_per_person(countries=None, *, country=None, since=None, until=None, year=None, form="level", by=None, average=None, data=None) -> Lines:
    """Income per person over the years, for some countries since 1870.

    form: "level", "growth" in percent a year, "log" for a ratio scale, "index" with 100 in the first year, or "relative" with the United States as 100
    data: your own table with the columns country, year, and income

    pm.facts.income_per_person(["Bolivia", "South Korea"], since=1950)
    pm.facts.income_per_person(["United States", "Japan"], form="log", since=1870)
    pm.facts.income_per_person("South Asia", country="India", since=1960)
    """
    return Lines("income_per_person", locals(), PER_PERSON, _began_together(), 1950, 2022, topic="income per person", story="Which country became rich, and when did it start?", story_year="Which countries are rich, and which ones are poor?")


def income_then_and_now(countries=None, *, country=None, since=None, until=None, data=None) -> Points:
    """Income per person in two years, one point for each country. Above the dashed line, people became richer.

    since, until: the two years, such as since=1950 and until=2022
    data: your own table with the columns country, year, and income

    pm.facts.income_then_and_now()
    pm.facts.income_then_and_now(country="Bolivia", since=1990)
    pm.facts.income_then_and_now("Sub-Saharan Africa", since=1960)
    """
    typed = locals()
    a, b, wide, source = _two_years(typed, 1950, 2022)
    t = wide.loc[a:b].dropna(axis=1).loc[[a, b]].T if typed["data"] is None else wide.loc[[a, b]].T.dropna()
    x = What("then", f"income per person in {a}", "dollars of 2022", (INCOME,), kind="amount", money=True, note=SAME_DOLLARS)
    y = What("now", f"income per person in {b}", "dollars of 2022", (INCOME,), kind="amount", money=True)
    return Points("income_then_and_now", typed, t.set_axis(["then", "now"], axis=1), x, y, usual=sorted(t.index), when=f"{a} and {b}", log=(True, True), topic="Income then and now", story="Which countries moved far above the dashed line, and which ones stayed close to it?", source=source, line=False, equal=True, meaning=("the same income in both years", "people became richer"))


def growth_and_income(countries=None, *, country=None, since=None, until=None, data=None) -> Points:
    """Income per person in the first year, and its average growth after that, one point for each country.

    A poor country that grows faster than a rich one catches up. Then the points fall from the left to the right.
    The horizontal axis has the income of the first year. In pymacro102, the function with this name has the income of the last year.
    data: your own table with the columns country, year, and income

    pm.facts.growth_and_income("first members of the OECD")
    pm.facts.growth_and_income(country="Bolivia", since=1990)
    pm.facts.growth_and_income("Sub-Saharan Africa")
    """
    typed = locals()
    a, b, wide, source = _two_years(typed, 1960, 2022)
    t = wide.loc[[a, b]].T.dropna()
    t = t.assign(first=t[a], growth=100 * ((t[b] / t[a]) ** (1 / (b - a)) - 1))
    x = What("first", f"income per person in {a}", "dollars of 2022", (INCOME,), kind="amount", money=True, label=f"income in {a}", note=SAME_DOLLARS)
    y = What("growth", f"growth of income per person until {b}", "percent a year", (INCOME,), label="income growth")
    return Points("growth_and_income", typed, t, x, y, usual=sorted(t.index), when=f"{a} to {b}", log=(True, False), topic="Growth and income", story="Did the poor countries grow faster, so that they caught up?", source=source)


def population(countries=None, *, country=None, since=None, until=None, year=None, form="level", by=None, average=None, data=None) -> Lines:
    """How many people live in a country, in millions.

    form: "level", "growth" in percent a year, "log" for a ratio scale, "index" with 100 in the first year, or "relative" with the United States as 100
    data: your own table with the columns country, year, and population, in millions

    pm.facts.population()
    pm.facts.population(["Bolivia", "Japan"], form="growth", since=1980)
    pm.facts.population("Sub-Saharan Africa", year=2023)
    """
    return Lines("population", locals(), What("population", "population", "millions of people", (PENN,), kind="amount", after=" million"), ["China", "India", "United States"], 1970, 2023, topic="population", story="Where does the population still grow fast, and where does it almost stand still?", story_year="Which countries have the most people?")


def capital_per_person(countries=None, *, country=None, since=None, until=None, year=None, form="level", by=None, data=None) -> Lines:
    """The machines, roads, and buildings of a country for each person, in dollars of 2021.

    form: "level", "log" for a ratio scale, "index" with 100 in the first year, or "relative" with the United States as 100
    data: your own table with the columns country, year, and capital

    pm.facts.capital_per_person()
    pm.facts.capital_per_person(["Bolivia", "China"], form="relative")
    pm.facts.capital_per_person("Latin America and Caribbean", year=2023)
    """
    what = What("capital", "capital per person", "dollars of 2021", (CAPITAL,), kind="amount", money=True, note="The source compares countries in each year with the same prices. Its growth over the years is only a rough guide.")
    return Lines("capital_per_person", locals(), what, ["United States", "Japan", "South Korea", "China", "Bolivia"], 1970, 2023, topic="capital per person", story="Who has many machines for each person, and who builds them fast?", story_year="Where does each worker have many machines and buildings?")


def productivity(countries=None, *, country=None, since=None, until=None, year=None, form="level", by=None, data=None) -> Lines:
    """How much a country makes with the same capital and work, in percent of the United States.

    It is output per person, divided by what the model pm.production() gives with the capital of the country.
    form: "level", or "change" for the change over one year
    data: your own table with the columns country, year, and productivity

    pm.facts.productivity()
    pm.facts.productivity(["Bolivia", "China"], since=1980)
    pm.facts.productivity("OECD", country="Japan", year=2023)
    """
    what = What("productivity", "productivity", OF_US, (CAPITAL,), note=f"{SHARES} {CAUTION}")
    return Lines("productivity", locals(), what, ["Japan", "South Korea", "China", "Bolivia"], 1970, 2023, topic="productivity", story="Which countries come closer to the United States, and which ones fall behind?", story_year="Where do people make a lot with the same machines?")


def _large(year: int, last: int = 2023) -> list[str]:
    """Countries with at least one million people in this year."""
    t = PENN.table()
    t = t[t.time == min(year, last)]
    return sorted(t[t.population >= _data.SMALLEST].country)


def predicted_and_actual_income(countries=None, *, country=None, year=None, data=None) -> Points:
    """The income that a country would have if only capital were different, beside its real income.

    Both are in percent of the United States. The model pm.production() gives the prediction: the third root of capital per person.
    data: your own table with the columns country, year, actual, and predicted

    pm.facts.predicted_and_actual_income()
    pm.facts.predicted_and_actual_income(country="Bolivia", year=1980)
    pm.facts.predicted_and_actual_income("Sub-Saharan Africa")
    """
    typed = locals()
    x = What("actual", "actual income per person", OF_US, (CAPITAL,), label="actual income", note=SHARES)
    y = What("predicted", "income predicted from capital alone", OF_US, (CAPITAL,), label="predicted income")
    chosen = 2023 if year is None else year
    usual = _large(chosen if isinstance(chosen, int) else 2023) if data is None else []
    return cross("predicted_and_actual_income", typed, x, y, usual, year=2023, topic="Predicted and actual income", line=False, equal=True, meaning=("the prediction is right", "they are poorer than their capital predicts"), story="Most points lie above the dashed line. What do poor countries lack, when it is not only capital?")


GAPS = {
    "income gap": What("income_gap", "income gap to the United States", "times", (CAPITAL,), kind="ratio", label="income gap", note="A gap of 5 means that the income of the United States is 5 times as high."),
    "capital": What("capital_gap", "part of the gap from capital", "times", (CAPITAL,), kind="ratio", label="from capital"),
    "productivity": What("productivity_gap", "part of the gap from productivity", "times", (CAPITAL,), kind="ratio", label="from productivity", note=f"The part from capital times the part from productivity gives the whole gap. {CAUTION}"),
}


def sources_of_income_gaps(countries=None, *, country=None, since=None, until=None, year=None, measure=None, data=None) -> Facts:
    """How many times richer the United States is than a country, and how much of it comes from capital and from productivity.

    measure: "income gap", "capital", "productivity", or a list of them
    data: your own table with the columns country, year, income_gap, capital_gap, and productivity_gap

    pm.facts.sources_of_income_gaps()
    pm.facts.sources_of_income_gaps(["Bolivia", "Peru", "Chile"], year=2023)
    pm.facts.sources_of_income_gaps("China", since=1980)
    """
    return over_time("sources_of_income_gaps", locals(), GAPS, ["Poland", "China", "Brazil", "Viet Nam", "Bolivia", "India", "Kenya", "Ethiopia"], year=2023, several=["income gap", "capital", "productivity"], topic="sources of income gaps", story="Did the gap to the United States become smaller? Because of capital, or because of productivity?", story_year="Which part is larger: capital, or productivity?")


PEOPLE = "for every 1,000 people"


def _researchers() -> File:
    return File(lambda: _data._researchers().rename(columns={"code": "iso3"}).assign(year=2022), {i: i for i in ("researchers", "income", "growth")}, f"{_data.RESEARCH}; {_data.MADDISON}. {_data.PAPERS}")


RESEARCHERS = _researchers()
OF_RESEARCH = What("researchers", "researchers in 2021", PEOPLE, (RESEARCHERS,), label="researchers", note="Many poor countries have no number of researchers, so these countries are no picture of the whole world.")


def _research(name: str, typed: dict, y: What, log: tuple[bool, bool], topic: str, story: str) -> Points:
    table, source = table_of((OF_RESEARCH, y), typed | {"data": None} if typed["data"] is None else typed)
    t = table.dropna().drop_duplicates("country").set_index("country")
    return Points(name, typed, t, OF_RESEARCH, y, usual=sorted(t.index), when="2021 and 2022" if y.column == "income" else "2000 to 2022", log=log, topic=topic, story=story, source=source)


def researchers_and_income(countries=None, *, country=None, data=None) -> Points:
    """Researchers and income per person, one point for each country. There is one number of researchers for each country, of 2021.

    data: your own table with the columns country, year, researchers, and income

    pm.facts.researchers_and_income()
    pm.facts.researchers_and_income(country="Bolivia")
    pm.facts.researchers_and_income("Latin America and Caribbean")
    """
    y = What("income", "income per person in 2022", "dollars of 2022", (RESEARCHERS,), kind="amount", money=True, label="income per person")
    return _research("researchers_and_income", locals(), y, (True, True), "Researchers and income", "Do rich countries have more researchers? Which one could be the cause of the other?")


def researchers_and_growth(countries=None, *, country=None, data=None) -> Points:
    """Researchers and the growth of income per person since 2000, one point for each country.

    data: your own table with the columns country, year, researchers, and growth

    pm.facts.researchers_and_growth()
    pm.facts.researchers_and_growth(country="South Korea")
    pm.facts.researchers_and_growth("OECD")
    """
    y = What("growth", "growth of income per person since 2000", "percent a year", (RESEARCHERS,), label="income growth")
    return _research("researchers_and_growth", locals(), y, (True, False), "Researchers and growth", "Do countries with more researchers grow faster? Ideas can travel from one country to another.")


def investment_and_income(countries=None, *, country=None, since=None, until=None, year=None, data=None) -> Points:
    """Investment in percent of output, as an average of some years, and income per person in the last of them.

    data: your own table with the columns country, year, investment, and income

    pm.facts.investment_and_income()
    pm.facts.investment_and_income(country="Bolivia", since=2000)
    pm.facts.investment_and_income("Sub-Saharan Africa")
    """
    typed = locals()
    if year is not None:
        from pymacro101.facts._ask import years_of

        if since is not None or until is not None:
            raise ValueError("Choose years with year=, or a period with since= and until=, and not both.")
        a, b = years_of(year)[0]
    else:
        when(since, until)
        a = None if since is None else year_of("since", since)
        b = None if until is None else year_of("until", until, True)
    rate = What("investment", "investment", "percent of output", (BANK,))
    if data is None:
        t = BANK.table().merge(INCOME.table(), on=["country", "time"], how="left")[["country", "time", "investment", "income"]]
        source = f"{BANK.source}; {INCOME.source}"
    else:
        t, source = table_of((rate, PER_PERSON), typed)
    a = a or (1990 if data is None else int(t.time.min()))
    b = b or (2022 if data is None else int(t.time.max()))
    t = t[t.time.between(a, b)]
    if t.empty or not (t.time == b).any() or t[t.time == b].income.isna().all():
        raise ValueError("The data have investment from 1980 to 2024, and income until 2022. Choose since= and until= from these years.")
    n = t.dropna(subset=["investment"]).groupby("country").time.nunique()
    mean = t.groupby("country").investment.mean()[n[n >= 0.9 * (b - a + 1)].index]
    points = pd.DataFrame({"investment": mean, "income": t[t.time == b].set_index("country").income}).dropna()
    x = What("investment", "investment" if a == b else f"average investment from {a} to {b}", "percent of output", (BANK,), label="investment")
    y = What("income", f"income per person in {b}", "dollars of 2022", (INCOME,), kind="amount", money=True, label="income per person", note=SAME_DOLLARS)
    return Points("investment_and_income", typed, points, x, y, usual=[i for i in _large(b) if i in points.index] if data is None else sorted(points.index), when=f"{a} to {b}" if a != b else str(a), log=(False, True), topic="Investment and income", story="Are countries that invest more also richer?", source=source)


__all__ = ["income_per_person", "income_then_and_now", "growth_and_income", "researchers_and_income", "researchers_and_growth", "predicted_and_actual_income", "sources_of_income_gaps", "capital_per_person", "productivity", "investment_and_income", "population"]
