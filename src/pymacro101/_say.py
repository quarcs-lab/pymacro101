"""Sentences about results. A number alone teaches little, so each sentence says what it means for the island."""

from __future__ import annotations

from pymacro101._live import calc, if_positive, words

SMALL = 0.0005


def minus(x: object) -> dict:
    return calc("*", x, -1)


def percent(x: object) -> dict:
    """0.6 becomes 60."""
    return calc("*", x, 100)


def tenth(x: object) -> dict:
    """One decimal place is enough inside a sentence: 5.3 and not 5.26."""
    return calc("/", calc("round", calc("*", x, 10)), 10)


def hundredth(x: object) -> dict:
    return calc("/", calc("round", calc("*", x, 100)), 100)


def goes(d, what: str, now: object, start: object, unit: str = "") -> dict:
    """the wage falls from 6 to 5"""
    if d.named:
        return words(f"{what} is ", now, f"{unit} instead of ", start, unit)
    change, small = calc("-", now, start), calc("*", calc("+", calc("size", start), 1), SMALL)
    return if_positive(
        calc("-", change, small),
        words(f"{what} rises from ", start, " to ", now, unit),
        if_positive(
            calc("-", minus(change), small),
            words(f"{what} falls from ", start, " to ", now, unit),
            words(f"{what} stays at ", now, unit),
        ),
    )


def output(d, x: object) -> dict:
    """The output gap in words. 0.01 percent is only the dust of a rounded number, such as R = 2.33."""
    dust = calc("-", 0.015, calc("size", x))
    near = calc("-", calc("size", x), SMALL)
    almost = if_positive(near, words(d.place(), " produces almost exactly its normal output"), "")
    told = if_positive(
        calc("-", x, SMALL),
        words(d.place(), " produces ", x, " percent more than normal"),
        if_positive(
            calc("-", minus(x), SMALL),
            words(d.place(), " produces ", minus(x), " percent less than normal"),
            words(d.place(), " produces its normal output"),
        ),
    )
    return if_positive(dust, if_positive(near, almost, told), told)


def point_years(x: object) -> dict:
    """1 percentage-point year, 6 percentage-point years: one point of the gap for one year counts as one."""
    one = calc("-", 0.05, calc("size", calc("-", x, 1)))
    return words(tenth(x), " percentage-point year", if_positive(one, "", "s"))


def mixed(gaps: object) -> dict:
    """In a sum with bad and good years, the good ones count against the bad ones. The reader has to know this."""
    good = calc("sum", calc("most", gaps, 0))
    return if_positive(calc("-", good, 0.05), " Good years are taken off this sum.")


def total(gaps: object, years: int, path: bool = False) -> dict:
    """The sum of all output gaps: the cumulative shortfall, in percentage-point years, when bad years weigh more.

    With path, the numbers are distances from the path without the shock. They are no output gaps, so they have no such name.
    """
    below = "output is below its old path by " if path else "the cumulative shortfall is "
    above = "its old path" if path else "normal"
    add, size = calc("sum", gaps), calc("sum", calc("size", gaps))
    return if_positive(
        calc("-", size, 0.0005),
        if_positive(
            calc("-", add, 0.05),
            words(f"In {years} years together, output is above {above} by ", point_years(add), "."),
            if_positive(
                calc("-", minus(add), 0.05),
                words(f"In {years} years together, {below}", point_years(minus(add)), ".", mixed(gaps)),
                f"In {years} years together, the good years and the bad years cancel out.",
            ),
        ),
        "",
    )


def compared(what: str, now: object, start: object) -> dict:
    """income is 11 percent higher"""
    change = calc("*", calc("-", calc("/", now, start), 1), 100)
    return if_positive(
        calc("-", change, 0.05),
        words(f"{what} is ", tenth(change), " percent higher"),
        if_positive(
            calc("-", minus(change), 0.05),
            words(f"{what} is ", tenth(minus(change)), " percent lower"),
            f"{what} is the same",
        ),
    )
