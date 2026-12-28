"""Read equations in normal mathematical notation, calculate with them, and write them in other forms.

A model is a text with one line for each number and each equation, and # before the meaning of a letter:

    A = 2                            # productivity
    k = 8                            # tools per person
    y = A k^(1/3)                    # income per person

This file reads a small, fixed grammar. It never runs the text as a program. When a line can mean two things,
it stops and asks, and it never chooses alone.
"""

from __future__ import annotations

import keyword
import math
import re
import unicodedata
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

MOST = 5000  # characters in one model
LONGEST = 200  # numbers, words, and signs in one equation
DEEPEST = 40  # parentheses inside parentheses
GREEK = {
    "alpha": "α",
    "beta": "β",
    "gamma": "γ",
    "delta": "δ",
    "epsilon": "ε",
    "theta": "θ",
    "lambda": "λ",
    "mu": "μ",
    "pi": "π",
    "rho": "ρ",
    "sigma": "σ",
    "tau": "τ",
    "phi": "φ",
    "omega": "ω",
    "ell": "ℓ",
}
LATIN = {letter: word for word, letter in GREEK.items()}
FUNCTIONS: dict[str, Callable] = {"sqrt": math.sqrt, "ln": math.log, "exp": math.exp, "min": min, "max": max}
TYPED = str.maketrans(
    {"×": "*", "·": "*", "∙": "*", "⋅": "*", "−": "-", "–": "-", "÷": "/", "∆": "Δ", "≈": "=", "“": '"'}
)
TAKEN = {
    "np",
    "year",
    "month",
    "range",
    "print",
    "min",
    "max",
    "guess",
    "distance",
    "fsolve",
    "root",
    "solution",
}  # words that the Python program uses
FRACTIONS = {"½": "(1/2)", "⅓": "(1/3)", "⅔": "(2/3)", "¼": "(1/4)", "¾": "(3/4)", "⅕": "(1/5)", "⅖": "(2/5)"}
SMALL = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789")


class EquationError(ValueError):
    """A line that the library cannot read, or that can mean two things. The message says what to change."""


# 1. The parts of an equation ----------------------------------------------------------------


@dataclass(frozen=True)
class Number:
    text: str


@dataclass(frozen=True)
class Name:
    name: str


@dataclass(frozen=True)
class Minus:
    inside: object


@dataclass(frozen=True)
class Two:
    """left sign right. `spoken` is True for a multiplication sign that the student typed."""

    sign: str
    left: object
    right: object
    spoken: bool = True


@dataclass(frozen=True)
class Call:
    function: str
    parts: tuple


@dataclass(frozen=True)
class Line:
    """One line of a model. `name` is None when the left side is more than one letter, as in M V = P Y."""

    name: str | None
    left: object
    right: object  # None for a letter that the model has to find: P = ?
    meaning: str
    near: float | None = None  # where to look for the letter: k = ? near 5

    @property
    def is_number(self) -> bool:
        """True for A = 2 and v = 1/2, and False for y = A k."""
        return self.name is not None and self.right is not None and not letters_in(self.right)

    @property
    def is_open(self) -> bool:
        """True for P = ?"""
        return self.right is None


def letters_in(tree: object) -> set[str]:
    """All letters of an equation."""
    if isinstance(tree, Name):
        return {tree.name}
    if isinstance(tree, Minus):
        return letters_in(tree.inside)
    if isinstance(tree, Two):
        return letters_in(tree.left) | letters_in(tree.right)
    if isinstance(tree, Call):
        return set().union(*(letters_in(p) for p in tree.parts))
    return set()


def plain(tree: object) -> object:
    """The same tree as lists, words, and numbers, so that a web page can calculate with it."""
    if isinstance(tree, Number):
        return float(tree.text)
    if isinstance(tree, Name):
        return tree.name
    if isinstance(tree, Minus):
        return ["neg", plain(tree.inside)]
    if isinstance(tree, Call):
        return ["call", tree.function, [plain(p) for p in tree.parts]]
    assert isinstance(tree, Two)
    return [tree.sign, plain(tree.left), plain(tree.right)]


# 2. Reading ---------------------------------------------------------------------------------


@dataclass(frozen=True)
class Token:
    kind: str  # number, word, or sign
    text: str
    space: bool  # a space stands before it


