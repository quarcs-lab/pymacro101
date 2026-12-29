"""What a student types in a function of `pm.facts`: countries, years, and the form of the numbers."""

from __future__ import annotations

import re
from dataclasses import dataclass, field, replace
from functools import lru_cache

import numpy as np
import pandas as pd

from pymacro101.facts._countries import find, group_names, groups, listed, match, members, world
from pymacro101.facts._files import File
from pymacro101.facts._words import capital, numbers_of, suggest, the

FORMS = {  # what the student types, and what it is
    "level": "the numbers themselves", "growth": "growth in percent a year", "log": "a ratio scale, where equal distances are equal changes in percent. The table has natural logarithms",
    "index": "the first year is 100", "relative": "the United States is 100 in each year", "change": "the change from one year to the next",
}  # fmt: skip
FITS = {"amount": ("level", "growth", "log", "index", "relative"), "index": ("level", "growth", "log", "index"), "ratio": ("level", "change", "log", "index"), "rate": ("level", "change")}
WHY_NOT = {
    ("rate", "growth"): "these numbers ({what}) are percentages already, and the growth of a percentage is easy to misread. Their change in percentage points is clear",
    ("rate", "log"): "these numbers ({what}) are percentages. A percentage can be close to zero or below, and there a logarithm is no help",
    ("rate", "index"): "these numbers ({what}) are percentages. A percentage can be zero, so it is no good base for an index",
    ("rate", "relative"): "these numbers ({what}) are percentages. The one of the United States can be zero, so a ratio has no clear meaning",
    ("amount", "change"): "a change in {unit} grows with the size of the economy. Growth in percent compares countries and years",
    ("index", "change"): "an index has no unit of its own, so its change has no clear size. Growth in percent does",
    ("index", "relative"): "these numbers ({what}) are an index with its own base in each country, so the level does not compare countries",
    ("ratio", "growth"): "these numbers ({what}) are ratios already. Their change is easier to read than their growth",
    ("ratio", "relative"): "these numbers ({what}) are ratios already, so compare their level",
}  # fmt: skip
INSTEAD = {("rate", "growth"): "change", ("amount", "change"): "growth", ("index", "change"): "growth", ("index", "relative"): "index", ("ratio", "growth"): "change"}
WORDS_OF_FORM = {"levels": "level", "growth rate": "growth", "growth rates": "growth", "logs": "log", "logarithm": "log", "logarithms": "log", "ratio": "log", "ratio scale": "log", "indexes": "index", "changes": "change", "relative to the united states": "relative"}
BY = ("region", "income", "decade")
MOST = 0.8  # a file with so many members of a group is good enough, but every country that has a name in the call has to be there


@dataclass(frozen=True)
class What:
    """A variable of a topic."""

    column: str
    name: str  # inside a sentence: income per person
    unit: str  # percent of GDP
    files: tuple[File, ...]  # the first one is the file of the figure in the book, and the others have more countries
    kind: str = "rate"  # amount, index, ratio, or rate: it says which forms make sense
    money: bool = False
    note: str = ""  # what a reader has to know about the measure
    label: str = ""  # beside other variables in one graph: exports
    alone: dict[str, File] = field(default_factory=dict, hash=False)  # a country that has a better file of its own, when it is the only one
    about: dict[str, str] = field(default_factory=dict, hash=False)  # what a reader has to know about one country, when it is in the call
    after: str = ""  # after a number in this unit: " million"
    note_change: str = ""  # in the place of note with form="change", when note is about levels: a deficit is below zero, and a change below zero is something else

    @property
    def short(self) -> str:
        return self.label or self.name


@dataclass
class Who:
    """The countries of one call."""

    names: list[str]
    words: str = ""  # of a group: members of the OECD
    marked: str | None = None
    asked: list[str] = field(default_factory=list)  # each one was typed by its name
    added: bool = False  # the marked country is no member of the group


