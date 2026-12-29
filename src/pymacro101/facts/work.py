"""Work: who has a job, who looks for one, and what workers get."""

from __future__ import annotations

from pymacro101 import _data
from pymacro101.facts._ask import What
from pymacro101.facts._files import JOBS, PAY, UNEMPLOYED, File
from pymacro101.facts._lines import Lines
from pymacro101.facts._points import Points
from pymacro101.facts._years import table_of

UNEMPLOYMENT = What("unemployment", "unemployment", "percent of the labor force", (UNEMPLOYED,), note="These are people without a job who look for one.")
EMPLOYMENT = What("employment_rate", "employment rate", "percent of all people aged 15 or older", (JOBS,), note="The numbers are estimates of the International Labour Organization. People at school and old people are a part of all people here.")
SHARE = What("labor_share", "labor share", "percent of output", (PAY,), note="The source fills in years between two estimates. Years before the first estimate and after the last one are left out.")
IN_2023 = File(
    lambda: _data._file("jobs_2023.csv").merge(_income(), on="iso3"), {i: i for i in ("income", "unemployment", "self_employed")}, f"{_data.WORK}; {_data.PENN}",
    note="Many numbers of poor countries are estimates, so large differences are safer than small ones.",
)  # fmt: skip
INCOME_NOW = What("income", "income per person", "percent of the United States", (IN_2023,), label="income per person")


def _income():
    t = _data._production().reset_index()
    return t.assign(income=100 * t.y).rename(columns={"code": "iso3"})[["iso3", "income"]]


def unemployment_rate(countries=None, *, country=None, since=None, until=None, year=None, form="level", by=None, average=None, data=None) -> Lines:
    """How many people look for a job and have none, in percent of all people who work or want to.

    There are numbers for 56 countries: most rich ones, and some others, such as Bolivia, Brazil, and India.
    form: "level", or "change" for the change in percentage points over one year
    data: your own table with the columns country, year, and unemployment, in percent

    pm.facts.unemployment_rate()
    pm.facts.unemployment_rate(["Bolivia", "Chile"], since=2000)
    pm.facts.unemployment_rate("OECD", country="Greece", since=2000)
    """
    return Lines("unemployment_rate", locals(), UNEMPLOYMENT, ["South Africa", "Spain", "Brazil", "United States", "Japan"], 1991, 2025, topic="unemployment", story="Does unemployment fall as fast as it rises?", story_year="Where do many people look for a job?")


def employment_rate(countries=None, *, country=None, since=None, until=None, year=None, form="level", by=None, average=None, data=None) -> Lines:
    """How many people have a job, in percent of all people aged 15 or older.

    form: "level", or "change" for the change in percentage points over one year
    data: your own table with the columns country, year, and employment_rate, in percent

    pm.facts.employment_rate()
    pm.facts.employment_rate(["Bolivia", "Italy"], since=2000)
    pm.facts.employment_rate("all", by="income")
    """
    return Lines("employment_rate", locals(), EMPLOYMENT, ["Bolivia", "Japan", "South Africa", "United States"], 1991, 2025, topic="employment rate", story="Where do many people work? A person who does not look for a job is not unemployed, but has no job.", story_year="Where do many people have a job?")


def labor_share(countries=None, *, country=None, since=None, until=None, year=None, form="level", by=None, average=None, data=None) -> Lines:
    """The part of income that goes to workers, in percent of output. The rest goes to the owners of capital.

    form: "level", or "change" for the change in percentage points over one year
    data: your own table with the columns country, year, and labor_share, in percent of output

    pm.facts.labor_share()
    pm.facts.labor_share(["Bolivia", "Mexico"])
    pm.facts.labor_share("OECD", country="Japan", year=2010)
    """
    return Lines("labor_share", locals(), SHARE, ["United States", "Japan", "Mexico"], 1970, 2023, topic="labor share", story="Is it close to two thirds, and does it stay there?", story_year="Where do workers get two thirds, and where do they get less?")


def _against_income(name: str, typed: dict, y: What, topic: str, story: str) -> Points:
    table, source = table_of((INCOME_NOW, y), typed)
    t = table.dropna().drop_duplicates("country").set_index("country")
    return Points(name, typed, t, INCOME_NOW, y, usual=sorted(t.index), when="2023" if typed["data"] is None else "", log=(True, False), topic=topic, story=story, source=source)


def unemployment_and_income(countries=None, *, country=None, data=None) -> Points:
    """Unemployment and income per person in 2023, one point for each country.

    data: your own table with the columns country, year, income, and unemployment

    pm.facts.unemployment_and_income()
    pm.facts.unemployment_and_income(country="Bolivia")
    pm.facts.unemployment_and_income("Latin America and Caribbean")
    """
    y = What("unemployment", "unemployment", "percent of the labor force", (IN_2023,))
    return _against_income("unemployment_and_income", locals(), y, "Unemployment and income", "Do poor countries have more unemployment? Who can live without work for a long time?")


def self_employment_and_income(countries=None, *, country=None, data=None) -> Points:
    """The share of workers who work for themselves, and income per person in 2023, one point for each country.

    data: your own table with the columns country, year, income, and self_employed

    pm.facts.self_employment_and_income()
    pm.facts.self_employment_and_income(country="Bolivia")
    pm.facts.self_employment_and_income("Sub-Saharan Africa")
    """
    y = What("self_employed", "work for oneself", "percent of all workers", (IN_2023,), label="work for oneself", note="A street seller and a farmer with a small field work for themselves.")
    return _against_income("self_employment_and_income", locals(), y, "Work for oneself and income", "In which countries do most people work for themselves? Why do they not have a boss?")


__all__ = ["unemployment_rate", "employment_rate", "labor_share", "unemployment_and_income", "self_employment_and_income"]