def split(source: str, where: str) -> list[Token]:
    """Cut a line into numbers, words, and signs."""
    source = re.sub(r"[⁰¹²³⁴⁵⁶⁷⁸⁹]+", lambda m: "^" + m.group().translate(SMALL), source)
    source = re.sub(r"∛\s*(\([^()]*\)|[^\W\d_]\w*\*?|\d+)", r"(\1)^(1/3)", source)
    if "**" in source:
        raise EquationError(where + "Write a power with ^, as in k^(1/3).")
    tokens, at = [], 0
    pattern = re.compile(r"\s*(?:(?P<number>\d+(?:\.\d+)?|\.\d+)|(?P<word>[^\W\d_][^\W_]*)|(?P<sign>[-+*/^(),√]))")
    while at < len(source.rstrip()):
        found = pattern.match(source, at)
        if not found:
            sign = source[at:].strip()[0]
            hint = {
                "%": "Write a percentage without the sign, and use the same form in the whole model: 2 or 0.02.",
                "[": "Use round parentheses ( ).",
                "{": "Use round parentheses ( ).",
                "_": "Write a name without _, for example past π.",
            }
            raise EquationError(where + hint.get(sign, f"I do not know the sign {sign}."))
        kind = found.lastgroup or ""
        text, space = found.group(kind), found.start(kind) > at or at == 0
        at = found.end()
        if kind == "word":
            text = GREEK.get(text, text)
            if text == "Delta":
                text = "Δ"
            if tokens and tokens[-1].text == "Δ":  # Δ belongs to the letter after it
                text, space = "Δ" + text, tokens.pop().space
        if text == "*" and tokens and tokens[-1].kind == "word" and not space:
            after = source[at:]
            if re.match(r"\s*$|\s*[)/^,*]|\s+[-+]", after):  # k* is the resting point of k
                tokens[-1] = Token("word", tokens[-1].text + "*", tokens[-1].space)
                continue
            if re.match(r"[-+]|\s+[\w(√]", after):
                star = tokens[-1].text
                raise EquationError(
                    where
                    + f"{star}*{after[:2].rstrip()} can mean two things: the resting point {star}*, or {star} times something. "
                    f"Write × to multiply, or ({star}*) for the resting point."
                )
        tokens.append(Token(kind, text, space))
    if len(tokens) > LONGEST:
        raise EquationError("This equation is too long. Cut it into two lines.")
    if any(t.text == "Δ" for t in tokens):
        raise EquationError(where + "Δ needs a letter after it, as in Δk.")
    return tokens