def who(country: str | None, countries: object, usual: list[str], table: pd.DataFrame) -> Who:
    here = {str(i).lower(): i for i in table.country.unique()}

    def one(name: object) -> str:
        """A name of this table, such as "Euro area", or of the library, such as "USA"."""
        return here[name.lower()] if isinstance(name, str) and name.lower() in here else find(name, world())

    if countries is None:
        names = [one(country)] if country is not None else list(usual)
        return Who(names, marked=names[0] if country is not None else None, asked=names)
    marked = None if country is None else one(country)
    if isinstance(countries, str):
        found = members(countries)  # "euro area" alone is the group, and in a list it is the whole area
        if found is not None and (countries.lower() not in here or sum(i.lower() in here for i in found[0]) >= 3):
            names, text = found
            return Who(list(dict.fromkeys([*names, *([marked] if marked else [])])), text, marked, [marked] if marked else [], marked is not None and marked not in names)
        if countries.lower() not in here and match(countries, world()) is None:
            hint = suggest(countries, [*group_names(), *world().country.unique()])
            known = f' The groups are: {listed(group_names())}. For other countries, write their names in square brackets: ["Peru", "Chile"].'
            raise ValueError(f"There is no country and no group {countries!r}.{hint or known}")
        countries = [countries]
    try:
        typed = list(countries)
    except TypeError:
        raise ValueError(f'countries needs a name, a group, or a list, such as ["Bolivia", "Japan"], and not {countries!r}.') from None
    if not typed:
        raise ValueError('Your list of countries is empty. Write at least one name, such as ["Bolivia"].')
    names, asked = [], []
    for i in typed:
        inside = members(i) if isinstance(i, str) and i.lower() not in here and match(i, world()) is None else None
        if inside:
            names += inside[0]
        else:
            names.append(one(i))
            asked.append(names[-1])
    return Who(list(dict.fromkeys([*names, *([marked] if marked else [])])), "", marked, [*asked, *([marked] if marked else [])])


def asked(country: object, countries: object, usual: list[str] | None = None) -> tuple[list[str], list[str]]:
    """The countries with a name in the call, and the members of its groups."""
    typed = list(usual or []) if countries is None and country is None else [] if countries is None else list(countries) if isinstance(countries, (list, tuple, set)) else []
    typed += [country] if country is not None else []
    names, group = [], []
    if isinstance(countries, str):
        inside = members(countries)
        group += inside[0] if inside else []
        typed += [] if inside else [countries]
    for i in typed:
        if isinstance(i, str):
            inside = members(i) if match(i, world()) is None else None
            group += inside[0] if inside else []
            names += [] if inside else [match(i, world()) or i]
    return names, group


@lru_cache(maxsize=1024)
def having(f: File, columns: tuple[str, ...]) -> frozenset[str]:
    """The countries with numbers in all of these columns, in small letters. A country can stand in a file without a number in a column."""
    here = tuple(i for i in columns if i in f.columns.values())
    if not here or not f.kept and getattr(f, "country", None) and not getattr(f, "plus", None):  # a file about one country, and no need to read it from the internet only for this
        return frozenset(i.lower() for i in f.names())
    t = f.table()
    good = [set(t.country[t[i].notna()]) for i in here]
    return frozenset(i.lower() for i in set.intersection(*good))


def choose(what: What, country: object, countries: object, usual: list[str] | None = None, start: object = None, end: object = None, columns: tuple[str, ...] = ()) -> File:
    """The first file that has every country with a name, most countries of a group, and the first year of the call. So the file of the book comes first.

    usual: the countries of the book, when the student chooses none. columns: the variables that the file needs. A start such as "2008-06" asks for months or quarters."""
    files = [f for f in what.files if set(columns) <= set(f.columns.values())] or list(what.files)
    if countries is None and country is None and (start is None or not usual):
        return what.alone.get(usual[0], files[0]) if usual and len(usual) == 1 else files[0]
    columns = columns or (what.column,)
    names, group = ([k.lower() for k in one] for one in asked(country, countries, usual))
    if len(names) == 1 and not group and (own := next((f for i, f in what.alone.items() if i.lower() == names[0] and set(columns) <= set(f.columns.values())), None)):
        return own
    months = any(isinstance(i, str) and not re.fullmatch(r"\s*\d{4}\s*", i) for i in (start, end))
    first = None if start is None else year_of("since", start)
    found: list[tuple[int, int]] = []
    late: list[tuple[int, int, File]] = []
    for n, f in enumerate(files):
        if not f.kept and any(i == len(names) and k >= len(group) / 2 for i, k in found) and not (late and late[0][0] > (first or 0)):  # a file of the library is enough, so no internet is needed
            found.append((-1, -1))
            continue
        here, poor = having(f, columns), {i.lower() for i in f.few}
        found.append((sum(i in here and i not in poor for i in names), sum(i in here for i in group)))
        if found[-1][0] == len(names) and found[-1][1] >= MOST * len(group):
            if first is None and not months:
                return f
            begins = _begins(f, columns, names, group)
            dated = isinstance(f.table().time.iloc[0], pd.Timestamp)
            if (first is None or begins <= first) and (dated or not months):
                return f
            late.append((begins, n, f))
    if late:
        return min(late, key=lambda i: i[:2])[2]
    most = max(i for i, _ in found)
    best = max(k for i, k in found if i == most)
    return next(f for f, (i, k) in zip(files, found, strict=True) if i == most and k >= MOST * best)


