"""Trade with other countries, and money of other countries."""

from __future__ import annotations

from pymacro101.facts._ask import What
from pymacro101.facts._core import Facts
from pymacro101.facts._files import BANK, NORWAY
from pymacro101.facts._lines import Lines
from pymacro101.facts._panels import over_time

TRADE = {
    "exports": What("exports", "exports", "percent of output", (BANK,), alone={"Norway": NORWAY}, label="exports"),
    "imports": What("imports", "imports", "percent of output", (BANK,), alone={"Norway": NORWAY}, label="imports"),
}
TEN = ["Viet Nam", "Thailand", "Germany", "South Korea", "Ghana", "Bolivia", "India", "Japan", "Brazil", "United States"]
MANY = ["Singapore", "Norway", "Viet Nam", "Germany", "Brazil", "China", "South Africa", "Chile", "United Kingdom", "Japan", "India", "Egypt", "United States", "Bolivia", "Kenya", "Philippines", "Mozambique", "Nepal"]
BALANCE = What("balance", "trade balance", "percent of output", (BANK,), alone={"Norway": NORWAY}, note="The trade balance is exports minus imports. Above zero, a country sells more than it buys.", note_change="The trade balance is exports minus imports.")
LOANS = {
    "saving": What("saving", "saving", "percent of output", (BANK,), alone={"Norway": NORWAY}, label="saving", note="This is domestic saving: output minus what families and the government consume. When it is above investment, the country sells more abroad than it buys."),
    "investment": What("investment", "investment", "percent of output", (BANK,), alone={"Norway": NORWAY}, label="investment"),
}


def exports_and_imports(countries=None, *, country=None, since=None, until=None, year=None, form="level", by=None, measure=None, average=None, data=None) -> Facts:
    """Exports and imports of goods and services, in percent of output.

    measure: "exports", "imports", or both
    form: "level", or "change" for the change in percentage points over one year
    data: your own table with the columns country, year, exports, and imports, in percent of output

    pm.facts.exports_and_imports()
    pm.facts.exports_and_imports(["Viet Nam", "Germany", "Kenya", "Bolivia", "Japan", "United States"], since=1980)
    pm.facts.exports_and_imports("Latin America and Caribbean", measure="exports", year=2023)
    """
    typed = locals()
    return over_time("exports_and_imports", typed, TRADE, TEN, year=2023, several=["exports", "imports"], topic="exports and imports", story="Does the country sell more than it buys? In which years did that change?", story_year="Do large countries trade a larger or a smaller part of their output?")


def trade_balance(countries=None, *, country=None, since=None, until=None, year=None, form="level", by=None, average=None, data=None) -> Lines:
    """Exports minus imports, in percent of output.

    form: "level", or "change" for the change in percentage points over one year
    data: your own table with the columns country, year, and balance, in percent of output

    pm.facts.trade_balance()
    pm.facts.trade_balance(["Bolivia", "Chile"], since=1980)
    pm.facts.trade_balance("OECD", country="Japan", year=2023)
    """
    return Lines("trade_balance", locals(), BALANCE, MANY, year=2023, topic="trade balance", story="Who sells more than it buys? Are these rich or poor countries?", story_year="Who sells more than it buys? Are these rich or poor countries?")


def saving_and_investment(countries=None, *, country=None, since=None, until=None, year=None, form="level", by=None, measure=None, average=None, data=None) -> Facts:
    """Saving and investment, in percent of output. The distance between them is the trade balance.

    measure: "saving", "investment", or both
    form: "level", or "change" for the change in percentage points over one year
    data: your own table with the columns country, year, saving, and investment, in percent of output

    pm.facts.saving_and_investment()
    pm.facts.saving_and_investment(["China", "United States"], since=1990)
    pm.facts.saving_and_investment("G7", year=2023)
    """
    typed = locals()
    return over_time("saving_and_investment", typed, LOANS, ["Norway"], 1970, 2024, several=["saving", "investment"], topic="saving and investment", story="In which years does the country save more than it invests? Where does the difference go?", story_year="Who saves more than it invests?")


__all__ = ["exports_and_imports", "trade_balance", "saving_and_investment"]