class Reader:
    """Reads one side of one line. `names` are the names that have a line in the model."""

    def __init__(self, tokens: list[Token], names: set[str], where: str):
        self.tokens, self.names, self.where, self.at, self.deep = tokens, names, where, 0, 0

    def fail(self, words: str) -> EquationError:
        return EquationError(self.where + words)

    def next(self, ahead: int = 0) -> Token:
        spot = self.at + ahead
        return self.tokens[spot] if spot < len(self.tokens) else Token("end", "", False)

    def take(self) -> Token:
        token = self.next()
        self.at += 1
        return token

    def whole(self) -> object:
        tree = self.sum()
        if self.next().kind != "end":
            if self.next().text == ")":
                raise self.fail("There is one ) too many.")
            if self.next().text == ",":
                raise self.fail("Write 2.5 for two and a half. Write a large number without a comma, such as 2700.")
            raise self.fail(f"I cannot read the part that starts with {self.next().text}.")
        return tree

    def sum(self) -> object:
        tree = self.product()
        while self.next().text in ("+", "-"):
            sign = self.take().text
            tree = Two(sign, tree, self.product())
        return tree

    def product(self) -> object:
        tree, after_division = self.signed(), False
        while True:
            token = self.next()
            if token.text in ("*", "/"):
                self.take()
                tree, after_division = Two(token.text, tree, self.signed()), token.text == "/"
            elif token.kind in ("number", "word") or token.text in ("(", "√"):
                if token.kind == "number":
                    raise self.fail(f"Write × before the number {token.text}, or put the number first.")
                fraction = (
                    isinstance(tree, Two)
                    and tree.sign == "/"
                    and isinstance(tree.left, Number)
                    and isinstance(tree.right, Number)
                )
                if after_division and not (fraction and token.space):
                    top, below = text(tree.left), text(tree.right)
                    raise self.fail(
                        f"{top}/{below} {token.text} can mean two things. Write ({top}/{below}) × {token.text}, "
                        f"or put everything below the line in parentheses."
                    )
                tree, after_division = Two("*", tree, self.power(), spoken=False), False
            else:
                return tree

    def signed(self) -> object:
        if self.next().text == "-":
            self.take()
            return Minus(self.signed())
        if self.next().text == "+":
            self.take()
        return self.power()

    def power(self) -> object:
        base = self.atom()
        if self.next().text != "^":
            return base
        self.take()
        exponent = self.signed() if self.next().text == "-" else self.atom()
        if self.next().text == "^":
            raise self.fail("Two powers in a row can mean two things. Use parentheses.")
        top = exponent.inside if isinstance(exponent, Minus) else exponent
        if isinstance(top, Number) and self.next().text == "/" and self.next(1).kind == "number":
            b, e, d = text(base), text(exponent), self.next(1).text
            raise self.fail(
                f"{b}^{e}/{d} can mean two things. Write {b}^({e}/{d}) for the power {e}/{d}, or ({b}^{e})/{d} for a division."
            )
        return Two("^", base, exponent)

    def atom(self) -> object:
        token = self.next()
        if token.kind == "number":
            return Number(self.take().text)
        if token.kind == "word":
            if token.text in FUNCTIONS and token.text not in self.names:
                return self.call()
            return self.name()
        if token.text == "(":
            self.take()
            return self.inside()
        if token.text == "√":
            self.take()
            return Call("sqrt", (self.atom(),))
        if token.kind == "end":
            raise self.fail("Something is missing at the end of the equation.")
        raise self.fail(f"Something is missing before the sign {token.text}.")

    def inside(self) -> object:
        self.deep += 1
        if self.deep > DEEPEST:
            raise self.fail("There are too many parentheses inside each other.")
        tree = self.sum()
        if self.next().text == ",":
            raise self.fail("Write 2.5 for two and a half. Write a large number without a comma, such as 2700.")
        if self.take().text != ")":
            raise self.fail("One ) is missing.")
        self.deep -= 1
        return tree

    def call(self) -> object:
        function = self.take().text
        if self.take().text != "(":
            raise self.fail(f"{function} needs parentheses, as in {function}(k).")
        parts = [self.sum()]
        while self.next().text == ",":
            self.take()
            parts.append(self.sum())
        if self.take().text != ")":
            raise self.fail("One ) is missing.")
        if (function in ("min", "max")) != (len(parts) > 1):
            raise self.fail(f"{function} needs {'two numbers' if function in ('min', 'max') else 'one number'}.")
        return Call(function, tuple(parts))

    def name(self) -> object:
        """The longest name of the model that stands here. A name can have several words, such as past π."""
        words = []
        while self.next(len(words)).kind == "word":
            words.append(self.next(len(words)).text)
        for count in range(len(words), 0, -1):
            name = " ".join(words[:count])
            if name in self.names:
                if count > 1 and all(w in self.names for w in words[:count]):
                    raise self.fail(
                        f"{name} can mean two things: the name {name}, or {' times '.join(words[:count])}. Use × to multiply."
                    )
                self.at += count
                return Name(name)
        raise self.fail(self.unknown(words))

    def unknown(self, words: list[str]) -> str:
        """Say why a word is not known, with the most likely way out."""
        word = words[0]
        parts = split_into(word, self.names)
        if parts:
            return f"{word} is one name, and no line says what it is. For {' times '.join(parts)}, put a space between them: {' '.join(parts)}"
        for other in sorted(self.names):
            if other.lower() == word.lower():
                return f"No line says what {word} is. Did you mean {other}? Capital and small letters are different."
        if word == "past" and len(words) > 1:
            return f"No line says what past {words[1]} is. Add the number of last year, such as past {words[1]} = 2."
        return f"No line says what {word} is. Add a line such as {word} = 2, or {word} = ? to let the computer find it."


def split_into(word: str, names: set[str]) -> list[str]:
    """AK becomes A and K when both are names of the model."""
    if not word:
        return []
    for cut in range(len(word) - 1, 0, -1):
        if word[:cut] in names:
            rest = word[cut:]
            tail = [rest] if rest in names else split_into(rest, names)
            if tail:
                return [word[:cut], *tail]
    return []


