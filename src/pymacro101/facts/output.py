"""Output, its trend, and good and bad years."""

from __future__ import annotations

from dataclasses import replace

import pandas as pd

from pymacro101.facts._ask import What
from pymacro101.facts._core import Facts
from pymacro101.facts._files import (
    BANK,
    GAP_AND_JOBS,
    GAP_AND_PRICES,
    GROWTH,
    OUTPUT,
    REAL_PARTS,
    SPENDING,
    TWO_PRICES,
    largest,
)
from pymacro101.facts._lines import Lines
from pymacro101.facts._panels import over_time
from pymacro101.facts._shares import Shares
from pymacro101.facts._years import Years, cross, is_group, slopes

TREND_SAID = "The trend is an estimate: a smooth line through all years of the data, also when the graph shows fewer years. Other methods give other gaps."
OF_2021 = "billions of dollars of 2021"
REAL_OUTPUT = What("output", "real output", OF_2021, (OUTPUT,), kind="amount", money=True, note="The dollars have the prices of one year, 2021.")
PATHS = {
    "output": What("output", "output", OF_2021, (OUTPUT,), kind="amount", money=True, label="output"),
    "trend": What("trend", "trend of output", OF_2021, (OUTPUT,), kind="amount", money=True, label="trend", note=TREND_SAID),
}
GAP = What("gap", "output gap", "percent of the trend", (OUTPUT,), label="output gap", note=f"The output gap is the distance of output from its trend. {TREND_SAID}")
GROWTH_AND_GAP = {"growth": What("growth", "growth of output", "percent", (OUTPUT,), label="growth of output"), "output gap": GAP}
TWELVE = ["Peru", "Spain", "Mexico", "India", "Bolivia", "South Africa", "Nigeria", "Kenya", "Japan", "United States", "China", "Egypt"]
FIVE = ["Spain", "United States", "Brazil", "South Africa", "Japan"]


def real_output(countries=None, *, country=None, since=None, until=None, year=None, form="level", by=None, average=None, data=None) -> Lines:
    """Everything that a country makes in a year, in billions of dollars of 2021.

    form: "level", "growth" in percent a year, "log" for a ratio scale, "index" with 100 in the first year, or "relative" with the United States as 100
    data: your own table with the columns country, year, and output

    pm.facts.real_output()
    pm.facts.real_output(["Bolivia", "Peru", "Chile"], form="index", since=1990)
    pm.facts.real_output("G7", country="Japan", form="growth")
    """
    return Lines("real_output", locals(), REAL_OUTPUT, ["United States", "China", "Japan"], 1970, 2023, topic="real output", story="Which economy is the largest, and since when?", story_year="Does a large country also have a high income for each person?")


def output_and_trend(countries=None, *, country=None, since=None, until=None, year=None, form="level", measure=None, average=None, data=None) -> Facts:
    """Output, and a smooth trend through it. In good years, output is above the trend, and in bad years below.

    form: "level", "growth" in percent a year, "log" for a ratio scale, or "index" with 100 in the first year
    measure: "output", "trend", or both
    data: your own table with the columns country, year, output, and trend

    pm.facts.output_and_trend()
    pm.facts.output_and_trend("Spain", since=1995)
    pm.facts.output_and_trend(["Bolivia", "Peru"], form="log")
    """
    return over_time("output_and_trend", locals(), PATHS, ["Japan"], 1990, 2023, several=["output", "trend"], topic="output and its trend", story="In which years is output below its trend, and how long does it stay there?")


def output_gap(countries=None, *, country=None, since=None, until=None, year=None, form="level", by=None, average=None, data=None) -> Lines:
    """The distance of output from its trend, in percent. Below zero, the economy makes less than usual.

    form: "level", or "change" for the change in percentage points over one year
    data: your own table with the columns country, year, and gap, in percent

    pm.facts.output_gap()
    pm.facts.output_gap(["Bolivia", "Peru"], since=1990)
    pm.facts.output_gap("OECD", country="Greece", since=2000)
    """
    return Lines("output_gap", locals(), GAP, ["United States", "Japan"], 1990, 2023, topic="output gap", story="Which years were bad, and did both countries have them at the same time?", story_year="Which countries had a bad year?")