def _begins(f: File, columns: tuple[str, ...], names: list[str], group: list[str]) -> int:
    """The first year with numbers for all countries with a name, or for some countries of the group."""
    t = f.table()
    t = t.dropna(subset=[i for i in columns if i in t])
    first = t[t.country.str.lower().isin(names or group)].groupby("country").time.min()
    first = first.max() if names else first.min()
    return 9999 if pd.isna(first) else first.year if isinstance(first, pd.Timestamp) else int(first)


def everyone(files: tuple[File, ...]) -> list[str]:
    """All countries that a topic has in any of its files."""
    found: list[str] = []
    for f in files:
        try:
            found += f.names()
        except ConnectionError:
            continue
    return list(dict.fromkeys(found))


def no_numbers(what: What, names: list[str], own: list[str] | None = None) -> str:
    """Why a country has no numbers here, and which countries have some. own: the countries in the table of the student."""
    told = f"The data have no {numbers_of(what.name)} for {listed([the(i) for i in names[:3]])}{f' and {len(names) - 3} more countries' if len(names) > 3 else ''}."
    if own is not None:
        return f"{told} Your table has {listed([the(i) for i in own[:6]])}{' and others' if len(own) > 6 else ''}."
    if why := [what.about[i] for i in names if i in what.about]:
        return " ".join([told, *why])
    have = [i for i in everyone(what.files) if i not in names]
    alone = [i for i in names if any((f.kept or getattr(f, "country", None)) and i.lower() in having(f, (what.column,)) for f in what.files)]
    if alone and len(names) > 1:
        return f"{told} {capital(listed([the(i) for i in alone[:3]]))} {'has' if len(alone) == 1 else 'have'} only another kind of number for this topic, so see {'it' if len(alone) == 1 else 'each of them'} alone, with country={alone[0]!r}."
    if len(have) == 0:
        return told
    if len(have) == 1:
        return f"{told} These numbers are about {the(have[0])} alone. For another country, use your own table with data=."
    if len(have) <= 6:
        return f"{told} They have only {listed([the(i) for i in have])}."
    region = groups().set_index("country").region
    near = [i for i in have if region.get(i) == region.get(names[0])] if names and isinstance(region.get(names[0]), str) else []
    return f"{told} They have {len(have)} other countries, such as {listed([the(i) for i in list(dict.fromkeys([*near[:3], *have]))[:3]])}."


def in_file(what: What, f: File | None) -> What:
    """The variable with the unit of the file that it comes from."""
    name = "" if f is None else getattr(f, "name", "")
    if f is None or not (f.unit or f.kind or name):
        return what
    kind = f.kind or what.kind
    return replace(what, unit=f.unit or what.unit, kind=kind, money=what.money and kind == "amount", name=name or what.name, label=name and what.label and name or what.label)


def of_own(what: What) -> What:
    """The variable with the numbers of the student. Nobody knows in which dollars, or in which millions, they are."""
    if what.kind == "amount":
        return replace(what, unit="the unit of your table", money=False, after="")
    return replace(what, unit="index of your table") if what.kind == "index" else what


Time = int | pd.Timestamp


def time_of(name: str, v: object, last: bool = False) -> pd.Timestamp | None:
    """1990, "2008-06", or "2008 Q2". A year alone means its first month as a start, and its last day as an end."""
    if v is None:
        return None
    v = plain_year(v)
    if isinstance(v, (int, np.integer)) and not isinstance(v, bool):
        return pd.Timestamp(f"{v}-12-31" if last else f"{v}-01-01") if 1678 <= v <= 2261 else pd.Timestamp("1678-01-01" if v < 1678 else "2261-12-31")
    if isinstance(v, str):
        text = v.strip().upper()
        if found := re.fullmatch(r"(\d{4})[- ]?Q([1-4])", text):
            p = pd.Period(f"{found[1]}Q{found[2]}", "Q")
        elif re.fullmatch(r"\d{4}-\d{1,2}", text):
            p = pd.Period(text, "M")
        elif re.fullmatch(r"\d{4}", text):
            p = pd.Period(text, "Y")
        elif re.fullmatch(r"\d{4}-\d{1,2}-\d{1,2}", text):
            p = pd.Period(text, "D")
        else:
            p = None
        if p is not None:
            return (p.end_time if last else p.start_time).normalize()
    raise ValueError(f'{name} is a year, such as {name}=1990, or a month, such as {name}="2008-06", and not {v!r}.')