def read(source: str) -> list[Line]:
    """Turn the text of a model into lines, in the order in which they stand."""
    if not isinstance(source, str):
        raise EquationError('Type the model as a text between quotation marks, such as "y = A k^(1/3)".')
    if len(source) > MOST:
        raise EquationError(f"This text is too long. A model has at most {MOST} characters.")
    rows, parts = [], []
    for row in source.splitlines():
        code, _, meaning = row.partition("#")
        code = unicodedata.normalize("NFC", code)
        for sign, words in FRACTIONS.items():
            code = code.replace(sign, words)
        # "A = 2, k = 8" is two lines
        several = re.split(r"[,;](?=[^=,;]*=)", code)
        parts += [(one.strip(), meaning if one is several[-1] else "") for one in several if one.strip()]
    for code, meaning in parts:
        where = f"I cannot read this line:  {code}\n"
        sides = code.translate(TYPED).split("=")
        if len(sides) != 2 or not sides[0].strip() or not sides[1].strip():
            raise EquationError(where + "Each line needs one = with something on both sides, as in y = A k^(1/3).")
        rows.append((where, split(sides[0], where), sides[1].strip(), meaning.strip()))
    if not rows:
        raise EquationError("The model is empty. Type at least one line, such as A = 2.")

    # first find all names, because an equation may use a letter of a later line
    single = {left[0].text for _, left, _, _ in rows if len(left) == 1 and left[0].kind == "word"}
    asks = any(right[:1] == "?" for _, _, right, _ in rows)  # with i = ?, the line x = 0 can follow x = a - b (R - r)
    names: dict[str, bool] = {}  # True when the line of the name is a plain number
    left_names: list[str | None] = []
    for where, left, right, _ in rows:
        words = [t.text for t in left]
        name = None
        if all(t.kind == "word" for t in left) and not (len(words) > 1 and all(w in single for w in words)):
            if len(words) > 1 and all(len(w) < 3 for w in words):
                raise EquationError(
                    where + f"No line says what {' and '.join(w for w in words if w not in single)} is."
                )
            name = " ".join(words)
            if name in FUNCTIONS or name in ("past", "next"):
                raise EquationError(where + f"{name} has a fixed meaning. Choose another name.")
            plain = bool(re.fullmatch(r"[-+]?[\d.,/ ()]+|\?.*", right))
            if name in names:
                if plain and (names[name] or right[:1] == "?" or not asks):
                    raise EquationError(where + f"{name} already has a line. Keep one of them.")
                name = None  # i = 5 and later i = R + π: the second line is one more condition
            else:
                names[name] = plain
        left_names.append(name)

    lines = []
    for (where, left, right, meaning), name in zip(rows, left_names, strict=True):
        tree: object = Name(name) if name else Reader(left, set(names), where).whole()
        find = re.fullmatch(r"\?(?:\s*near\s+(-?\d+(?:\.\d+)?))?", right)
        if find:
            if not name:
                raise EquationError(where + "The sign ? belongs to one letter, as in P = ?")
            lines.append(Line(name, tree, None, meaning, float(find[1]) if find[1] else None))
        elif re.fullmatch(r"\d{1,3}(,\d{3})+(\.\d+)?", right):
            raise EquationError(where + f"Write a large number without a comma: {right.replace(',', '')}")
        else:
            lines.append(Line(name, tree, Reader(split(right, where), set(names), where).whole(), meaning))
    _check_time(lines, set(names))
    return lines


def _check_time(lines: list[Line], names: set[str]) -> None:
    """A model with time needs a start."""
    for line in lines:
        name = line.name or ""
        if name.startswith("next ") and name[5:] not in names:
            raise EquationError(f"{name} needs a start. Add a line such as {name[5:]} = 1.")
        if name.startswith("past ") and not line.is_number:
            raise EquationError(f"{name} is the start of the model, so it has to be a number, such as {name} = 2.")
        if name.startswith("past ") and name[5:] not in names:
            raise EquationError(f"{name} needs an equation for this year. Add a line that starts with {name[5:]} =")


