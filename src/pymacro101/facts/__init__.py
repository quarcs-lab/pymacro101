"""Real data, one function for each topic. Its arguments choose the countries, the years, and the form of the numbers.

pm.facts.inflation().plot()                                       the figure of the book
pm.facts.inflation(["Bolivia", "Japan"], since=1990).plot()       other countries, other years
"""

from pymacro101.facts import growth, prices, trade
from pymacro101.facts._call import door
from pymacro101.facts.growth import *  # noqa: F403
from pymacro101.facts.prices import *  # noqa: F403
from pymacro101.facts.trade import *  # noqa: F403

__all__ = [*growth.__all__, *prices.__all__, *trade.__all__]
for _name in __all__:
    globals()[_name] = door(globals()[_name])
del _name, growth, prices, trade


def __dir__() -> list[str]:
    return sorted(__all__)
