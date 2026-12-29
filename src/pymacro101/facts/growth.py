"""Income and growth."""

from __future__ import annotations

from pymacro101 import _data
from pymacro101.facts._ask import What, when
from pymacro101.facts._files import INCOME
from pymacro101.facts._lines import Lines
from pymacro101.facts._points import Points

SAME_DOLLARS = "One dollar buys the same amount of goods in every country and in every year here."
PER_PERSON = What("income", "income per person", "dollars of 2022", (INCOME,), kind="amount", money=True, note=SAME_DOLLARS)
TOGETHER = (3700, 4100)  # dollars in 1950: the countries of Figure 1.1 began almost together


def _began_together() -> list[str]:
    t = INCOME.table()
    first = t[t.time == 1950].set_index("country").income
    return sorted(first[first.between(*TOGETHER)].index)


def income_per_person(countries=None, *, country=None, since=None, until=None, year=None, form="level", by=None, average=None, data=None) -> Lines:
    """Income per person over the years, for some countries since 1870.

    form: "level", "growth" in percent a year, "log" for a ratio scale, "index" with 100 in the first year, or "relative" with the United States as 100
    data: your own table with the columns country, year, and income

    pm.facts.income_per_person(["Bolivia", "South Korea"], since=1950)
    pm.facts.income_per_person("United States", form="log")
    pm.facts.income_per_person("South Asia", country="India", since=1960)
    """
    typed = locals()
    return Lines("income_per_person", typed, PER_PERSON, _began_together(), 1950, 2022, topic="income per person", story="Which country became rich, and when did it start?")


def growth_and_income(countries=None, *, country=None, since=None, until=None, data=None) -> Points:
    """Income per person in the first year, and its average growth after that, one point for each country.

    A poor country that grows faster than a rich one catches up. Then the points fall from the left to the right.

    pm.facts.growth_and_income("first members of the OECD")
    pm.facts.growth_and_income(country="Bolivia", since=1990)
    pm.facts.growth_and_income("Sub-Saharan Africa")
    """
    typed = locals()
    when(since, until)
    a, b = since or 1960, until or 2022
    wide = INCOME.table().pivot(index="time", columns="country", values="income")
    if a not in wide.index or b not in wide.index:
        raise ValueError(f"The data have the years {wide.index[0]} to {wide.index[-1]}. Choose since= and until= from them.")
    t = wide.loc[[a, b]].T.dropna()
    t = t.assign(first=t[a], growth=100 * ((t[b] / t[a]) ** (1 / (b - a)) - 1))
    x = What("first", f"income per person in {a}", "dollars of 2022", (INCOME,), kind="amount", money=True)
    y = What("growth", f"growth until {b}", "percent a year", (INCOME,))
    source = f"{_data.MADDISON}. {_data.PAPERS}"
    return Points("growth_and_income", typed, t, x, y, usual=sorted(t.index), when=f"{a} to {b}", log=(True, False), topic="Growth and income", story="Did the poor countries grow faster, so that they caught up?", source=source, note=SAME_DOLLARS)


__all__ = ["income_per_person", "growth_and_income"]