def moves(lines: list[Line]) -> dict[str, tuple[str, str]]:
    """How the model goes to the next year. For each letter that moves: "add" or "become", and which letter.

    Δk adds to k. next k becomes k. This year's π becomes past π.
    """
    names = {line.name for line in lines if line.name}
    starts = {line.name for line in lines if line.is_number}
    found = {}
    for name in sorted(names):
        if name[0] == "Δ" and name[1:] in starts:
            found[name[1:]] = ("add", name)
        elif name.startswith("next "):
            found[name[5:]] = ("become", name)
        elif name.startswith("past "):
            found[name] = ("become", name[5:])
    return found


# 3. Calculating -----------------------------------------------------------------------------


def calculate(tree: object, values: dict[str, float]) -> float:
    """The value of an equation. Every number is a decimal number."""
    if isinstance(tree, Number):
        return float(tree.text)
    if isinstance(tree, Name):
        return values[tree.name]
    if isinstance(tree, Minus):
        return -calculate(tree.inside, values)
    if isinstance(tree, Call):
        return float(FUNCTIONS[tree.function](*(calculate(p, values) for p in tree.parts)))
    assert isinstance(tree, Two)
    left, right = calculate(tree.left, values), calculate(tree.right, values)
    if tree.sign == "+":
        return left + right
    if tree.sign == "-":
        return left - right
    if tree.sign == "*":
        return left * right
    if tree.sign == "/":
        return left / right
    if left < 0 and not right.is_integer():
        raise ValueError("a power of a negative number")
    return left**right


def _side(line: Line, tree: object, values: dict[str, float]) -> float:
    try:
        return calculate(tree, values)
    except ZeroDivisionError:
        problem = "it divides by zero"
    except OverflowError:
        problem = "the result is too large"
    except ValueError:
        problem = "a power, root, or logarithm does not exist for these numbers"
    raise EquationError(f"I cannot calculate  {text(line)}  because {problem}.")


def solve(lines: list[Line], numbers: dict[str, float]) -> tuple[dict[str, float], list[list[Line]]]:
    """All values, and the equations in the order in which they were used.

    The order of the lines does not matter. When several lines are ready, the first one comes first. Equations that need each other, such as demand and supply, stand in
    one group, because they are solved together.
    """
    values, order = dict(numbers), []
    todo = [x for x in lines if not x.is_open and x.name not in values]
    while todo:
        ready = [
            x for x in todo if letters_in(x.right) <= values.keys() and (x.name or letters_in(x.left) <= values.keys())
        ][:1]
        for x in ready:
            if x.name:
                values[x.name] = _side(x, x.right, values)
            else:
                _check_equal(x, values)
            order.append([x])
        todo = [x for x in todo if x not in ready]
        if todo and not ready:
            group = _smallest_group(todo, values)
            values.update(
                _solve_together(group, values, {x.name: x.near for x in lines if x.name and x.near is not None})
            )
            order.append(group)
            todo = [x for x in todo if x not in group]
    missing = [x.name for x in lines if x.is_open and x.name not in values]
    if missing:
        raise EquationError(f"No equation helps to find {missing[0]}. Add one that uses it.")
    return values, order


def _check_equal(line: Line, values: dict[str, float]) -> None:
    """Every letter is known, so this line is a test. Small differences come from numbers that a student rounds."""
    left, right = _side(line, line.left, values), _side(line, line.right, values)
    if abs(left - right) > 0.005 * max(abs(left), abs(right), 1e-9):
        raise EquationError(
            f"This line does not hold with your numbers:  {text(line)}\n"
            f"The left side is {left:.4g} and the right side is {right:.4g}. Check it, and the lines that it uses."
        )


def numbers_of(lines: list[Line]) -> dict[str, float]:
    """The letters that have a plain number, such as A = 2."""
    return {x.name: _side(x, x.right, {}) for x in lines if x.is_number and x.name}


def _needs(line: Line, values: dict[str, float]) -> set[str]:
    return ({line.name} if line.name else letters_in(line.left)) | letters_in(line.right) - values.keys()