def growth_and_output_gap(countries=None, *, country=None, since=None, until=None, year=None, form="level", measure=None, data=None) -> Facts:
    """Growth of output beside the output gap. An economy can grow in a bad year, when it grows less than usual.

    measure: "growth", "output gap", or both
    form: "level", or "change" for the change in percentage points over one year
    data: your own table with the columns country, year, growth, and gap, in percent

    pm.facts.growth_and_output_gap()
    pm.facts.growth_and_output_gap(["Bolivia", "Spain"], since=2000)
    pm.facts.growth_and_output_gap(["Peru", "Spain", "Mexico", "India", "Bolivia", "Japan"], year=2020)
    """
    return over_time("growth_and_output_gap", locals(), GROWTH_AND_GAP, ["Egypt"], 1995, 2023, several=["growth", "output gap"], topic="growth and the output gap", story="Find a year with growth above zero and a gap below zero. How can a year be bad when output grows?", story_year="Which countries still grew, although the gap was below zero?")


GAP_X = What("gap", "output gap", "percent", (GAP_AND_JOBS,), label="output gap")
UNEMPLOYMENT_GAP = What("cyclical", "unemployment above its trend", "percentage points", (GAP_AND_JOBS,), label="unemployment above its trend", note="Both numbers are distances from a smooth trend, so they are estimates.")


def output_gap_and_unemployment(countries=None, *, country=None, since=None, until=None, year=None, data=None) -> Facts:
    """The output gap and unemployment. In years in which output is low, more people look for a job.

    One to six countries have a point for each year. A group has the slope of each country. With year=, each country is one point.
    data: your own table with the columns country, year, gap, and cyclical

    pm.facts.output_gap_and_unemployment()
    pm.facts.output_gap_and_unemployment("Spain")
    pm.facts.output_gap_and_unemployment("OECD", since=1991)
    """
    typed, topic, story = locals(), "The output gap and unemployment", "In which country does unemployment move the most when output falls?"
    if year is not None:
        return cross("output_gap_and_unemployment", typed, GAP_X, UNEMPLOYMENT_GAP, GAP_AND_JOBS.names(), topic=topic, story="In which countries was output low, and unemployment high?")
    if is_group(typed, FIVE):
        return slopes("output_gap_and_unemployment", typed, GAP_X, UNEMPLOYMENT_GAP, FIVE, topic=topic, story=story)
    return Years("output_gap_and_unemployment", typed, GAP_X, UNEMPLOYMENT_GAP, FIVE, 1991, 2023, topic=topic, story=story)


SIX = ["United States", "South Africa", "Germany", "Japan", "Morocco", "India"]
CALM = 30.0  # percent of inflation: above it, prices follow other rules
GAP_NOW = What("gap", "output gap", "percent", (GAP_AND_PRICES,), label="output gap", note=f"The output gap is the distance of output from its trend. {TREND_SAID}")
FASTER = What("inflation_change", "change of inflation", "percentage points", (GAP_AND_PRICES,), label="change of inflation")
GAP_MOVED = What("gap_change", "change of the output gap", "percentage points", (GAP_AND_PRICES,), label="change of the output gap", note="Both numbers are changes since the year before.")
INFLATION_NOW = What("inflation", "inflation", "percent a year", (GAP_AND_PRICES,), label="inflation")


def _calm(d: pd.DataFrame) -> list[bool]:
    """Years with calm inflation, and calm inflation in the year before."""
    t = GAP_AND_PRICES.table()
    before = t.inflation - t.inflation_change
    calm = set(t[(t.inflation <= CALM) & (before <= CALM)][["country", "time"]].itertuples(index=False, name=None))
    return [k in calm for k in zip(d.country, d.time, strict=True)]


def _never_wild(d: pd.DataFrame) -> pd.Series:
    """Countries whose inflation was never above the limit in these years."""
    t = GAP_AND_PRICES.table()
    highest = t[t.time.between(d.time.min(), d.time.max())].groupby("country").inflation.max()
    return d.country.map(highest) <= CALM


