"""The learning group: you write the numbers and the equations in normal mathematics.

    islandia = pm.learn.production('''
        A = 2                    # productivity
        k = 8                    # tools per person
        y = A k^(1/3)            # income per person
    ''')
    islandia.steps()             # each equation with its numbers
    islandia.plot(x="k", y="y")  # the graph of your own equation
    islandia.check()             # do you agree with pm.production?
    islandia.python()            # the same calculation in Python

The function without `learn`, such as pm.production(A=2, k=8), gives the same results in one line.
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np

from pymacro101 import _equations as eq
from pymacro101._look import BLUE, GRAY, INK, dot, figure, line
from pymacro101._model import Model, clean, show
from pymacro101.models.production import Production
from pymacro101.models.production import production as fast_production

__all__ = ["model", "production"]


class LearningModel(Model):
    """A model made of typed lines. Make one with `pm.learn.production` or `pm.learn.model`."""

    def __init__(
        self,
        text: str,
        name: str,
        meaning: dict[str, str] | None = None,
        axes: tuple[tuple[str, str], ...] = (),
        fast: Callable | None = None,
    ):
        self.name = name
        self._words, self._axes, self._fast = meaning or {}, axes, fast
        self._read(text)

    def _read(self, text: str) -> None:
        self._lines = eq.read(text)
        self._numbers = {i: clean(v) for i, v in eq.numbers_of(self._lines).items()}
        # the words that the student types after # come first
        self.meaning = {x.name: x.meaning or self._words.get(x.name, "") for x in self._lines if x.name}
        self.inputs = tuple(self._numbers)
        self._solve_now()

    def _solve_now(self) -> None:
        found, _ = eq.solve(self._lines, self._numbers)
        self._values = {i: clean(found[i]) for i in self.meaning}

    def __getattr__(self, letter: str) -> float:
        # Python calls this only when it finds no other attribute with this name
        values = self.__dict__.get("_values", {})
        name = eq.GREEK.get(letter, letter)
        if name in values:
            return values[name]
        raise AttributeError(f"This model has no {letter!r}. It has: {', '.join(values)}.")

    def _letters(self) -> list[str]:
        return list(self.meaning)

    def _set(self, new: dict[str, float]) -> None:
        self._numbers = self._numbers | new
        self._solve_now()

    def _number(self, letter: str, value: object) -> float:
        """A typed model may also hold zero and negative numbers, such as a shock of -2."""
        try:
            return clean(float(value))  # type: ignore[arg-type]
        except (TypeError, ValueError):
            raise ValueError(f"{letter} has to be a number, not {value!r}.") from None

    def _text(self) -> str:
        typed = eq.numbers_of(self._lines)
        rows = []
        for x in self._lines:
            # a number that did not change stays as the student typed it, such as 1/3
            same = x.name not in self._numbers or clean(typed[x.name]) == self._numbers[x.name]
            row = eq.text(x) if same else f"{x.name} = {self._numbers[x.name]:.12g}"
            rows.append(row + (f"   # {x.meaning}" if x.meaning else ""))
        return "\n".join(rows)

    def change(self, line: str | None = None, name: str | None = None, **new: float):
        """A copy with another number or another equation. The first model stays as it is.

        islandia.change("A = 6")            a number, as you write it
        islandia.change("y = A k^(1/2)")    an equation
        islandia.change(A=6)                the short form for a number
        """
        if line is None:
            return super().change(name=name, **{eq.GREEK.get(i, i): v for i, v in new.items()})
        if new:
            raise ValueError("Write the change as a line or with a letter, but not both.")
        side = line.partition("=")[0].strip()
        old = self._text().splitlines()
        here = [
            i
            for i, x in enumerate(self._lines)
            if x.name and x.name == " ".join(eq.GREEK.get(w, w) for w in side.split())
        ]
        if not here:
            raise ValueError(f"The model has no line for {side}. It has lines for: {', '.join(self.meaning)}.")
        old[here[0]] = line if "#" in line else f"{line}   # {self.meaning[self._lines[here[0]].name or '']}"
        other = object.__new__(type(self))
        other.__dict__.update(self.__dict__)
        other._read("\n".join(old))
        other.name = name or f"{self.name}, {line.partition('#')[0].strip()}"
        return other

    def simulate(self, years: int | None = None, **values):
        """Many values of one letter, simulate(k=[1, 8, 27]), or many years, simulate(years=50)."""
        return super().simulate(years=years, **{eq.GREEK.get(i, i): v for i, v in values.items()})

    def _next_year(self):
        steps = eq.moves(self._lines)
        if not steps:
            raise ValueError(
                "This model has no time. Add an equation such as Δk = s y − d k, or use the values of one letter."
            )
        new = {i: self._values[j] + (self._values[i] if how == "add" else 0) for i, (how, j) in steps.items()}
        return super().change(name=self.name, **new)

    def plot(
        self, x: str | None = None, y: str | list[str] | None = None, slider: str | dict[str, list[float]] | None = None
    ):
        """Draw your own equation: plot(x="k", y="y").

        x: the letter on the horizontal axis. It has to be one of your numbers.
        y: a letter, or an expression such as "s y". Several of them go in square brackets.
        slider: a letter that you want to move with the mouse.
        """
        if x is None or y is None:
            choice = next(((a, b) for a, b in self._axes if a in self._numbers and b in self._values), None)
            if choice is None:
                raise ValueError('Say what stands on each axis, for example .plot(x="k", y="y").')
            x, y = x or choice[0], y or choice[1]
        x = eq.GREEK.get(x, x)
        if x not in self._numbers:
            raise ValueError(
                f"The horizontal axis needs one of your numbers: {', '.join(self._numbers)}. {x!r} is not one of them."
            )

        def draw(m: LearningModel):
            single = isinstance(y, str) and eq.GREEK.get(y, y) in m._values
            return (
                m._draw_curve(x, eq.GREEK.get(y, y))
                if single
                else m._draw_lines(x, [y] if isinstance(y, str) else list(y))
            )

        return draw(self) if slider is None else self._with_slider(draw, slider)

    def _draw_lines(self, x: str, sources: list[str]):
        """Several typed expressions in one graph, such as saving and wear."""
        trees = [
            eq.Reader(
                eq.split(s.translate(eq.TYPED), f"I cannot read  {s}\n"), set(self.meaning), f"I cannot read  {s}\n"
            ).whole()
            for s in sources
        ]
        here = self[x]
        to = max(1.8 * here, 1e-9)
        values = np.linspace(np.cbrt(to) / 200, np.cbrt(to), 200) ** 3
        models = [super(LearningModel, self).change(**{x: v}) for v in values]
        curves = [np.array([eq.calculate(t, m._values) for m in models]) for t in trees]
        low, high = min(c.min() for c in curves), max(c.max() for c in curves)
        words = [eq.write(t, "html") for t in trees]
        fig = figure(
            self.name,
            " &nbsp; and &nbsp; ".join(words),
            self._axis(x),
            "",
            xaxis_range=[0, to],
            yaxis_range=[min(0, 1.12 * low), 1.12 * high],
        )
        for t, w, curve, color in zip(trees, words, curves, (BLUE, GRAY, INK), strict=False):
            line(fig, values, curve, color, w, f"{x} = %{{x:.3~g}}<br>{w} = %{{y:.3~g}}")
            now = eq.calculate(t, self._values)
            dot(fig, here, now, "", color=color, hover=f"{x} = {show(here)}<br>{w} = {show(now)}")
        return fig

    def check(self) -> None:
        """Compare your equations with the model of the library, letter by letter."""
        if self._fast is None:
            raise ValueError("This is your own model, so the library has nothing to compare it with.")
        fast, good = self._fast(self._numbers), True
        for x in self._lines:
            if x.is_number or not x.name or not hasattr(fast, x.name):
                continue
            mine, right = self._values[x.name], fast[x.name]
            same = abs(mine - right) <= 1e-9 * max(1, abs(right))
            good &= same
            print(
                f"✓ {x.name} = {show(mine)}"
                if same
                else f"✗ {x.name} = {show(mine)}, but the library finds {show(right)}. Look again at: {eq.text(x)}"
            )
        print("You and the library agree." if good else "Change the line and run the cell again.")


def model(text: str, name: str = "My model") -> LearningModel:
    """Your own model, with any letters.

    Each line is a number (A = 2), an equation (y = A k^(1/3)), or a letter to find (P = ?).
    The words after # say what a letter means.
    """
    return LearningModel(text, name)


def production(text: str, name: str = "Islandia") -> LearningModel:
    """The production model, written by you: tools, people, and productivity become income.

    The numbers are A and k for one person, or A, K, and L for a whole economy.
    `.check()` compares your equations with pm.production.
    """

    def fast(numbers: dict[str, float]):
        return fast_production(name=name, **{i: v for i, v in numbers.items() if i in ("A", "k", "K", "L")})

    made = LearningModel(text, name, Production.meaning, axes=(("k", "y"), ("K", "Y")), fast=fast)
    if "A" not in made._numbers or not ("k" in made._numbers or {"K", "L"} <= set(made._numbers)):
        raise eq.EquationError(
            "The production model needs the numbers A and k, or the numbers A, K, and L. For example: A = 2 and k = 8."
        )
    if len(made._lines) == len(made._numbers):
        raise eq.EquationError("The model has numbers but no equation yet. Add one, for example: y = A k^(1/3)")
    return made
