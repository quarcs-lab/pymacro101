"""Real data, one function for each topic. Its arguments choose the countries, the years, and the form of the numbers.

pm.facts.inflation().plot()                                       the figure of the book
pm.facts.inflation(["Bolivia", "Japan"], since=1990).plot()       other countries, other years
"""

from pymacro101.facts import banks, currencies, government, growth, output, prices, trade, work
from pymacro101.facts._call import door
from pymacro101.facts.banks import *  # noqa: F403
from pymacro101.facts.currencies import *  # noqa: F403
from pymacro101.facts.government import *  # noqa: F403
from pymacro101.facts.growth import *  # noqa: F403
from pymacro101.facts.output import *  # noqa: F403
from pymacro101.facts.prices import *  # noqa: F403
from pymacro101.facts.trade import *  # noqa: F403
from pymacro101.facts.work import *  # noqa: F403

TOPICS = {
    "Growth and income": growth.__all__,
    "Output in good and bad years": output.__all__,
    "Work": work.__all__,
    "Prices and money": prices.__all__,
    "Central banks": banks.__all__,
    "Government": government.__all__,
    "Trade": trade.__all__,
    "Currencies and crises": currencies.__all__,
}
__all__ = [name for names in TOPICS.values() for name in names]
for _name in __all__:
    globals()[_name] = door(globals()[_name])
del _name, banks, currencies, government, growth, output, prices, trade, work


def __dir__() -> list[str]:
    return sorted(__all__)
