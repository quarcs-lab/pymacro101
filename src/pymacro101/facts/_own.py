"""A table of the student in a function of `pm.facts`."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from pymacro101.facts._ask import What
from pymacro101.facts._countries import match, world
from pymacro101.facts._words import the


def _own(table: object, country: str | None) -> pd.DataFrame:
    """The table of a student, with any columns. It needs a column country, or a column year."""
    if isinstance(table, (str, Path)):
        try:
            table = pd.read_csv(table)
        except (OSError, pd.errors.ParserError, UnicodeDecodeError) as wrong:
            raise ValueError(f"The file {str(table)!r} could not be read as a table: {wrong}. data= takes a table of pandas, or the name of a CSV file.") from None
    try:
        t = pd.DataFrame(table).copy()
    except (ValueError, TypeError):
        raise ValueError('data= needs a table, such as data={"country": ["Bolivia", "Peru"], "trust": [12, 10]}.') from None
    if t.index.name:
        t = t.reset_index()
    t.columns = [_plain(c) for c in t.columns]
    if not {"country", "year"} & set(t.columns):
        raise ValueError(f"Your table needs a column country, or a column year. It has: {', '.join(t.columns)}.")
    if "year" in t:
        year = pd.to_numeric(t.year, errors="coerce")
        if year.isna().any() or (year % 1 != 0).any():
            raise ValueError("The column year of your table needs whole numbers, such as 2023.")
        t["year"] = year.astype(int)
    if "country" in t:
        if (gone := t.country.isna() | (t.country.astype(str).str.strip() == "")).any():
            raise ValueError(f"Row {int(np.argmax(gone)) + 1} of your table has no country. Write its name, or leave out the row.")
        t["country"] = t.country.map(lambda i: match(i, world()) or str(i).strip())
    else:
        t["country"] = country or "My data"
    keys = [i for i in ("country", "year") if i in t]
    if t.duplicated(keys).any():
        one = t[t.duplicated(keys)].iloc[0]
        raise ValueError(f"Your table has more than one row for {the(one.country)}{f' in {one.year}' if 'year' in t else ''}. Keep one of them.")
    for c in [i for i in t if i not in ("country", "code", "year")]:
        if not pd.api.types.is_numeric_dtype(t[c]):
            as_numbers = pd.to_numeric(t[c], errors="coerce")  # "12" is a number too
            if as_numbers.notna().sum() == t[c].notna().sum():
                t[c] = as_numbers
        elif np.isinf(t[c].to_numpy(dtype=float, na_value=np.nan)).any():
            raise ValueError(f"The column {c} of your table has a number without an end. Correct it, or leave it empty.")
    return t


def _plain(name: object) -> str:
    return str(name).strip().lower().replace(" ", "_")


def own_table(data: object, country: str | None, whats: list[What], years: bool = True) -> pd.DataFrame:
    """The numbers of the student under the names of the topic. A table with one column of numbers needs no special name.
    years: False for a topic with one number for each country."""
    t = _own(data, country)
    if years and "year" not in t:
        raise ValueError(f"Your table needs a column year. It has: {', '.join(t.columns)}.")
    free = [c for c in t if c not in ("country", "code", "year")]
    if len(t.dropna(how="all", subset=free)) == 0:
        raise ValueError("Your table has no numbers.")
    if len(whats) == 1 and len(free) == 1:
        t = t.rename(columns={free[0]: whats[0].column})
    for w in whats:
        known = [w.column, w.name.replace(" ", "_"), w.short.replace(" ", "_")]
        found = next((c for c in known if c in t), None)
        if found is None:
            raise ValueError(f"Your table needs a column {w.column} for {w.name} ({w.unit}). It has: {', '.join(t.columns)}.")
        t = t.rename(columns={found: w.column})
        if not pd.api.types.is_numeric_dtype(t[w.column]):
            raise ValueError(f"The column {w.column} of your table has something that is not a number.")
        if w.kind in ("amount", "index") and (t[w.column] <= 0).any():
            raise ValueError(f"The column {w.column} has a number that is zero or below, and {w.name} is always above zero.")
    return t[["country", *(["year"] if "year" in t else []), *[w.column for w in whats]]].rename(columns={"year": "time"})


def small(t: pd.DataFrame, whats: list[What]) -> str:
    """A question about the unit: 5 percent is 5, and not 0.05."""
    for w in whats:
        v = t[w.column].dropna().abs()
        if w.unit.startswith("percent") and len(v) >= 3 and v.max() < 1:
            return f"Check the unit: all your numbers of {w.name} are below 1. The library counts in percent, so 5 percent is 5, and not 0.05."
    return ""


__all__ = ["own_table", "small"]
