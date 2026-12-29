"""Prices, money, and interest."""

from __future__ import annotations

import numpy as np
import pandas as pd

from pymacro101.facts._ask import What, when, year_of
from pymacro101.facts._core import Facts
from pymacro101.facts._files import BANK, BASKET, BIG_MAC, MONEY, SAVINGS, largest
from pymacro101.facts._lines import Lines
from pymacro101.facts._shares import Shares
from pymacro101.facts._years import Bars, Years, cross, is_group

INFLATION = What("inflation", "inflation", "percent a year", (BANK,), note="These are the prices of what families buy.")
COST = What("cost", "price of a basket", "1999 = 100", (BASKET,), kind="index", note="The basket holds what families buy. It costs 100 in 1999 in every country, so the numbers compare how fast prices rise, and not which country is expensive.")
EIGHT = ["Japan", "France", "South Korea", "United States", "Bolivia", "India", "Kenya", "Egypt"]
MONEY_GROWTH = What("money_growth", "money growth", "percent a year", (MONEY,), label="money growth", note="Money growth says how much the amount of money rose since the year before.")
OF_MONEY = What("inflation", "inflation", "percent a year", (MONEY,), label="inflation")
DEPOSITS = What("deposit_rate", "interest on savings", "percent a year", (SAVINGS,), label="interest on savings", note="Interest on savings is what banks usually pay on deposits.")
OF_SAVERS = What("inflation", "inflation", "percent a year", (SAVINGS,), label="inflation")
REAL_RATE = What("real", "real interest rate", "percent a year", (SAVINGS,), label="real interest rate", note="The real interest rate is the interest on savings minus inflation. Below zero, savings lose value.")
INVESTED = What("investment", "investment", "percent of output", (SAVINGS,), label="investment")
SIGN = "Above zero, a Big Mac costs more than in the United States, at the exchange rate of the day. Below zero, it is cheaper."
BIG_MACS = {
    "index": What("index", "Big Mac index", "percent, compared with the United States", (BIG_MAC,), label="index", note=SIGN),
    "adjusted": What("adjusted", "adjusted Big Mac index", "percent, compared with the United States", (BIG_MAC,), label="adjusted", note="This index also counts that prices are lower in poor countries. Above zero, a Big Mac costs more than one expects from the income of the country. Below zero, it is cheaper."),
    "price": What("dollar_price", "price of a Big Mac", "dollars", (BIG_MAC,), "amount", True, label="price"),
}  # fmt: skip


def _with_every_year(first: int, last: int) -> list[str]:
    t = BANK.table()
    t = t[t.time.between(first, last) & t.inflation.notna()]
    n = t.groupby("country").time.nunique()
    return [i for i in largest() if n.get(i) == last - first + 1]


def inflation(countries=None, *, country=None, since=None, until=None, year=None, form="level", by=None, average=None, data=None) -> Lines:
    """How fast prices rise, in percent a year.

    form: "level", or "change" for the change in percentage points over one year
    data: your own table with the columns country, year, and inflation, in percent a year

    pm.facts.inflation(["Bolivia", "Peru", "Japan"], since=1990)
    pm.facts.inflation("OECD", country="Japan", since=2000)
    pm.facts.inflation("all", year=2022)
    """
    return Lines("inflation", locals(), INFLATION, _with_every_year(2015, 2024), 2015, 2024, topic="inflation", story="When was inflation high, and how long did it stay high?", story_year="Where was inflation high?")


def price_of_a_basket(countries=None, *, country=None, since=None, until=None, year=None, form="level", by=None, data=None) -> Lines:
    """What a basket of goods costs today that cost 100 in 1999.

    form: "level", "log" for a ratio scale, or "index" with 100 in the first year that you choose
    data: your own table with the columns country, year, and cost

    pm.facts.price_of_a_basket()
    pm.facts.price_of_a_basket(["Bolivia", "Japan"], since=1999)
    pm.facts.price_of_a_basket("Türkiye", form="log")
    """
    return Lines("price_of_a_basket", locals(), COST, EIGHT, year=2024, topic="price of a basket", story="Where did the basket become expensive fast, and where did it stay cheap?", story_year="Where did the basket become expensive, and where did it stay cheap?")