def output_gap_and_inflation(countries=None, *, country=None, since=None, until=None, year=None, data=None) -> Facts:
    """The output gap and inflation. In busy years, prices often rise faster than in the year before.

    One to six countries have a point for each year, and .plot("over time") shows the gap and inflation as two lines. A group has the slope of each country whose inflation was never above 30 percent.
    year: one point for each country, with the change of the gap and the change of inflation since the year before. Countries with inflation above 30 percent are left out.
    data: your own table with the columns country, year, gap, and inflation_change. With year=, it needs gap_change in the place of gap

    pm.facts.output_gap_and_inflation()
    pm.facts.output_gap_and_inflation(year=2009, country="Bolivia")
    pm.facts.output_gap_and_inflation("United States", since=2007, until=2014).plot("over time")
    """
    typed, topic, story = locals(), "The output gap and inflation", "Where does the line rise? In busy years, firms can raise their prices faster."
    if year is not None:
        return cross("output_gap_and_inflation", typed, GAP_MOVED, FASTER, largest(), keep=_calm, topic=topic, line=False, story="In how many countries did output and inflation fall together? In how many did prices speed up?")
    if is_group(typed, SIX):
        return slopes("output_gap_and_inflation", typed, GAP_NOW, FASTER, SIX, keep=_never_wild, topic=topic, story=story)
    return Years("output_gap_and_inflation", typed, GAP_NOW, FASTER, SIX, 1981, 2023, over=(GAP_NOW, INFLATION_NOW), topic=topic, story=story)


TEN = ["Thailand", "Türkiye", "Chile", "Spain", "Germany", "United States", "Japan", "France", "South Africa", "Mexico"]
MOVES = {
    "investment": What("investment", "growth of investment", "percent", (REAL_PARTS,), label="growth of investment", note="Investment and consumption are estimates: both use the price of all output, and not their own prices."),
    "consumption": What("consumption", "growth of consumption", "percent", (REAL_PARTS,), label="growth of consumption", note="Investment and consumption are estimates: both use the price of all output, and not their own prices."),
    "output": What("output", "growth of output", "percent", (REAL_PARTS,), label="growth of output"),
}


def countries_with_falling_output(countries=None, *, since=None, until=None, by=None, data=None) -> Shares:
    """How many of 100 countries had less output than in the year before.

    data: your own table with the columns country, year, and output, for at least three countries

    pm.facts.countries_with_falling_output()
    pm.facts.countries_with_falling_output(by="income", since=1990)
    pm.facts.countries_with_falling_output("Latin America and Caribbean").table("countries")
    """
    typed = locals()
    what = What("growth", "growth of output", "percent", (OUTPUT,)) if data is None else What("output", "output", "the unit of your table", (OUTPUT,), kind="amount")
    form = {} if data is None else {"form": "growth"}
    return Shares("countries_with_falling_output", typed | form, what, largest(), 1971, 2023, test=lambda w: w < 0, words="with falling output", worst="largest fall", lowest=True, topic="Countries with falling output", story="In which years did output fall in many countries at once? What happened then?")


GROWTHS = {
    "real": What("real", "growth of real output", "percent", (GROWTH,), label="real growth"),
    "prices": What("prices", "growth of prices", "percent", (GROWTH,), label="growth of prices"),
    "nominal": What("nominal", "growth of nominal output", "percent", (GROWTH,), label="nominal growth", note="Nominal growth counts more goods and higher prices together. Real growth counts only the goods."),
}
NINE = ["Argentina", "Ghana", "Egypt", "India", "Brazil", "United States", "Germany", "Japan", "Bolivia"]
INCOMES = {
    "exchange rate": What("at_exchange_rate", "income per person at the exchange rate", "dollars of each year", (TWO_PRICES,), kind="amount", money=True, label="at the exchange rate"),
    "common prices": What("at_common_prices", "income per person at common prices", "dollars of each year", (TWO_PRICES,), kind="amount", money=True, label="at common prices", note="At common prices, all output has the prices of the United States. The dollars are those of each year, so compare countries, and not years."),
}
BUYERS = {
    "consumption": What("consumption", "consumption", "percent of output", (SPENDING,), label="consumption"),
    "investment": What("investment", "investment", "percent of output", (SPENDING,), label="investment"),
    "government": What("government", "government", "percent of output", (SPENDING,), label="government"),
    "net exports": What("net_exports", "net exports", "percent of output", (SPENDING,), label="net exports", note="Net exports are exports minus imports. The four parts give 100 percent."),
}


