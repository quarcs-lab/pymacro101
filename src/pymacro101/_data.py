"""Real data, ready to use with one command."""

from __future__ import annotations

from functools import lru_cache
from importlib.resources import files

import numpy as np
import pandas as pd

YEAR = 2023
SMALLEST = 1  # million people
LEFT_OUT = {"VEN": "very high inflation broke its price data"}

PENN = "Penn World Table 11.0 (Feenstra, Inklaar, and Timmer 2015), CC BY 4.0"
TABLES = {
    "production": f"income (y) and tools (k) per person in {YEAR}, as shares of the United States",
    "penn": "output, capital, and population of 185 countries, 1970 to 2023",
}


@lru_cache
def _penn() -> pd.DataFrame:
    with (files("pymacro101") / "datasets" / "penn_110.csv").open(encoding="utf-8") as file:
        return pd.read_csv(file)


@lru_cache
def _production() -> pd.DataFrame:
    d = _penn()
    d = d[(d.year == YEAR) & (d.pop_millions >= SMALLEST) & ~d.iso3.isin(LEFT_OUT)]
    d = d.dropna(subset=["gdp_millions", "capital_millions"]).set_index("country")
    y, k = d.gdp_millions / d.pop_millions, d.capital_millions / d.pop_millions
    table = pd.DataFrame(
        {
            "code": d.iso3,
            "region": d.region,
            "y": y / y["United States"],
            "k": k / k["United States"],
        }
    )
    return table.sort_index()


def data(name: str | None = None) -> pd.DataFrame:
    """Load a table of real data.

    pm.data()              the list of tables
    pm.data("production")  the countries of the production model, one row for each country
    pm.data("penn")        the database behind it, for all years

    The source of a table is in `.attrs["source"]`.
    """
    if name is None:
        return pd.DataFrame({"table": TABLES.keys(), "what it holds": TABLES.values()}).set_index("table")
    from pymacro101._model import suggest

    if name not in TABLES:
        raise ValueError(f"There is no table {name!r}.{suggest(name, list(TABLES))} You can load: {', '.join(TABLES)}.")
    table = (_production() if name == "production" else _penn()).copy()
    table.attrs["source"] = PENN
    return table


def find_country(name: str) -> tuple[str, float, float]:
    """The name of a country in the data, its income, and its tools per person (United States = 1)."""
    from pymacro101._model import suggest

    d = _production()
    word = str(name).strip()
    match = d.index[(np.char.lower(d.index.to_numpy(str)) == word.lower()) | (d.code == word.upper())]
    if word.lower() in {"venezuela", "ven"}:
        raise ValueError("Venezuela is left out, because very high inflation broke its price data.")
    if len(match) == 0:
        raise ValueError(
            f"There is no country {name!r} in the data.{suggest(word, list(d.index))} "
            'pm.data("production") lists all of them.'
        )
    row = d.loc[match[0]]
    return match[0], float(row.y), float(row.k)