def money_growth(countries=None, *, country=None, since=None, until=None, year=None, form="level", by=None, average=None, data=None) -> Lines:
    """How fast the amount of money grows, in percent a year.

    form: "level", or "change" for the change in percentage points over one year
    data: your own table with the columns country, year, and money_growth, in percent a year

    pm.facts.money_growth()
    pm.facts.money_growth(["Bolivia", "Nigeria"], since=2000)
    pm.facts.money_growth("Sub-Saharan Africa", year=(2014, 2023))
    """
    return Lines("money_growth", locals(), MONEY_GROWTH, ["United States", "China", "Bolivia"], 2000, 2024, topic="money growth", story="In which years did money grow fast? Compare these years with inflation.", story_year="Where does money grow fast?")


def _reported(first: int, last: int) -> set[str]:
    """Countries with both numbers in every year. A year with a new definition of money counts here, and the average leaves it out."""
    t = MONEY.table()
    t = t[t.time.between(first, last)].dropna(subset=["reported", "inflation"])
    n = t.groupby("country").time.nunique()
    return set(n[n == last - first + 1].index)


def money_growth_and_inflation(countries=None, *, country=None, since=None, until=None, year=None, data=None) -> Facts:
    """The growth of money and inflation. Where money grows fast for many years, prices do too.

    One to six countries have two lines over the years. A group, or year=, gives one point for each country, as an average of the years.
    year: one year, or a period for its average, such as year=(1994, 2023)
    data: your own table with the columns country, year, money_growth, and inflation, in percent a year

    pm.facts.money_growth_and_inflation()
    pm.facts.money_growth_and_inflation("all", since=1994, until=2023, country="Bolivia")
    pm.facts.money_growth_and_inflation("all", year=2023)
    """
    typed, topic = locals(), "Money growth and inflation"
    if year is not None or is_group(typed, ["Bolivia"]):
        story = "Do the points lie close to a line? Compare one year with an average of many years."
        return cross("money_growth_and_inflation", typed, MONEY_GROWTH, OF_MONEY, sorted(MONEY.names()), since=1994, until=2023, mean="rate", full=_reported, gaps="years with a new definition of money are left out", topic=topic, story=story)
    return Years("money_growth_and_inflation", typed, MONEY_GROWTH, OF_MONEY, ["Bolivia"], 1980, 1990, first="over time", ratio=True, topic=topic, story="Which one stopped first: the fast growth of money, or the fast rise of prices?")


def deposit_rate_and_inflation(countries=None, *, country=None, since=None, until=None, year=None, data=None) -> Facts:
    """What savers get from a bank, and inflation. When prices rise faster than the interest, savings lose value.

    Without a country, there is one point for each of twelve countries, as an average since 2002. One to six countries have two lines over the years.
    data: your own table with the columns country, year, deposit_rate, and inflation, in percent a year

    pm.facts.deposit_rate_and_inflation()
    pm.facts.deposit_rate_and_inflation("Türkiye")
    pm.facts.deposit_rate_and_inflation(["Bolivia", "Egypt"], since=2010)
    """
    typed, topic = locals(), "Interest on savings and inflation"
    if year is not None or countries is None and (data is None or country is None) or is_group(typed, []):
        return cross("deposit_rate_and_inflation", typed, DEPOSITS, OF_SAVERS, sorted(SAVINGS.names()), since=2002, until=2024, full=False, equal=True, line=False, topic=topic, story="In which countries did savers lose, because prices rose faster than the interest?")
    return Years("deposit_rate_and_inflation", typed, DEPOSITS, OF_SAVERS, [], first="over time", topic=topic, story="In which years did savers lose, because prices rose faster than the interest?")


def countries_with_high_inflation(countries=None, *, since=None, until=None, by=None, above=25, data=None) -> Shares:
    """How many of 100 countries had high inflation in each year.

    above: what high means, in percent a year
    data: your own table with the columns country, year, and inflation, for at least three countries

    pm.facts.countries_with_high_inflation()
    pm.facts.countries_with_high_inflation(above=10, by="income")
    pm.facts.countries_with_high_inflation("Latin America and Caribbean").table("countries")
    """
    if isinstance(above, bool) or not isinstance(above, (int, float, np.integer, np.floating)):
        raise ValueError(f"above is a rate of inflation in percent, such as above=25, and not {above!r}.")
    return Shares("countries_with_high_inflation", locals(), INFLATION, sorted(set(BANK.names()) - {"Euro area"}), 1981, 2024, test=lambda w: w > above, words=f"with inflation above {above:g} percent", worst="highest inflation", topic="Countries with high inflation", story="In which years did many countries have high inflation at the same time?")


