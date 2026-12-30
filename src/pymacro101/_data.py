"""Real data, ready to use with one command."""

from __future__ import annotations

import time
from collections.abc import Callable
from functools import lru_cache
from importlib.resources import files
from urllib.request import urlopen

import numpy as np
import pandas as pd

from pymacro101._words import clean

YEAR = 2023
SMALLEST = 1  # million people
LEFT_OUT = {"VEN": "very high inflation broke its price data"}

PENN = "Penn World Table 11.0 (Feenstra, Inklaar, and Timmer 2015), CC BY 4.0"
BANK = "World Development Indicators, World Bank, CC BY 4.0"
MADDISON = "Maddison Project Database 2023 (Bolt and van Zanden 2025), CC BY 4.0"
RESEARCH = "World Development Indicators, World Bank, from the UNESCO Institute for Statistics, CC BY 4.0"
WORK = "World Development Indicators, World Bank, from estimates of the International Labour Organization, CC BY 4.0"
FISCAL = (
    "World Bank, A Cross-Country Database of Fiscal Space (Kose, Kurlat, Ohnsorge, and Sugawara 2022), "
    "Fall 2026 version, CC BY 4.0"
)
CRISES = (
    "Global Financial Development Database, September 2022, World Bank, from the list of Laeven and Valencia, CC BY 4.0"
)
RATES = (
    "Bank for International Settlements (BIS), central bank policy rates; for the United States, "
    "Board of Governors of the Federal Reserve System, effective federal funds rate"
)
READ = "The rates come from the public files of the book Macro 102. They are not a part of this library, and the BIS has its own terms of use"
RATES_AT = (  # the same file at two places, because one of them can be busy when a whole class opens it
    "https://raw.githubusercontent.com/quarcs-lab/macro102-site/54d0999aa0e8e5dae9bc2c8fa568dcefc96e19a4/data/ch12/policy_rates_monthly.csv",
    "https://cdn.jsdelivr.net/gh/quarcs-lab/macro102-site@54d0999aa0e8e5dae9bc2c8fa568dcefc96e19a4/data/ch12/policy_rates_monthly.csv",
)
WAITS = (0, 1, 3, 6)  # seconds before each round
PAPERS = "The original papers for each country are in the source sheet of the database: doi.org/10.34894/INZBF2"


@lru_cache
def _file(name: str) -> pd.DataFrame:
    with (files("pymacro101") / "datasets" / name).open(encoding="utf-8") as file:
        d = pd.read_csv(file)
    if "country" in d:
        d["country"] = d.country.replace("Turkey", "Türkiye")  # the name that the country asks for
    return d


def _penn() -> pd.DataFrame:
    return _file("penn_110.csv")


def _bank() -> pd.DataFrame:
    return _file("world_bank.csv")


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


@lru_cache
def _spending() -> pd.DataFrame:
    d = _bank().dropna(subset=["consumption", "investment", "government", "exports", "imports"])
    parts = {"consumption": "C", "investment": "I", "government": "G"}
    return _by_country(d.rename(columns=parts)[["country", "iso3", "year", *parts.values(), "exports", "imports"]])


@lru_cache
def _trade() -> pd.DataFrame:
    """Exports, imports, investment, and what this means for saving. Norway has ten more years, from before 1980."""
    d = pd.concat([_file("norway_1970s.csv"), _bank()]).dropna(subset=["exports", "imports"])
    d = d.assign(saving=(d.investment + d.exports - d.imports).map(clean))
    return _by_country(d[["country", "iso3", "year", "exports", "imports", "investment", "saving"]])


def _bolivia() -> pd.DataFrame:
    """The growth of money in Bolivia before 1990, from the amount of money at the end of each year."""
    d = _file("money_bolivia.csv").sort_values("year")
    return d.assign(older=(100 * d.broad_money.pct_change()).map(clean))[["iso3", "year", "older"]]


@lru_cache
def _interest() -> pd.DataFrame:
    """What banks pay on savings, beside inflation."""
    d = _file("deposit_rates.csv").merge(_bank()[["iso3", "year", "inflation"]].dropna(), on=["iso3", "year"])
    return _by_country(d)


@lru_cache
def _money() -> pd.DataFrame:
    d = _bank().merge(_bolivia(), on=["iso3", "year"], how="left")
    d["money_growth"] = d.money_growth.fillna(d.older)
    d = d.dropna(subset=["money_growth", "inflation"])
    return _by_country(d[["country", "iso3", "year", "money_growth", "inflation"]])


