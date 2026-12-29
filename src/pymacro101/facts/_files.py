"""The tables behind the data functions. All of them are tables of this library, but the interest rates of central banks."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from functools import cache

import pandas as pd

from pymacro101 import _data
from pymacro101.facts._countries import groups


@dataclass(frozen=True, eq=False)
class File:
    """Some columns of a table: country, a year or a month, and the variables."""

    load: Callable[[], pd.DataFrame]
    columns: dict[str, str]  # a column of the table, and its name here
    source: str
    kept: bool = True  # False: the numbers are read from the internet, because their owner does not allow a copy
    few: tuple[str, ...] = ()  # countries with only a few years here
    note: str = ""  # what a reader has to know about these numbers
    last: str = ""  # what a reader has to know about the last year. It is said only when this year is in the answer
    shape: Callable[[pd.DataFrame], pd.DataFrame] | None = None
    country: str | None = None  # the whole table is about one country
    unit: str = ""
    kind: str = ""
    name: str = ""
    about: dict[str, str] = field(default_factory=dict)

    def names(self) -> list[str]:
        return [self.country] if self.country else list(self.table().country.unique())

    def table(self) -> pd.DataFrame:
        return _shaped(self)

    @property
    def said(self) -> str:
        return self.source

    @property
    def notes(self) -> str:
        return self.note

    def noted(self, columns: tuple[str, ...] | None = None) -> str:
        return self.note


@cache
def _shaped(f: File) -> pd.DataFrame:
    t = f.load().rename(columns={"iso3": "code"})
    if f.shape:
        t = f.shape(t)
    if "code" in t:  # one name for a country in all topics
        t = t.assign(country=t.code.map(groups().set_index("code").country).fillna(t.country))
    t = t.assign(time=pd.to_datetime(t["month"]) if "month" in t else t["year"].astype(int))
    t = t.rename(columns=f.columns)[["country", "time", *f.columns.values()]]
    return t.dropna(subset=list(f.columns.values()), how="all").reset_index(drop=True)


BANK = File(_data._bank, {i: i for i in ("consumption", "investment", "government", "exports", "imports", "inflation", "money_growth")}, _data.BANK)
INCOME = File(_data._income, {"income": "income"}, f"{_data.MADDISON}. {_data.PAPERS}")
PENN = File(_data._penn, {"output_millions": "output", "pop_millions": "population", "dollar_price": "dollar_price", "price_level": "price_level"}, _data.PENN)

__all__ = ["BANK", "INCOME", "PENN", "File"]