def real_and_nominal_growth(countries=None, *, country=None, since=None, until=None, year=None, measure=None, data=None) -> Facts:
    """Growth of output with and without the rise of prices, in percent. There are 19 countries, since 2014.

    measure: "real", "prices", "nominal", or a list of them
    data: your own table with the columns country, year, real, prices, and nominal, in percent

    pm.facts.real_and_nominal_growth()
    pm.facts.real_and_nominal_growth("Japan")
    pm.facts.real_and_nominal_growth(["Brazil", "Germany"], year=[2020, 2022], measure="real")
    """
    return over_time("real_and_nominal_growth", locals(), GROWTHS, NINE, year=2023, several=["real", "prices", "nominal"], topic="real and nominal growth", story="In which years did prices rise more than output?", story_year="Where is most of nominal growth only higher prices?")


def income_at_common_prices(countries=None, *, country=None, since=None, until=None, year=None, form="level", measure=None, data=None) -> Facts:
    """Income per person in dollars, once with the exchange rate, and once with the same prices in all countries.

    measure: "exchange rate", "common prices", or both
    form: "level", "log" for a ratio scale, or "relative" with the United States as 100, for one measure
    data: your own table with the columns country, year, at_exchange_rate, and at_common_prices

    pm.facts.income_at_common_prices()
    pm.facts.income_at_common_prices(["Bolivia", "Peru", "Switzerland"], year=2024)
    pm.facts.income_at_common_prices("South Asia", measure="common prices", form="relative", year=2023)
    """
    ten = ["Switzerland", "United States", "Germany", "Japan", "Brazil", "Egypt", "Viet Nam", "Bolivia", "India", "Ghana"]
    return over_time("income_at_common_prices", locals(), INCOMES, ten, year=2023, several=["exchange rate", "common prices"], topic="income at common prices", story="How far are the two lines from each other? A large distance means that the prices of all output are low, compared with the United States.", story_year="In which countries is income higher at common prices than at the exchange rate? What does this say about their prices?")


def parts_of_output(countries=None, *, country=None, since=None, until=None, year=None, form="level", by=None, measure=None, average=None, data=None) -> Facts:
    """Who buys the output: families, firms, the government, and other countries, in percent of output.

    measure: "consumption", "investment", "government", "net exports", or a list of them
    form: "level", or "change" for the change in percentage points over one year
    data: your own table with the columns country, year, consumption, investment, government, and net_exports, in percent of output

    pm.facts.parts_of_output()
    pm.facts.parts_of_output("Bolivia")
    pm.facts.parts_of_output(["India", "France", "China"], measure="consumption", since=1980)
    """
    ten = ["Ghana", "Egypt", "Bolivia", "United States", "Brazil", "India", "Japan", "Germany", "Norway", "China"]
    typed = locals()
    one = isinstance(measure, str) and data is None  # one part alone needs no year in which all parts fit together
    whats = {k: replace(w, column="balance" if k == "net exports" else w.column, files=(BANK,)) for k, w in BUYERS.items()} if one else BUYERS
    return over_time("parts_of_output", typed, whats, ten, year=2023, several=list(BUYERS), topic="parts of output", story="Which part is the largest, and does it stay the same over the years?", story_year="Where do families buy most of the output, and where do they buy less than half?")


def growth_of_investment_and_consumption(countries=None, *, country=None, since=None, until=None, year=None, measure=None, average=None, data=None) -> Facts:
    """How much investment and consumption grew or fell, in percent: estimates with the price of all output for both.

    measure: "investment", "consumption", "output", or a list of them. Without it, you get investment and consumption.
    data: your own table with the columns country, year, investment, and consumption, in percent a year

    pm.facts.growth_of_investment_and_consumption()
    pm.facts.growth_of_investment_and_consumption(["Bolivia", "Chile"], since=2000)
    pm.facts.growth_of_investment_and_consumption("G7", year=2020)
    """
    return over_time("growth_of_investment_and_consumption", locals(), MOVES, TEN, year=2009, several=["investment", "consumption"], topic="growth of investment and consumption", story="By these estimates, which one falls more in a bad year? Why can people not stop eating, but firms can wait with a new machine?")


__all__ = ["countries_with_falling_output", "real_and_nominal_growth", "income_at_common_prices", "parts_of_output", "real_output", "output_and_trend", "output_gap", "growth_and_output_gap", "output_gap_and_unemployment", "output_gap_and_inflation", "growth_of_investment_and_consumption"]
