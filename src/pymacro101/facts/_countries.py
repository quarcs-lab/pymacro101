"""The names of countries and of groups of countries: regions, income levels, and clubs such as the OECD.

A group has its members of today, also when the data are about earlier years.
"""

from __future__ import annotations

import unicodedata
from functools import lru_cache

import pandas as pd

from pymacro101._data import _file
from pymacro101.facts._words import capital, suggest, the

OWN = "your table"
SHORT = {  # other names of a country, without accents and without "the"
    "usa": "united states",
    "us": "united states",
    "united states of america": "united states",
    "uk": "united kingdom",
    "britain": "united kingdom",
    "great britain": "united kingdom",
    "korea": "south korea",
    "republic of korea": "south korea",
    "turkey": "turkiye",
    "vietnam": "viet nam",
    "brunei": "brunei darussalam",
    "saint vincent and the grenadines": "st. vincent and the grenadines",
    "czech republic": "czechia",
    "ivory coast": "cote d'ivoire",
    "burma": "myanmar",
    "holland": "netherlands",
    "swaziland": "eswatini",
    "cape verde": "cabo verde",
    "macedonia": "north macedonia",
    "east timor": "timor-leste",
    "macau": "macao",
    "naoero": "nauru",
    "eurozone": "euro area",
    "west bank and gaza": "palestine",
    "drc": "democratic republic of the congo",
    "uae": "united arab emirates",
    "state of palestine": "palestine",
    "russian federation": "russia",
    "viet nam": "vietnam",
    "dr congo": "democratic republic of the congo",
    "democratic republic of congo": "democratic republic of the congo",
    "republic of the congo": "congo",
}
FIRST_OECD = ("AUT", "BEL", "CAN", "DNK", "FRA", "DEU", "GRC", "ISL", "IRL", "ITA", "LUX", "NLD", "NOR", "PRT", "ESP", "SWE", "CHE", "TUR", "GBR", "USA")  # they signed the convention in 1960
CLUBS = {"oecd": "members of the OECD", "g7": "members of the G7", "g20": "members of the G20", "euro area": "members of the euro area"}
INCOMES = ("high income", "upper middle income", "lower middle income", "low income")
SOURCE = "World Bank, list of economies with their regions and income levels, CC BY 4.0"


@lru_cache
def groups() -> pd.DataFrame:
    """One row for each country: its region, its income level, and True for the clubs that it belongs to."""
    g = _file("groups.csv")
    known = pd.concat([_file(i)[["iso3", "country"]] for i in ("penn_110.csv", "world_bank.csv")]).drop_duplicates("iso3").set_index("iso3").country
    return g.assign(country=g.code.map(known).fillna(g.country))  # the names of the other tables of the library


def group_names() -> list[str]:
    """The names that a student can type, such as "OECD", "South Asia", or "low income"."""
    return ["all", "OECD", "G7", "G20", "euro area", "first members of the OECD", *sorted(groups().region.dropna().unique()), *INCOMES]


def members(name: object) -> tuple[list[str], str] | None:
    """The countries of a group, and how a sentence names them. None when it is no group."""
    if not isinstance(name, str):
        return None
    g, word = groups(), " ".join(name.lower().replace("&", "and").replace("_", " ").replace("-", " ").split())
    if word in ("all", "all countries", "world"):
        return list(g.country), "countries"
    word = {"eurozone": "euro area", "the euro area": "euro area", "latin america": "latin america and caribbean", "latin america and the caribbean": "latin america and caribbean", "subsaharan africa": "sub saharan africa"}.get(word, word)
    if word in CLUBS:
        return list(g[g["euro" if word == "euro area" else word]].country), CLUBS[word]
    if word in ("first members of the oecd", "oecd 1960", "oecd founders", "founders of the oecd"):
        return list(g[g.code.isin(FIRST_OECD)].country), "first members of the OECD"
    word = word.removesuffix(" countries")
    if word in INCOMES:
        return list(g[g.income == word.removesuffix(" income")].country), f"{word} countries"
    rows = g[g.region.str.lower().str.replace("-", " ") == word]
    return (list(rows.country), f"countries in {rows.region.iloc[0]}") if len(rows) else None


def world() -> pd.DataFrame:
    """Every country that the library knows, with its code."""
    return groups()


def _plain(name: str) -> str:
    """The Gambia becomes gambia, and Côte d'Ivoire becomes cote d'ivoire."""
    letters = unicodedata.normalize("NFKD", name.strip().lower().replace("\u2019", "'"))
    return "".join(c for c in letters if not unicodedata.combining(c)).removeprefix("the ")


def match(name: object, table: pd.DataFrame) -> str | None:
    every = table.drop_duplicates("country")
    word = _plain(str(name))
    word = SHORT.get(word, word)
    found = every.country[(every.country.map(_plain) == word) | (every.code == str(name).strip().upper())]
    return str(found.iloc[0]) if len(found) else None


def find(name: object, table: pd.DataFrame, names: list[str] | None = None, why: str = "") -> str:
    """The same, with an explanation when there is none."""
    if not isinstance(name, str):
        raise ValueError(f'A country needs one name in quotation marks, such as "Bolivia", and not {name!r}.')
    one = match(name, table) or match(name, world())
    if one is None:
        raise ValueError(f"There is no country {name!r} in the data.{suggest(name.strip(), [*table.country.unique(), *group_names()])}")
    if names is not None and one not in names:
        raise ValueError(f"{capital(the(one))} has no complete numbers{why}, so this graph leaves it out.")
    return one


def listed(parts: list[str]) -> str:
    """one, two, and three"""
    return " and ".join(parts) if len(parts) < 3 else f"{', '.join(parts[:-1])}, and {parts[-1]}"


def span(years: tuple[int, int]) -> str:
    return str(years[0]) if years[0] == years[1] else f"{years[0]} to {years[1]}"