@lru_cache
def _prices() -> pd.DataFrame:
    d = _bank().dropna(subset=["inflation"])
    return _by_country(d[["country", "iso3", "year", "inflation"]])


@lru_cache
def _growth() -> pd.DataFrame:
    """Growth of real output and of its prices, for countries without a break in the series."""
    return _by_country(_file("growth_prices.csv"))


@lru_cache
def _dollars() -> pd.DataFrame:
    return _by_country(_file("income_prices.csv"))


@lru_cache
def _output() -> pd.DataFrame:
    d = _penn()
    d = d.assign(output=d.output_millions / 1000)
    return _by_country(d[["country", "iso3", "year", "output"]])


@lru_cache
def _currency() -> pd.DataFrame:
    """The price of a dollar and the price level since 1970. Inflation begins in 1980."""
    prices = _bank()[["iso3", "year", "inflation"]].dropna()
    d = _penn()[["country", "iso3", "year", "dollar_price", "price_level"]]
    return _by_country(d.merge(prices, how="left", on=["iso3", "year"]))


@lru_cache
def _income() -> pd.DataFrame:
    return _by_country(_file("maddison_2023.csv")[["country", "iso3", "year", "income"]])


@lru_cache
def _researchers() -> pd.DataFrame:
    """Researchers beside income and its growth, for the countries with at least one million people."""
    d = _file("researchers.csv")
    d = d[d.pop_millions >= SMALLEST].rename(columns={"iso3": "code"}).set_index("code")
    income = _income().pivot(index="year", columns="code", values="income").loc[[2000, 2022]].T.dropna()
    d["researchers"], d["income"] = d.per_million / 1000, income[2022]
    d["growth"] = 100 * ((income[2022] / income[2000]) ** (1 / 22) - 1)
    d = d.dropna().reset_index().sort_values("country", ignore_index=True)
    return d[["country", "code", "researchers", "income", "growth"]]


@lru_cache
def _jobs() -> pd.DataFrame:
    """Unemployment and work for oneself beside income, for the countries of the production model."""
    d = _file("jobs_2023.csv").set_index("iso3")
    income = _production().reset_index().rename(columns={"y": "income"})
    d = income.join(d[["unemployment", "self_employed"]], on="code").dropna(subset=["unemployment", "self_employed"])
    return d[["country", "code", "income", "unemployment", "self_employed"]].reset_index(drop=True)


@lru_cache
def _unemployment() -> pd.DataFrame:
    return _by_country(_file("unemployment.csv"))


@lru_cache
def _public_debt() -> pd.DataFrame:
    return _by_country(_file("public_debt.csv"))


@lru_cache
def _interest_bill() -> pd.DataFrame:
    return _file("interest_2022.csv").rename(columns={"iso3": "code"}).sort_values("country").reset_index(drop=True)


def _bank_crises() -> pd.DataFrame:
    d = _file("bank_crises.csv").rename(columns={"iso3": "code"})
    return d.sort_values(["country", "start"]).reset_index(drop=True)


def _download(address: str) -> pd.DataFrame:
    with urlopen(address, timeout=20) as page:
        return pd.read_csv(page)


def _from_the_internet(addresses: tuple[str, ...]) -> pd.DataFrame:
    """A table from the first address that answers. A busy server often answers a few seconds later."""
    for wait in WAITS:
        time.sleep(wait)
        for address in addresses:
            try:
                return _download(address)
            except OSError as error:
                last = error
    raise ConnectionError(
        "The rates of real central banks come from the internet, and the library could not read them now. "
        "Wait a minute, and run this cell again. All other tables work without the internet."
    ) from last


@lru_cache
def _monthly_rates() -> pd.DataFrame:
    """The rates of central banks, month by month. The BIS has its own terms, so the library reads them from the internet."""
    d = _from_the_internet(RATES_AT)[["iso3", "country", "date", "policy_rate"]]
    return d.assign(month=d.date.str[:7], country=d.country.replace({"Turkey": "Türkiye", "Korea": "South Korea"}))


@lru_cache
def _central_banks() -> pd.DataFrame:
    """The rate of each December since 2000, beside the inflation of the same year."""
    d = _monthly_rates()
    d = d[(d.month >= "2000") & d.month.str.endswith("-12")]
    d = d.assign(year=d.month.str[:4].astype(int)).rename(columns={"policy_rate": "rate"})
    prices = _bank()[["iso3", "year", "inflation"]].dropna()
    d = d.merge(prices, on=["iso3", "year"], how="left")
    return _by_country(d[["country", "iso3", "year", "rate", "inflation"]])