def _smallest_group(todo: list[Line], values: dict[str, float]) -> list[Line]:
    """The smallest set of equations with as many unknown letters as equations."""
    best: list[Line] = []
    for start in todo:
        group, unknown = [start], (_needs(start, values) - values.keys())
        while len(group) < len(unknown):
            more = [
                x
                for x in todo
                if x not in group and (x.name in unknown if x.name else (_needs(x, values) - values.keys()) & unknown)
            ]
            if not more:
                break
            more.sort(key=lambda x: len(_needs(x, values) - values.keys() - unknown))
            group.append(more[0])
            unknown |= _needs(more[0], values) - values.keys()
        if len(group) == len(unknown) and (not best or len(group) < len(best)):
            best = group
    if not best:
        unknown = sorted(set().union(*(_needs(x, values) for x in todo)) - values.keys())
        raise EquationError(
            f"The model has {len(unknown)} unknown letters ({', '.join(unknown)}) but only {len(todo)} {'equation' if len(todo) == 1 else 'equations'} for them."
        )
    return best


def _solve_together(group: list[Line], values: dict[str, float], near: dict[str, float]) -> dict[str, float]:
    """The numbers for which every equation of the group holds. With two answers, stop and ask."""
    names = sorted(set().union(*(_needs(x, values) for x in group)) - values.keys())
    if near.keys() & set(names):
        starts = [[near.get(n, 1.0) for n in names]]
    else:
        starts = [[number] * len(names) for number in (1.0, -1.0, 0.01, 30.0)]
    answers: list[np.ndarray] = []
    for start in starts:
        found = newton(group, names, values, np.array(start))
        if found is not None and not any(np.allclose(found, a, rtol=1e-5, atol=1e-7) for a in answers):
            answers.append(found)
    who = " and ".join(names)
    if not answers:
        raise EquationError(f"I found no answer for {who}. Check the equations that connect them.")
    if len(answers) > 1:
        some = " or ".join(f"{a[0]:.4g}" for a in sorted(answers, key=lambda a: a[0]))
        raise EquationError(
            f"More than one answer is possible for {names[0]}: {some}. Say where to look, such as {names[0]} = ? near {max(a[0] for a in answers):.4g}"
        )
    return dict(zip(names, answers[0].tolist(), strict=True))


def newton(group: list[Line], names: list[str], values: dict[str, float], guess: np.ndarray) -> np.ndarray | None:
    """Newton's method: exact in one step for straight lines, and quick for curves."""

    def distance(guess: np.ndarray) -> np.ndarray:
        now = values | dict(zip(names, guess.tolist(), strict=True))
        return np.array([_side(x, x.right, now) - _side(x, x.left, now) for x in group])

    try:
        for _ in range(60):
            error = distance(guess)
            if np.abs(error).max() < 1e-12 * max(1.0, np.abs(guess).max()):
                break
            step = 1e-6 * np.maximum(1.0, np.abs(guess))
            unit = np.eye(len(names))
            slope = np.column_stack(
                [(distance(guess + step * u) - distance(guess - step * u)) / (2 * step[i]) for i, u in enumerate(unit)]
            )
            guess = guess - np.linalg.solve(slope, error)
        if np.isfinite(guess).all() and np.abs(distance(guess)).max() < 1e-9 * max(1.0, np.abs(guess).max()):
            return guess
    except (np.linalg.LinAlgError, EquationError):
        pass
    return None


# 4. Writing: the same equation as text, as LaTeX, for a graph, and as Python ------------------

STRENGTH = {"+": 1, "-": 1, "*": 2, "/": 2, "^": 4}


def _strength(tree: object) -> int:
    if isinstance(tree, Two):
        return STRENGTH[tree.sign]
    return 3 if isinstance(tree, Minus) else 5


def _starts_with_number(tree: object) -> bool:
    while isinstance(tree, Two):
        tree = tree.left
    return isinstance(tree, (Number, Minus))