def real_interest_rate(countries=None, *, country=None, since=None, until=None, year=None, form="level", average=None, data=None) -> Lines:
    """The interest on savings minus inflation, for twelve countries. Below zero, savings lose value.

    form: "level", or "change" for the change in percentage points over one year
    data: your own table with the columns country, year, and real, in percent a year

    pm.facts.real_interest_rate()
    pm.facts.real_interest_rate(["Bolivia", "Türkiye"], since=2010)
    pm.facts.real_interest_rate("all", year=2022)
    """
    return Lines("real_interest_rate", locals(), REAL_RATE, ["Bolivia", "Mexico", "South Korea"], topic="real interest rate", story="In which years did savings lose value?", story_year="Where do savings lose value?")


def real_interest_rate_and_investment(countries=None, *, country=None, since=None, until=None, data=None) -> Facts:
    """The real interest rate and investment. Firms borrow for new machines, so a high rate can make them wait.

    Without a country, each country with data has one bar. It is investment in years with a high rate minus investment in years with a low rate. One to six countries have a point for each year.
    data: your own table with the columns country, year, real, and investment

    pm.facts.real_interest_rate_and_investment()
    pm.facts.real_interest_rate_and_investment("Türkiye")
    pm.facts.real_interest_rate_and_investment("Türkiye").plot("over time")
    """
    typed, topic = locals(), "The real interest rate and investment"
    if countries is None and country is None and data is None or is_group(typed, []):
        t = SAVINGS.table().dropna()
        when(since, until)
        t = t[t.time.between(year_of("since", since) or 0, year_of("until", until, True) or 9999)]
        rows = {}
        for i, d in t.groupby("country"):
            high = d.real > d.real.median()
            if len(d) >= 10:
                rows[i] = d.investment[high].mean() - d.investment[~high].mean()
        if not rows:
            raise ValueError("Each country needs ten years here. Choose a longer period.")
        what = {"difference": What("difference", "investment in years with a high real interest rate, minus years with a low one", "points of output", (), label="difference")}
        order = pd.Series(rows).sort_values()
        usual = list(order.index)
        note = "A high rate is one above the middle of all years of the country. Below zero, investment was lower in years with a high rate. Many other things also change from year to year, so the difference is no proof."
        return Bars("real_interest_rate_and_investment", typed, order.to_frame("difference"), what, usual, f"{t.time.min()} to {t.time.max()}", source=SAVINGS.source, note=note, inside=f"in the years {t.time.min()} to {t.time.max()}", topic=topic, story="In how many countries was investment lower in years with a high rate, as the model says?")
    return Years("real_interest_rate_and_investment", typed, REAL_RATE, INVESTED, [], topic=topic, story="Is investment lower in years with a high real interest rate?")


def big_mac_index(countries=None, *, country=None, since=None, until=None, year=None, form="level", by=None, measure=None, data=None) -> Lines:
    """How much cheaper or more expensive a Big Mac is than in the United States, in percent.

    countries: names, or a group. "euro area" is one number, because it has one price.
    measure: "index" compares the prices. "adjusted" also counts that prices are lower in poor countries. "price" is the price in dollars.
    form: "level". The price also has "log" and "index"
    data: your own table with the columns country, year, and index, in percent

    pm.facts.big_mac_index()
    pm.facts.big_mac_index(["Japan", "Switzerland"], measure="price", since=2010)
    pm.facts.big_mac_index("all", year=2026)
    """
    typed = locals()
    if isinstance(countries, str) and " ".join(countries.lower().split()) in ("euro area", "the euro area", "eurozone"):
        typed["countries"] = ["Euro area"]
    return Lines("big_mac_index", typed, BIG_MACS, ["Switzerland", "Euro area", "United Kingdom", "Japan", "China"], topic="Big Mac index", shade=False, story="Where is a hamburger cheap, and does it become more expensive over the years?", story_year="Where is a hamburger cheap? Are these poor countries?")


__all__ = ["inflation", "price_of_a_basket", "money_growth", "money_growth_and_inflation", "deposit_rate_and_inflation", "countries_with_high_inflation", "real_interest_rate", "real_interest_rate_and_investment", "big_mac_index"]
