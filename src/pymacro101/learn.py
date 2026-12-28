"""The learning group: you write the numbers and the equations in normal mathematics.

    islandia = pm.learn.production('''
        A = 2                    # productivity
        k = 8                    # tools per person
        y = A k^(1/3)            # income per person
    ''')
    islandia.steps()             # each equation with its numbers
    islandia.plot()              # the graph of your own equation, with a slider for each number
    islandia.check()             # do you agree with pm.production?
    islandia.python()            # the same calculation in Python

The function without `learn`, such as pm.production(A=2, k=8), gives the same results in one line.
"""

from __future__ import annotations

import re
from collections.abc import Callable

from pymacro101 import _equations as eq
from pymacro101._draw import UNNAMED
from pymacro101._model import Model
from pymacro101.models import balance as _balance
from pymacro101.models import debts as _debts
from pymacro101.models import island as _island
from pymacro101.models import jobs as _jobs
from pymacro101.models import longrun as _long
from pymacro101.models import production as _production
from pymacro101.models import promises as _promises
from pymacro101.models import shortrun as _short
from pymacro101.models import trading as _trading
from pymacro101.models import whole as _whole
from pymacro101.models import world as _world

__all__ = [
    "accounts",
    "budget",
    "balance",
    "currency",
    "cycle",
    "debt",
    "economy",
    "ideas",
    "inflation",
    "jobs",
    "labor",
    "loan",
    "model",
    "money",
    "policy",
    "production",
    "saving",
    "shocks",
    "spending",
    "trade",
]


def __dir__() -> list[str]:
    return __all__  # a notebook suggests only these names


def model(text: str, name: str = UNNAMED) -> Model:
    """Your own model, with any letters.

    Each line is a number (A = 2), an equation (y = A k^(1/3)), or a letter to find (P = ?).
    The words after # say what a letter means. The graph gets a slider for each number.
    """
    made = Model(text, name)
    made.speak = "level"  # "new tools fall from 80 to 56" says more about an unknown model than "70 percent"
    return made


def _typed(kind: type[Model], text: str, name: str, fast: Callable) -> Model:
    """A model of the library, written by a student."""
    made = kind(text, name)
    made.only_positive = False
    for i in (*made.parts, *made.limits):
        if i in made._numbers:
            made._number(i, made._numbers[i])

    def short_form(numbers: dict[str, float]) -> Model:
        given = {kind.arguments.get(i, i): v for i, v in numbers.items() if i in kind.keywords}
        if "years" in given:
            given["years"] = int(given["years"])
        return fast(name=name, **given)

    made._fast = short_form
    if len(made._lines) == len(made._numbers):
        raise eq.EquationError(f"The model has numbers but no equation yet. Add one, for example: {kind.example}")
    return made


def production(text: str, name: str = "Islandia") -> Model:
    """The production model, written by you: tools, people, and productivity become income.

    The numbers are A and k for one person, or A, K, and L for a whole economy.
    `.check()` compares your equations with pm.production.
    """
    made = _typed(_production.Typed, text, name, _production.production)
    if "A" not in made._numbers or not ("k" in made._numbers or {"K", "L"} <= set(made._numbers)):
        raise eq.EquationError(
            "The production model needs the numbers A and k, or the numbers A, K, and L. For example: A = 2 and k = 8."
        )
    return made


def saving(text: str, name: str = "Islandia") -> Model:
    """The model of saving, written by you.

    pm.learn.saving('''
        A = 2, s = 0.2, d = 0.1, k = 1
        y = A k^(1/3)
        Δk = s y - d k
    ''').plot()
    """
    return _typed(_long.Saving, text, name, _long.saving)


def ideas(text: str, name: str = "Islandia") -> Model:
    """The model of ideas, written by you.

    pm.learn.ideas('''
        share = 0.05, z = 0.5, n = 0.02, L = 100, A = 125
        ΔA = z × share × L
        ΔL = n L
        y = A^(1/3) (1 - share)
    ''').plot()

    Two more lines describe the path of steady growth. `.check()` knows them too:

        A* = z × share × L / n
        y* = (A*)^(1/3) (1 - share)
    """
    made = _typed(_long.Ideas, text, name, _long.ideas)
    if {"A*", "y*"} & set(made._values):
        made._fast = lambda numbers, simple=made._fast: simple(numbers)._with_path()
    return made


