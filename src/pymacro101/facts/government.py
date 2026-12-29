"""The debt of governments."""

from __future__ import annotations

from pymacro101 import _data
from pymacro101.facts._ask import What
from pymacro101.facts._files import DEBT, File
from pymacro101.facts._lines import Lines
from pymacro101.facts._points import Points
from pymacro101.facts._years import table_of

OWED = What("debt", "government debt", "percent of output", (DEBT,), note="This is gross debt: nothing is taken away for what the government owns.")


def _bills():
    d = _data._public_debt()
    return _data._interest_bill().merge(d[d.year == 2022][["code", "debt"]], on="code").rename(columns={"code": "iso3"}).assign(year=2022)


BILLS = File(_bills, {"debt": "debt", "interest": "interest"}, f"{_data.FISCAL}; {_data.BANK}")


def government_debt_ratio(countries=None, *, country=None, since=None, until=None, year=None, form="level", by=None, average=None, data=None) -> Lines:
    """What the government owes, in percent of the output of one year.

    form: "level", or "change" for the change in percentage points over one year
    by: "income" and "region" show the country in the middle of each group
    data: your own table with the columns country, year, and debt, in percent of output

    pm.facts.government_debt_ratio()
    pm.facts.government_debt_ratio(by="income")
    pm.facts.government_debt_ratio("OECD", country="Japan", year=2024)
    """
    return Lines("government_debt_ratio", locals(), OWED, ["Japan", "United States", "Jamaica", "Ghana", "Bolivia", "Chile"], 2000, 2024, topic="government debt", story="Whose debt grew in most years, and who brought it down?", story_year="Who has a debt of more than the output of a whole year?")


def debt_and_interest_payments(countries=None, *, country=None, data=None) -> Points:
    """Government debt in percent of output, and its interest in percent of what the government takes in, for 2022.

    data: your own table with the columns country, year, debt, and interest

    pm.facts.debt_and_interest_payments()
    pm.facts.debt_and_interest_payments(country="Ghana")
    pm.facts.debt_and_interest_payments("Sub-Saharan Africa")
    """
    typed = locals()
    x = What("debt", "government debt", "percent of output", (BILLS,), label="debt")
    y = What("interest", "interest payments", "percent of the revenue of the government", (BILLS,), label="interest", note="The interest is what the central government pays, in percent of its revenue. The debt also counts regions and towns.")
    table, source = table_of((x, y), typed)
    t = table.dropna().drop_duplicates("country").set_index("country")
    return Points("debt_and_interest_payments", typed, t, x, y, usual=sorted(t.index), when="2022" if data is None else "", topic="Debt and interest payments", story="Find two countries with the same debt and very different interest. Whom do lenders trust?", source=source)


__all__ = ["government_debt_ratio", "debt_and_interest_payments"]