def _by_country(d: pd.DataFrame) -> pd.DataFrame:
    return d.rename(columns={"iso3": "code"}).sort_values(["country", "year"]).reset_index(drop=True)


TABLES: dict[str, tuple[str, str, Callable[[], pd.DataFrame]]] = {
    "production": (
        f"income (y) and tools (k) per person in {YEAR}, as shares of the United States",
        PENN,
        _production,
    ),
    "spending": ("the parts of GDP in percent: C, I, G, exports, and imports, by country and year", BANK, _spending),
    "trade": (
        "exports, imports, investment, and saving in percent of GDP, by country and year",
        BANK,
        _trade,
    ),
    "prices": ("inflation in percent, by country and year", BANK, _prices),
    "money": ("growth of money and inflation in percent, by country and year", BANK, _money),
    "interest": (
        "interest on savings in a bank and inflation in percent, in twelve countries, by year since 1995",
        BANK,
        _interest,
    ),
    "output": ("output in billions of dollars of 2021, by country and year", PENN, _output),
    "growth": (
        "growth of real output and of its prices in percent, in 19 countries, by year since 2014",
        BANK,
        _growth,
    ),
    "dollars": (
        "income per person in dollars, at the exchange rate and at common prices, by country and year since 2000",
        BANK,
        _dollars,
    ),
    "currency": (
        "price of one US dollar, price level (United States = 1), and inflation in percent, by country and year",
        f"{PENN}; {BANK}",
        _currency,
    ),
    "income": (
        "income per person in dollars of 2022, by country and year, 1870 to 2022",
        f"{MADDISON}. {PAPERS}",
        _income,
    ),
    "researchers": (
        "researchers for each 1,000 people in 2021, income per person in 2022, and its growth since 2000 in percent a year",
        f"{RESEARCH}; {MADDISON}. {PAPERS}",
        _researchers,
    ),
    "jobs": (
        "unemployment and work for oneself in percent, and income per person (United States = 1), in 2023",
        f"{WORK}; {PENN}",
        _jobs,
    ),
    "unemployment": (
        "unemployment in percent, of all people and of people aged 15 to 24, in five countries, 1991 to 2025",
        WORK,
        _unemployment,
    ),
    "central banks": (
        "interest rates of central banks each December and inflation in percent, since 2000 (from the internet)",
        f"{RATES}. {BANK}. {READ}",
        _central_banks,
    ),
    "public debt": (
        "gross debt of the government in percent of output, by country and year since 2000",
        FISCAL,
        _public_debt,
    ),
    "interest bill": (
        "interest that the central government pays, in percent of its revenue in 2022, and the income group of each country",
        BANK,
        _interest_bill,
    ),
    "bank crises": (
        "first and last year of 137 crises of banks in 107 countries, 1970 to 2017",
        CRISES,
        _bank_crises,
    ),
    "penn": ("the first database behind these tables: 185 countries, 1970 to 2023", PENN, _penn),
    "world bank": ("the second database behind these tables: 208 countries, 1980 to 2024", BANK, _bank),
}


PRICES = {"inflation": "percent a year"}
COLUMNS: dict[str, dict[str, str]] = {  # what stands in each column
    "production": {"y": "income per person, United States = 1", "k": "tools per person, United States = 1"},
    "spending": {
        "C": "consumption, percent of GDP",
        "I": "investment, percent of GDP",
        "G": "government, percent of GDP",
        "exports": "percent of GDP",
        "imports": "percent of GDP",
    },
    "trade": {
        "exports": "percent of GDP",
        "imports": "percent of GDP",
        "investment": "percent of GDP",
        "saving": "investment plus exports minus imports, percent of GDP",
    },
    "prices": PRICES,
    "money": PRICES | {"money_growth": "percent a year"},
    "interest": PRICES | {"deposit_rate": "interest on savings, percent"},
    "central banks": PRICES | {"rate": "interest rate of the central bank in December, percent"},
    "public debt": {"debt": "percent of output"},
    "interest bill": {"group": "income group of today", "interest": "percent of the revenue of the central government"},
    "output": {"output": "billions of dollars of 2021"},
    "growth": {"output_growth": "percent a year", "price_growth": "percent a year"},
    "dollars": {
        "at_exchange_rate": "dollars of each year per person",
        "at_common_prices": "dollars of each year per person, at the prices of the United States",
    },
    "currency": PRICES
    | {
        "dollar_price": "price of one US dollar, official rate",
        "price_level": "prices of all output in dollars, United States = 1",
    },
    "income": {"income": "dollars of 2022 per person"},
    "researchers": {
        "researchers": "for each 1,000 people",
        "income": "dollars of 2022 per person",
        "growth": "since 2000, percent a year",
    },
    "jobs": {
        "income": "per person, United States = 1",
        "unemployment": "percent of the labor force",
        "self_employed": "percent of the workers",
    },
    "unemployment": {
        "unemployment": "percent of the labor force",
        "youth_unemployment": "percent, people aged 15 to 24",
    },
}


