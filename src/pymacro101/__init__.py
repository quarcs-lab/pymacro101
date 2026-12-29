"""pymacro101: the models of a first course in macroeconomics, to learn and to simulate.

Learn: write the numbers and the equations in normal mathematics.


    import pymacro101 as pm

    islandia = pm.learn.production('''
        A = 2                 # productivity
        k = 8                 # tools per person
        y = A k^(1/3)         # income per person
    ''')
    islandia.steps()          # each equation with its numbers

Simulate: get the same results in one line.

    pm.production(A=2, k=8).plot()

Look at real data: one function for each topic.

    pm.facts.inflation(["Bolivia", "Japan"], since=1990).plot()

Begin with .plot(), the graph with sliders. .table() shows the numbers.
"""

from pymacro101 import facts, learn
from pymacro101._look import save
from pymacro101._table import data, table
from pymacro101.models.balance import balance
from pymacro101.models.debts import debt
from pymacro101.models.island import accounts, cycle, money
from pymacro101.models.jobs import jobs, labor
from pymacro101.models.longrun import growth, ideas, saving
from pymacro101.models.production import production
from pymacro101.models.promises import budget, loan
from pymacro101.models.shortrun import inflation, policy, shocks, spending
from pymacro101.models.trading import trade
from pymacro101.models.whole import economy
from pymacro101.models.world import currency

__version__ = "0.25.1"
__all__ = [
    "accounts",
    "balance",
    "budget",
    "currency",
    "cycle",
    "data",
    "debt",
    "economy",
    "facts",
    "growth",
    "ideas",
    "inflation",
    "jobs",
    "labor",
    "learn",
    "loan",
    "money",
    "policy",
    "production",
    "save",
    "saving",
    "shocks",
    "spending",
    "table",
    "trade",
]


def __getattr__(word: str):
    """Python asks here only for a name that the library does not have, such as pm.growht."""
    if word.startswith("_"):
        raise AttributeError(f"module 'pymacro101' has no attribute {word!r}")
    from pymacro101._words import suggest

    known = " It has: " + ", ".join(__all__) + "."
    raise AttributeError(f"The library has no {word!r}." + (suggest(word, __all__) or known))


def __dir__() -> list[str]:
    return [*__all__, "__version__"]  # a notebook suggests only these names
