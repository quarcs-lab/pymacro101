"""Trade with other countries."""

from __future__ import annotations

from pymacro101.facts._ask import What
from pymacro101.facts._files import BANK
from pymacro101.facts._lines import Lines

TRADE = {
    "exports": What("exports", "exports", "percent of output", (BANK,), label="exports"),
    "imports": What("imports", "imports", "percent of output", (BANK,), label="imports"),
}


TEN = ["Viet Nam", "Thailand", "Germany", "South Korea", "Ghana", "Bolivia", "India", "Japan", "Brazil", "United States"]


def exports_and_imports(countries=None, *, country=None, since=None, until=None, year=None, form="level", by=None, measure=None, average=None, data=None) -> Lines:
    """Exports and imports of goods and services, in percent of output.

    measure: "exports", "imports", or both for one country
    form: "level", or "change" for the change in percentage points over one year
    data: your own table with the columns country, year, exports, and imports, in percent of output

    pm.facts.exports_and_imports()
    pm.facts.exports_and_imports("Kenya")
    pm.facts.exports_and_imports(["Vietnam", "Germany", "United States"], measure="exports", year=2023)
    """
    typed = locals()
    return Lines("exports_and_imports", typed, TRADE, TEN, year=2023, several=["exports", "imports"], topic="exports and imports", story="Does the country sell more than it buys? In which years did that change?")


__all__ = ["exports_and_imports"]
