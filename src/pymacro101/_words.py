"""Numbers and names, written for a person."""

from __future__ import annotations

import difflib
import math
import re
from collections.abc import Iterable
from decimal import ROUND_HALF_UP, Context, Decimal
from fractions import Fraction


def clean(value: float) -> float:
    """Take away the dust of computer arithmetic: 400.00000000000006 becomes 400.0."""
    number = float(f"{float(value):.12g}")
    return 0.0 if abs(number) < 1e-14 else number


def written(value: float) -> Decimal:
    """The number as a person writes it. A computer keeps 18.65 as 18.649999999999998, and this must not decide how it is rounded."""
    return Decimal(repr(clean(value)))


def near(value: float, places: int = 0) -> float:
    """The one rule for sentences, labels, and tables: a number exactly half way goes away from zero, as students learn it.

    18.85 becomes 18.9, 18.65 becomes 18.7, and −18.85 becomes −18.9.
    """
    if not abs(value) < 1e15:  # so large, or no number at all
        return value
    return float(written(value).quantize(Decimal(1).scaleb(-places), ROUND_HALF_UP)) + 0.0


def figures(value: float, digits: int) -> float:
    """The same rule for a number with so many digits: 1,234.5 becomes 1,235 with four of them."""
    if not math.isfinite(value):
        return value
    return float(Context(prec=digits, rounding=ROUND_HALF_UP).plus(written(value))) + 0.0


def stored(value: float, places: int = 2) -> float:
    """A number for the table of a graph, short, and safe to round again.

    A graph keeps few decimals, so that its page stays small, and a sentence then rounds to one decimal. 1.7466 would
    become 1.75, and then 1.8. So a number that is not exact never ends in 5, and never becomes a whole number: 1.747.
    """
    exact = clean(value)
    if exact != exact:
        return exact
    for n in range(places, 12):
        short = f"{written(exact).quantize(Decimal(1).scaleb(-n), ROUND_HALF_UP):f}".rstrip("0")
        if clean(short) == exact or short[-1] not in ".5":
            return clean(short)
    return exact


def nice(value: float) -> float:
    """The round number just below: 12 becomes 10, and 7 becomes 5."""
    if not value > 0:
        return 1.0
    ten = 10.0 ** math.floor(math.log10(value) + 1e-9)
    return clean(next(f * ten for f in (5, 2, 1) if f * ten <= value * (1 + 1e-9)))


def typed(value: float) -> str:
    """A number as a student types it: 1/3 and not 0.333333333333."""
    part = Fraction(value).limit_denominator(12)
    if part.denominator in (3, 6, 7, 9, 11, 12) and abs(float(part) - value) < 1e-9:
        return f"{part.numerator}/{part.denominator}"
    return f"{clean(value):.12g}"


def show(value: object, places: int | None = None) -> str:
    """Write a number for a person: 400, 2.67, or 0.167. With places=2, it is 400.00."""
    if isinstance(value, str):
        return value
    number = clean(value)  # type: ignore[arg-type]
    if number != number:
        return ""
    exact = written(number)  # 1.125 becomes 1.13, as students learn it
    if places is not None:
        return f"{exact.quantize(Decimal(1).scaleb(-places), ROUND_HALF_UP):,}".replace("-", "−")
    if abs(number) >= 1:
        text = f"{exact.quantize(Decimal('0.01'), ROUND_HALF_UP):,}"
    else:
        small = Context(prec=3, rounding=ROUND_HALF_UP).plus(exact) if abs(number) >= 1e-6 else Decimal(0)
        text = f"{small:f}"
    return text.rstrip("0").rstrip(".") if "." in text else text


def suggest(word: object, options: Iterable[str]) -> str:
    """A hint for a typing mistake, or an empty text."""
    by_small = {option.lower(): option for option in options}
    close = difflib.get_close_matches(str(word).lower(), by_small, n=1)
    return f" Did you mean {by_small[close[0]]!r}?" if close else ""


def capital(words: str) -> str:
    """Start with a capital letter and keep the rest."""
    return words[:1].upper() + words[1:]


def many(what: str) -> bool:
    """New tools fall, and the wage falls. The first noun decides: tools per person rise, and the price of tools rises."""
    first = re.split(r" (?:of|per|for|from|in|on|to|at|that|with|by|after|minus) ", f"{what} ")[0].split()
    return bool(first) and first[-1].endswith("s") and not first[-1].endswith(("ss", "us", "is", "ics", "news"))


def with_article(what: str) -> str:
    """the wage, the output gap, new tools, but only inflation"""
    return (
        what
        if many(what)
        or what in ("consumption", "investment")
        or what.startswith(("GDP", "what ", "how "))
        or what.startswith("inflation")
        and not what.startswith("inflation target")
        else f"the {what}"
    )


def the(name: str) -> str:
    """Some countries need an article inside a sentence: the United States."""
    needs = (
        "United ",
        "Netherlands",
        "Philippines",
        "Bahamas",
        "Gambia",
        "Maldives",
        "Dominican Republic",
        "Democratic Republic",
        "Central African",
    )
    if name == "Euro area":
        return "the euro area"
    return f"the {name}" if name.startswith(needs) else name


DOLLARS_SINCE = 2000  # Ecuador


def sucre(missing: str) -> str:
    """The Penn World Table has one dollar = 1 for Ecuador in every year, also when the country had its own money."""
    return f"Before {DOLLARS_SINCE}, the money of Ecuador was the sucre. The data count those years in dollars too, so {missing}."