def write(tree: object, style: str, numbers: dict[str, str] | None = None) -> str:
    """Write an equation. With `numbers`, the numbers stand in the place of the letters."""
    if isinstance(tree, Line):
        return f"{write(tree.left, style, numbers)} = {_question(tree) if tree.right is None else write(tree.right, style, numbers)}"

    def part(inside: object, least: int) -> str:
        words = write(inside, style, numbers)
        negative = isinstance(inside, Name) and numbers is not None and numbers.get(inside.name, "").startswith("-")
        if _strength(inside) >= least and not negative:
            return words
        return rf"\left({words}\right)" if style == "latex" else f"({words})"

    if isinstance(tree, Number):
        return tree.text
    if isinstance(tree, Name):
        if numbers is not None and tree.name in numbers:
            return numbers[tree.name].replace("-", "−" if style in ("text", "html") else "-")
        return _write_name(tree.name, style)
    if isinstance(tree, Minus):
        return ("-" if style in ("latex", "python") else "−") + part(tree.inside, 3)
    if isinstance(tree, Call):
        if style == "latex" and tree.function == "sqrt":
            return rf"\sqrt{{{write(tree.parts[0], style, numbers)}}}"
        before = {"latex": "\\", "python": "np." if tree.function not in ("min", "max") else ""}.get(style, "")
        name = "log" if style == "python" and tree.function == "ln" else tree.function
        return f"{before}{name}({', '.join(write(p, style, numbers) for p in tree.parts)})"
    assert isinstance(tree, Two)
    sign = tree.sign
    if sign == "^":
        base = part(tree.left, 5)
        if isinstance(tree.left, Name) and tree.left.name.endswith("*") and style != "python" and not numbers:
            base = f"({base})"
        if style == "python":
            return f"{base} ** {part(tree.right, 5)}"
        if style == "text":
            return f"{base}^{part(tree.right, 5)}"
        small = write(tree.right, "text", numbers)
        if style == "latex":
            small = "".join(f"\\{LATIN[c]} " if c in LATIN else c for c in small)
        return (
            f"{base}^{{{small.replace('−', '-')}}}"
            if style == "latex"
            else f"{base}<sup>{small.replace(' / ', '/')}</sup>"
        )
    if sign == "/":
        if style == "latex":
            if (
                isinstance(tree.left, Two)
                and tree.left.sign == "*"
                and isinstance(tree.left.left, Two)
                and tree.left.left.sign == "/"
            ):
                # 1/3 × Y / K looks best as two fractions side by side
                return write(Two("*", tree.left.left, Two("/", tree.left.right, tree.right)), style, numbers)
            return rf"\frac{{{write(tree.left, style, numbers)}}}{{{write(tree.right, style, numbers)}}}"
        both = isinstance(tree.left, Number) and isinstance(tree.right, Number) and style != "python"
        return f"{part(tree.left, 2)}{'/' if both else ' / '}{part(tree.right, 3)}"
    if sign == "*":
        left, right = part(tree.left, 2), part(tree.right, 3 if style != "latex" else 2)
        fraction = isinstance(tree.left, Two) and tree.left.sign == "/"
        if fraction and not tree.spoken and style in ("text", "html") and not isinstance(tree.left.left, Number):
            left = f"({left})"
        loud = tree.spoken or _starts_with_number(tree.right)
        if numbers is not None and not loud:  # s y becomes 0.2 × 4, and a page can ask for a mark at this place
            loud = numbers.get("×", True)
        between = {"python": " * ", "latex": r" \times " if loud else r"\, "}.get(style, loud if isinstance(loud, str) else " × " if loud else " ")  # fmt: skip
        return left + between + right
    minus = "-" if style in ("latex", "python") else "−"
    return f"{write(tree.left, style, numbers)} {'+' if sign == '+' else minus} {part(tree.right, 1 if sign == '+' else 2)}"


def _write_name(name: str, style: str) -> str:
    if style in ("text", "html"):
        return name
    words = []
    for word in name.split(" "):
        change, word = word.startswith("Δ"), word.removeprefix("Δ")
        star, word = word.endswith("*"), word.removesuffix("*")
        latin = LATIN.get(word, word)
        if style == "python":
            words.append(("change_" if change else "") + latin + ("_star" if star else ""))
            continue
        split_word = re.fullmatch(r"([^\W\d])(\d+)", word)
        shown = "\\" + latin if word in LATIN else f"{split_word[1]}_{{{split_word[2]}}}" if split_word else word
        if len(word) > 1 and not split_word:
            shown = rf"\mathit{{{word}}}" if word.isupper() else rf"\text{{{word}}}"
        words.append((r"\Delta " if change else "") + shown + ("^*" if star else ""))
    if style == "python":
        name = "_".join(words)
        return name + "_" if keyword.iskeyword(name) or name in TAKEN else name
    return r"\ ".join(words)


def _question(line: Line) -> str:
    return "?" if line.near is None else f"? near {line.near:g}"