def data(name: str | None = None) -> pd.DataFrame:
    """Load a table of real data.

    pm.data()              the list of tables
    pm.data("production")  the countries of the production model, one row for each country
    pm.data("spending")    the parts of GDP, one row for each country and year

    The source of a table is in `.attrs["source"]`.
    """
    if name is None:
        what = [words for words, _, _ in TABLES.values()]
        return pd.DataFrame({"table": TABLES.keys(), "what it holds": what}).set_index("table")
    from pymacro101._model import suggest

    if name not in TABLES:
        raise ValueError(f"There is no table {name!r}.{suggest(name, list(TABLES))} You can load: {', '.join(TABLES)}.")
    words, source, load = TABLES[name]
    table = load().copy()
    table.attrs |= {"title": words, "columns": COLUMNS.get(name, {})}
    table.attrs["source"] = source
    return table


@lru_cache
def _every_country() -> dict[str, str]:
    """All countries of all tables, by name and by code in small letters."""
    tables = [data(i) for i in ("penn", "world bank")]
    pairs = {(c, str(n)) for t in tables for c, n in zip(t.iso3, t.country, strict=True)}
    pairs |= {(c, str(n)) for i in ("income", "dollars") for c, n in data(i)[["code", "country"]].drop_duplicates().itertuples(index=False)}  # fmt: skip
    return {i.lower(): n for c, n in sorted(pairs) for i in (c, n)}


def country_name(name: str, names: pd.Series, codes: pd.Series, table: str) -> str:
    """The name of a country as the table writes it, from a name or from a code such as JPN."""
    from pymacro101._model import suggest
    from pymacro101._words import the

    word = str(name).strip()
    lower = names.str.lower()
    short = {"usa": "united states", "us": "united states", "uk": "united kingdom", "korea": "south korea"}
    short |= {"turkey": "türkiye", "turkiye": "türkiye"}
    found = names[(lower == short.get(word.lower(), word.lower())) | (codes == word.upper())]
    if len(found) == 0:
        known = _every_country().get(short.get(word.lower(), word.lower()))
        if known:  # a real country, so a similar name would only confuse
            raise ValueError(f'This table has no numbers for {the(known)}. pm.data("{table}") lists all its countries.')
        raise ValueError(
            f"There is no country {name!r} in this table.{suggest(word, list(names.unique()))} "
            f'pm.data("{table}") lists all of them.'
        )
    return str(found.iloc[0])


def find_country(name: str) -> tuple[str, float, float]:
    """The name of a country in the data, its income, and its tools per person (United States = 1)."""
    if str(name).strip().lower() in {"venezuela", "ven"}:
        raise ValueError("Venezuela is left out, because very high inflation broke its price data.")
    d = _production()
    found = country_name(name, d.index.to_series(), d.code, "production")
    return found, float(d.loc[found].y), float(d.loc[found].k)


# Tables for the graphs with many countries ----------------------------------------------------------


@lru_cache
def full_years(table: str, columns: tuple[str, ...], first: int, last: int) -> tuple[pd.DataFrame, ...]:
    """One table for each column, with the years in rows, and only the countries that have every year."""
    d = data(table)
    d = d[d.year.between(first, last)].pivot(index="year", columns="country", values=list(columns))
    d = d.dropna(axis=1)
    full = [c for c in d[columns[0]] if all(c in d[i] for i in columns)] if len(d) == last - first + 1 else []
    return tuple(d[i][full] for i in columns)


def average_growth(rates: pd.DataFrame, years: int) -> pd.Series:
    """The steady rate that brings the same result as the rates of the last years, in percent."""
    return 100 * (np.exp(np.log1p(rates.tail(years) / 100).mean()) - 1)