def year_of(name: str, v: object, last: bool = False) -> int | None:
    """The year of since=, until=, or year=: 1990, "1990", and "2008-06" are all fine."""
    if v is None:
        return None
    if isinstance(v, (float, np.floating)) and float(v).is_integer():
        return int(v)
    return int(v) if isinstance(v, (int, np.integer)) and not isinstance(v, bool) else time_of(name, v, last).year


def when(start: object, end: object) -> None:
    a, b = time_of("since", start), time_of("until", end, True)
    start, end = plain_year(start), plain_year(end)
    small = isinstance(start, (int, np.integer)) and isinstance(end, (int, np.integer))
    if start is not None and end is not None and (start >= end if small else a >= b):
        raise ValueError(f"since={start!r} needs to be earlier than until={end!r}. For one year, write year={end!r}.")


def plain_year(v: object) -> object:
    """"1990" is the year 1990, also in a list or in a period. Everything else stays as it is."""
    if isinstance(v, str):
        return int(v) if re.fullmatch(r"\s*\d{4}\s*", v) else v
    if isinstance(v, (float, np.floating)):
        return int(v) if float(v).is_integer() else v
    return type(v)(plain_year(i) for i in v) if type(v) in (list, tuple) else v


def years_of(typed: object) -> list[tuple[int, int]]:
    """year=2019 is one year, year=[2007, 2019] are two, and year=(2003, 2007) is the average of a period. A list can have both."""

    def whole(v: object) -> bool:
        return isinstance(v, (int, np.integer)) and not isinstance(v, bool)

    typed = plain_year(typed)
    if whole(typed):
        return [(int(typed), int(typed))]
    if isinstance(typed, tuple) and len(typed) == 2 and all(whole(v) for v in typed):
        if typed[0] >= typed[1]:
            raise ValueError(f"A period begins with its earlier year: year=({min(typed)}, {max(typed)}).")
        return [(int(typed[0]), int(typed[1]))]
    if isinstance(typed, (list, range, np.ndarray, pd.Series, pd.Index)) and len(typed):
        return [k for v in typed for k in years_of(v)]
    months = f' For months, write since="{typed}".' if isinstance(typed, str) and re.fullmatch(r"\d{4}-\d{1,2}", typed) else ""
    raise ValueError(f"year is one year, such as year=2019, a list, such as year=[2007, 2019], or a period in round brackets for its average, such as year=(2003, 2007). It is not {typed!r}.{months}")


def form_of(typed: object, what: What, allowed: tuple[str, ...] | None = None) -> str:
    """The form of the numbers. allowed: the forms that work in this function, when they are fewer than the ones that fit the variable."""
    here = [i for i in FITS[what.kind] if allowed is None or i in allowed] + [i for i in allowed or () if i not in FITS[what.kind]]
    word = "level" if typed is None else " ".join(str(typed).lower().replace("_", " ").split())
    word = WORDS_OF_FORM.get(word, word)
    if word not in FORMS:
        raise ValueError(f"There is no form {typed!r}.{suggest(word, here)} Here you can choose: {', '.join(here)}.")
    if word not in here:
        if (what.kind, word) not in WHY_NOT:
            raise ValueError(f"The form {word!r} does not work here. You can choose: {', '.join(here)}.")
        better = INSTEAD.get((what.kind, word), "level")
        raise ValueError(f'{capital(WHY_NOT[what.kind, word].format(what=what.name, unit=what.unit.split(",")[0]))}. Try form="{better if better in here else "level"}".')
    return word


def by_of(typed: object) -> str | None:
    if typed is None:
        return None
    word = str(typed).lower().replace("_", " ").removesuffix(" group").removesuffix("s")
    if word not in BY:
        raise ValueError(f'by is "region", "income", or "decade", and not {typed!r}.')
    return word


def without(names: list[str]) -> str:
    return f"Without data: {listed([the(i) for i in names[:8]])}{f', and {len(names) - 8} more' if len(names) > 8 else ''}." if names else ""


__all__ = ["BY", "FITS", "FORMS", "What", "Who", "asked", "by_of", "choose", "everyone", "form_of", "having", "in_file", "no_numbers", "of_own", "plain_year", "time_of", "when", "who", "without", "year_of", "years_of"]