def text(tree: object) -> str:
    """An equation as a student would type it."""
    return write(tree, "text")


ALWAYS = 9999  # the last year of a change that stays


def python(
    lines: list[Line],
    numbers: dict[str, float],
    show: Callable[[float], str],
    years: int,
    plan: dict | None = None,
    unit: str = "year",
) -> str:
    """The Python program that does the same calculation. A plan names the years in which a shock comes."""
    found, order = solve([x for x in lines if not (x.name or "").startswith("next ")], numbers)
    later = [x for x in lines if (x.name or "").startswith("next ")]
    code: list[tuple[str, str]] = []
    needs_solver = False
    timed: list[tuple[str, str]] = []
    for x in lines:
        shock = (plan or {}).get(x.name)
        if shock and numbers[x.name] != shock["rest"]:
            last = shock["last"]
            until = _write_name(last, "python") if isinstance(last, str) else str(last)
            when = (
                f"{unit} == {last}"
                if last == shock["first"]
                else f"{unit} >= {shock['first']}"
                if last == ALWAYS
                else f"{shock['first']} <= {unit} <= {until}"
            )
            size = show(numbers[x.name])
            timed.append((f"{_write_name(x.name, 'python')} = {size} if {when} else {show(shock['rest'])}", x.meaning))
        elif x.name in numbers:
            code.append((f"{_write_name(x.name, 'python')} = {show(numbers[x.name])}", x.meaning))
    body: list[tuple[str, str]] = []
    for group in [*order, *([x] for x in later)]:
        if len(group) == 1 and group[0].name:
            body.append((write(group[0], "python"), group[0].meaning))
        elif all(
            letters_in(x.left) | letters_in(x.right) <= {y.name for y in lines if not y.is_open} and not x.name
            for x in group
        ):
            x = group[0]  # every letter is known, so this line is a test
            body.append((f"print({write(x.left, 'python')}, {write(x.right, 'python')})", "both sides are equal"))
        else:
            needs_solver = True
            known = set(numbers) | {x.name for done in order[: order.index(group)] for x in done}
            names = sorted(
                set().union(*(({x.name} if x.name else letters_in(x.left)) | letters_in(x.right) for x in group))
                - known
            )
            words = ", ".join(_write_name(n, "python") for n in names)
            body.append(("def distance(guess):", "zero when every equation holds"))
            body.append((f"    {words}{',' if len(names) == 1 else ''} = guess", ""))
            body.append(
                (
                    "    return ["
                    + ", ".join(f"{write(x.left, 'python')} - ({write(x.right, 'python')})" for x in group)
                    + "]",
                    "",
                )
            )
            seed = "[" + ", ".join(show(found[n]) for n in names) + "]"
            body += [
                (f"solution = root(distance, {seed}, method='lm')", "start near the answer selected by the model"),
                ("if not solution.success or not np.isfinite(solution.x).all() or not np.allclose(distance(solution.x), 0, rtol=0, atol=1e-8 * max(1, np.max(np.abs(solution.x)))):", ""),
                (f"    raise ValueError('Could not solve for {words}. Check the equations and the starting values.')", ""),
                (f"{words}{',' if len(names) == 1 else ''} = solution.x", "solve them together"),
            ]
    needs_numpy = any("np." in c for c, _ in body)
    steps = moves(lines)
    if steps:
        body = [("    " + c, m) for c, m in [*timed, *body]]
        code.append((f"for {unit} in range({years + 1}):", f"from {unit} 0 through {unit} {years}"))
        code += body
        code.append((f"    if {unit} < {years}:", "advance only before the final period"))
        for letter, (how, through) in steps.items():
            now, then = _write_name(letter, "python"), _write_name(through, "python")
            code.append(
                (f"        {now} = {now} + {then}" if how == "add" else f"        {now} = {then}", f"go to the next {unit}")
            )
    else:
        code += body
    top = (["import numpy as np"] if needs_numpy else []) + (
        ["from scipy.optimize import root"] if needs_solver else []
    )
    wide = min(48, max(len(c) for c, m in code if m) if any(m for _, m in code) else 0)
    rows = [f"{c:<{wide}}  # {m}" if m else c for c, m in code]
    return "\n".join([*top, *([""] if top else []), *rows])