def debt(text: str, name: str = "Islandia") -> Model:
    """The debt of a government, written by you.

    pm.learn.debt('''
        debt = 0.5, deficit = 0.01, i = 0.04, g = 0.05
        Δdebt = (i - g) × debt + deficit
    ''').plot()
    """
    return _typed(_debts.Debt, text, name, _debts.debt)


def jobs(text: str, name: str = "Islandia") -> Model:
    """Unemployment by month, written by you.

    pm.learn.jobs('''
        s = 0.01, f = 0.19, u = 10
        Δu = s (100 - u) - f u
    ''').plot()
    """
    return _typed(_jobs.Jobs, text, name, _jobs.jobs)


def labor(text: str, name: str = "Islandia") -> Model:
    """The market for labor, written by you. The computer finds the wage that makes both lines true.

    pm.learn.labor('''
        w = ?
        L = 200 - 20 w     # people whom firms want
        L = 20 + 10 w      # people who want to work
    ''').plot()

    A wage that cannot move is a number, and a third line counts the people without a job:

        w = 6
        L = 170 - 20 w
        without a job = 20 + 10 w - L
    """
    made = _jobs.TypedLabor(text, name)
    made._library()  # says at once when a line is missing
    return made


def spending(text: str, name: str = "Islandia") -> Model:
    """The line of spending, written by you.

    pm.learn.spending('''
        a = 0, b = 2, R = 2, r = 2
        x = a - b (R - r)
    ''').plot()

    The rounds behind it have two numbers of their own:

        first = -1, share = 1/2
        multiplier = 1 / (1 - share)
        x = multiplier × first
    """
    if re.search(r"(^|[\n,;])\s*first\s*=", text):
        return _typed(_short.Rounds, text, name, _short.spending)
    return _typed(_short.Spending, text, name, _short.spending)


def policy(text: str, name: str = "Islandia") -> Model:
    """The central bank and spending, written by you.

    pm.learn.policy('''
        i = 4, expected π = 2, a = 0, b = 2, r = 2
        R = i - expected π
        x = a - b (R - r)
    ''').plot()

    i = ? and x = 0 ask for the rate that closes the gap.
    """
    return _typed(_short.Policy, text, name, _short.policy)


def inflation(text: str, name: str = "Islandia") -> Model:
    """Inflation year by year, written by you.

    pm.learn.inflation('''
        past π = 2, v = 1/2, x = 0, e = 0
        expected π = past π
        π = expected π + v x + e
    ''').plot()

    The gap x lasts one year. A line such as  years of x = 3  makes it longer.
    expected π = 2 is an island on which people trust the goal of the central bank.
    """
    return _typed(_short.Inflation, text, name, _short.inflation)


def shocks(text: str, name: str = "Islandia") -> Model:
    """Demand and supply over the years, written by you.

    pm.learn.shocks('''
        b = 2, m = 1/2, v = 1/2, target = 2, past π = 2, a = 0, e = 0
        x = a - b m (π - target)
        π = past π + v x + e
    ''').plot()
    """
    return _typed(_short.Shocks, text, name, _short.shocks)


def accounts(text: str, name: str = "Islandia") -> Model:
    """GDP and its parts, written by you.

    pm.learn.accounts('''
        C = 240, I = 80, G = 72, exports = 80, imports = 72
        NX = exports - imports
        Y = C + I + G + NX
    ''').plot()
    """
    return _typed(_island.Accounts, text, name, _island.accounts)


def money(text: str, name: str = "Islandia") -> Model:
    """Money and prices, written by you. P = ? asks for the price.

    pm.learn.money('''
        M = 100, V = 4, Y = 200, P = ?
        M V = P Y
        money growth = 10, output growth = 3
        ΔM = money growth / 100 × M
        ΔY = output growth / 100 × Y
    ''').plot()
    """
    return _typed(_island.Money, text, name, _island.money)


def loan(text: str, name: str = "Islandia") -> Model:
    """A loan and its real interest rate, written by you. R = ? asks for what the lender really gains.

    pm.learn.loan('''
        i = 4          # nominal rate, agreed at the start
        π = 2          # inflation during the year
        R = ?          # real rate of the lender
        i = R + π
    ''').plot()

    With two more lines, the graph also shows what both sides expected:

        expected R = 2
        expected π = 2
        i = expected R + expected π
    """
    return _typed(_promises.Loan, text, name, _promises.loan)


