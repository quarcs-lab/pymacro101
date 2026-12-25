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

from collections.abc import Callable

from pymacro101 import _equations as eq
from pymacro101._model import Model
from pymacro101.models import production as _production_module

__all__ = ["model", "production"]


def model(text: str, name: str = "My model") -> Model:
    """Your own model, with any letters.

    Each line is a number (A = 2), an equation (y = A k^(1/3)), or a letter to find (P = ?).
    The words after # say what a letter means. The graph gets a slider for each number.
    """
    return Model(text, name)


def _typed(kind: type[Model], text: str, name: str, fast: Callable, example: str) -> Model:
    """A model of the library, written by a student."""
    made = kind(text, name)
    made.only_positive = False
    made._fast = lambda numbers: fast(name=name, **{i: v for i, v in numbers.items() if i in kind.keywords})
    if len(made._lines) == len(made._numbers):
        raise eq.EquationError(f"The model has numbers but no equation yet. Add one, for example: {example}")
    return made


def production(text: str, name: str = "Islandia") -> Model:
    """The production model, written by you: tools, people, and productivity become income.

    The numbers are A and k for one person, or A, K, and L for a whole economy.
    `.check()` compares your equations with pm.production.
    """
    made = _typed(_production_module.Typed, text, name, _production_module.production, "y = A k^(1/3)")
    if "A" not in made._numbers or not ("k" in made._numbers or {"K", "L"} <= set(made._numbers)):
        raise eq.EquationError(
            "The production model needs the numbers A and k, or the numbers A, K, and L. For example: A = 2 and k = 8."
        )
    return made