def budget(text: str, name: str = "Islandia") -> Model:
    """A government that pays with new coins, written by you.

    pm.learn.budget('''
        G = 20                  # spending, percent of output
        T = 15                  # taxes
        ΔB = 0                  # new loans
        ΔM = ?                  # paid with new coins
        G = T + ΔB + ΔM
        V = 4                   # how often a coin is spent in a year
        output growth = 3
    ''').plot()
    """
    return _typed(_promises.Budget, text, name, _promises.budget)


def cycle(text: str, name: str = "Islandia") -> Model:
    """Output, its trend, and unemployment, written by you.

    pm.learn.cycle('''
        potential Y = 684, g = 3, x = -2, u* = 5
        Y = potential Y × (1 + x / 100)
        u = u* - x / 2
        Δpotential Y = g / 100 × potential Y
    ''').plot()

    For a slump with a gap of its own for each year, write x1 = -2, x2 = -4, x3 = -2 in the place of x.
    """
    if not re.search(r"\bx1\s*=", text):
        return _typed(_island.Cycle, text, name, _island.cycle)
    if not re.search(r"(^|[\n,;])\s*x\s*=", text):
        text = "x = 0\n" + text  # the gap before the slump

    def short_form(name: str, **given) -> Model:
        gaps = [given.pop(i) for i in sorted(given) if re.fullmatch(r"x\d", i)]
        return _island.cycle(gaps, name=name, **given)

    return _typed(_island.Slump, text, name, short_form)


def economy(text: str, name: str = "Islandia", surprises: int | None = None) -> Model:
    """The long run and the short run together, written by you.

    pm.learn.economy('''
        s = 0.2, m = 1/2, past π = 2, e = 0
        K = 1077
        potential Y = 700
        loan rate = 2 + m (π - 2)
        x = -2 (loan rate - 2)
        π = past π + x / 2 + e
        Y = potential Y (1 + x / 100)
        ΔK = (s - (loan rate - 2) / 100) potential Y - 0.1 K
        Δpotential Y = (0.02 + ΔK / (3 K)) potential Y
    ''').plot()

    The letters e, a, and premium are shocks: they begin in year 1, and `years of a = 3` makes a and premium last.
    With surprises=7 after the text, .plot("game") makes you the central bank for 20 years.
    """
    return _whole.with_surprises(_typed(_whole.Economy, text, name, _whole.plain_economy), surprises)


def trade(text: str, name: str = "Islandia") -> Model:
    """One worker and two goods, or two countries and two goods, written by you.

    pm.learn.trade('''
        fish = 4
        shoes = 1
        price of shoes = fish / shoes
    ''').plot()

    pm.learn.trade('''
        fish = 4, shoes = 1, foreign fish = 16, foreign shoes = 8, p = 3
        price here = fish / shoes
        price there = foreign fish / foreign shoes
    ''').plot()
    """
    if "foreign" in text or "price here" in text:
        return _typed(_trading.Trade, text, name, _trading.trade)
    return _typed(_trading.Worker, text, name, _trading.worker)


def balance(text: str, name: str = "Islandia") -> Model:
    """The trade balance of a country, written by you.

    pm.learn.balance('''
        Y = 700, C = 420, G = 126, I = 140
        S = Y - C - G
        NX = S - I
    ''').plot()
    """
    return _typed(_balance.Balance, text, name, _balance.balance)


def currency(text: str, name: str = "Islandia") -> Model:
    """What a coin is worth, or the coin and the interest rate abroad, written by you.

    pm.learn.currency('''
        P = 2, foreign P = 200
        E × P = foreign P
        E = ?
    ''').plot()

    With interest rates, fixed is 1 for a fixed coin and 0 for a flexible one:

    pm.learn.currency('''
        r = 2, foreign R = 2, own R = 2, fixed = 0
        R = own R + fixed × (foreign R - own R)
        E = 100 (1 + 5 (R - foreign R) / 100)
        x = -2 (R - r) - 1 (R - foreign R)
    ''').plot()
    """
    made = _typed(_world.Currency, text, name, _world.currency)
    if "fixed" not in made._values:  # a coin without a promise follows the prices
        made._fast = lambda numbers, simple=made._fast: simple(numbers | {"fixed": 0.0})
    return made
