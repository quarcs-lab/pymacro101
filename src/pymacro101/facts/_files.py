"""The tables behind the data functions. All of them are tables of this library, but the interest rates of central banks."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from functools import lru_cache

import numpy as np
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


@lru_cache(maxsize=512)
def _shaped(f: File) -> pd.DataFrame:
    t = f.load().rename(columns={"iso3": "code"})
    if f.shape:
        t = f.shape(t)
    if "code" in t:  # one name for a country in all topics
        t = t.assign(country=t.code.map(groups().set_index("code").country).fillna(t.country))
    t = t.assign(time=pd.to_datetime(t["month"]) if "month" in t else t["year"].astype(int))
    t = t.rename(columns=f.columns)[["country", "time", *f.columns.values()]]
    return t.dropna(subset=list(f.columns.values()), how="all").reset_index(drop=True)


GAP_STRENGTH = 200.0  # how smooth the trend of Chapter 8 is
NEW_DEFINITION = {  # the statistics changed their definition or their unit of money in this year
    ("SLE", 2001), ("SLE", 2015), ("GRD", 2024), ("GRD", 2025), ("GNB", 1990), ("BOL", 2020), ("JPN", 2001), ("CAN", 2001), ("CAN", 2007), ("GBR", 1992), ("CHE", 2000),
}  # fmt: skip
SELF = "The numbers of the World Bank are estimates of the International Labour Organization."


def _money(t: pd.DataFrame) -> pd.DataFrame:
    """The growth of money, with Bolivia before 1990, and without the years of a new definition."""
    t = t.merge(_data._bolivia(), left_on=["code", "year"], right_on=["iso3", "year"], how="left")
    new = [k in NEW_DEFINITION for k in zip(t.code, t.year, strict=True)]
    whole = t.money_growth.fillna(t.older)
    return t.assign(money_growth=whole.mask(new), reported=whole)


def _norway(t: pd.DataFrame) -> pd.DataFrame:
    return t.assign(saving=t.investment + t.exports - t.imports, balance=t.exports - t.imports)


def _with_norway() -> pd.DataFrame:
    return pd.concat([_data._file("norway_1970s.csv"), _data._bank()], ignore_index=True)


def _per_person(t: pd.DataFrame) -> pd.DataFrame:
    """Income and capital of each person, and what they are as a share of the United States in the same year."""
    t = t.assign(income=t.gdp_millions / t.pop_millions, capital=t.capital_millions / t.pop_millions)
    home = t[t.code == "USA"].set_index("year")
    y, k = t.income / t.year.map(home.income), t.capital / t.year.map(home.capital)
    predicted = np.cbrt(k)  # the production function of Chapter 3, with the same productivity as in the United States
    a = y / predicted
    t = t.assign(actual=100 * y, predicted=100 * predicted, productivity=100 * a, income_gap=1 / y, capital_gap=1 / predicted, productivity_gap=1 / a)
    return t[~t.code.isin(_data.LEFT_OUT)]


def smooth(y: np.ndarray, strength: float = GAP_STRENGTH) -> np.ndarray:
    """A line that follows the numbers, and that bends only a little."""
    from pymacro101.models.countries import _smooth

    return _smooth(np.asarray(y, float), strength)


def _gaps(t: pd.DataFrame) -> pd.DataFrame:
    """Output, its smooth trend, the distance between them in percent, and the growth of output. A country needs 20 years without a gap."""
    out = []
    for _, one in t.dropna(subset=["output_millions"]).sort_values("year").groupby("code"):
        if len(one) < 20 or one.year.iloc[-1] - one.year.iloc[0] != len(one) - 1:
            continue
        y = one.output_millions.to_numpy(float)
        trend = np.exp(smooth(np.log(y)))
        gap = 100 * (y / trend - 1)
        out.append(one.assign(output=y / 1000, trend=trend / 1000, gap=gap, growth=100 * one.output_millions.pct_change(), gap_change=np.append(np.nan, np.diff(gap))))
    return pd.concat(out, ignore_index=True)


def _unemployed() -> pd.DataFrame:
    """The five countries of the book, and the countries of the second table."""
    return pd.concat([_data._file("unemployment.csv"), _data._file("unemployment_countries.csv")], ignore_index=True)


def _around_its_trend(t: pd.DataFrame) -> pd.DataFrame:
    """Unemployment minus a smooth line through it, which takes the place of the natural rate."""
    out = []
    for _, one in t.dropna(subset=["unemployment"]).sort_values("year").groupby("code"):
        if len(one) >= 15 and one.year.iloc[-1] - one.year.iloc[0] == len(one) - 1:
            out.append(one.assign(cyclical=one.unemployment - smooth(one.unemployment)))
    return pd.concat(out, ignore_index=True)


def _joined(t: pd.DataFrame) -> pd.DataFrame:
    """The output gap beside other numbers of the same country and year."""
    gaps = _gaps(_data._penn().rename(columns={"iso3": "code"}))
    return gaps[["code", "country", "year", "gap", "gap_change"]].merge(t.drop(columns="country"), on=["code", "year"])


def _with_changes() -> pd.DataFrame:
    """Inflation, and how much it changed since the year before."""
    t = _data._bank().rename(columns={"iso3": "code"}).dropna(subset=["inflation"]).sort_values(["code", "year"])
    g = t.groupby("code")
    return t.assign(inflation_change=g.inflation.diff().where(g.year.diff() == 1))[["code", "country", "year", "inflation", "inflation_change"]]


NOT_REAL = {"BMU", "TCA", "VEN"}  # the source has errors, or an official rate that nobody could use, so these price levels are not real
JOINED = {"ZWE"}  # several currencies one after the other, which the source does not turn into one


def _money_of(t: pd.DataFrame) -> pd.DataFrame:
    price = t.dollar_price.mask(t.code.isin(JOINED))
    return t.assign(dollar_price=price, value=1 / price, level=(100 * t.price_level).mask(t.code.isin(NOT_REAL)))


def _basket(t: pd.DataFrame) -> pd.DataFrame:
    """What goods for 100 coins of 1999 cost, from the inflation of each year."""
    out = []
    for _, one in t.dropna(subset=["inflation"]).sort_values("year").groupby("code"):
        block = (one.year.diff() != 1).cumsum()
        for _, part in one.groupby(block):
            before = part.iloc[[0]].assign(year=part.year.iloc[0] - 1, inflation=0.0)
            whole = pd.concat([before, part])
            cost = 100 * (1 + whole.inflation / 100).cumprod()
            if (base := cost[(whole.year == 1999).to_numpy()]).size:
                out.append(whole.assign(cost=100 * cost / base.iloc[0]))
    return pd.concat(out, ignore_index=True)


def _nominal(t: pd.DataFrame) -> pd.DataFrame:
    return t.assign(nominal=100 * ((1 + t.output_growth / 100) * (1 + t.price_growth / 100) - 1))


def _spending(t: pd.DataFrame) -> pd.DataFrame:
    """Only years in which the parts add up to 100 percent, give or take half a point."""
    t = t.assign(net_exports=t.exports - t.imports)
    whole = t.consumption + t.investment + t.government + t.net_exports
    return t[(whole - 100).abs() <= 0.5]


def _parts_in_real_terms() -> pd.DataFrame:
    """Growth of output, of consumption, and of investment. A part is its share times real output, so all have the prices of the whole output."""
    t = _data._penn()[["iso3", "country", "year", "output_millions"]].merge(_data._bank()[["iso3", "year", "consumption", "investment"]], on=["iso3", "year"], how="left").sort_values(["iso3", "year"])
    t = t.assign(c=t.output_millions * t.consumption, i=t.output_millions * t.investment)
    g = t.groupby("iso3")
    whole = g.year.diff() == 1
    grow = {n: (100 * g[k].pct_change(fill_method=None)).where(whole) for n, k in (("output", "output_millions"), ("consumption", "c"), ("investment", "i"))}
    return t[["iso3", "country", "year"]].assign(**grow)


def _saved() -> pd.DataFrame:
    """The interest that banks pay on savings, inflation, and investment, for each year with all of them."""
    t = _data._interest().rename(columns={"code": "iso3"}).merge(_data._bank()[["iso3", "year", "investment"]], on=["iso3", "year"], how="left")
    return t.assign(real=t.deposit_rate - t.inflation)


def _banks() -> pd.DataFrame:
    return _data._monthly_rates()


def _banks_and_prices() -> pd.DataFrame:
    return _data._central_banks()


PARTS = {i: i for i in ("consumption", "investment", "government", "exports", "imports", "saving", "balance", "inflation")}
BANK = File(_data._bank, PARTS, _data.BANK, shape=_norway)
NORWAY = File(_with_norway, {i: i for i in ("investment", "exports", "imports", "saving", "balance")}, _data.BANK, shape=lambda t: _norway(t[t.code == "NOR"]), country="Norway")  # ten years more
SPENDING = File(_data._bank, {i: i for i in ("consumption", "investment", "government", "net_exports")}, _data.BANK, shape=_spending)
MONEY = File(_data._bank, {"money_growth": "money_growth", "inflation": "inflation", "reported": "reported"}, _data.BANK, shape=_money, note="Money is cash and most deposits in banks. Years with a new definition of money are left out, such as 2001 in Japan and 2020 in Bolivia.")
BASKET = File(_data._bank, {"cost": "cost"}, _data.BANK, shape=_basket)
INCOME = File(_data._income, {"income": "income"}, f"{_data.MADDISON}. {_data.PAPERS}")
PENN = File(_data._penn, {"output_millions": "output", "pop_millions": "population", "dollar_price": "dollar_price", "value": "value", "level": "level"}, _data.PENN, shape=_money_of)
OUTPUT = File(_data._penn, {i: i for i in ("output", "trend", "gap", "growth", "gap_change")}, _data.PENN, shape=_gaps)
CAPITAL = File(_data._penn, {i: i for i in ("capital", "income", "actual", "predicted", "productivity", "income_gap", "capital_gap", "productivity_gap")}, _data.PENN, shape=_per_person)
UNEMPLOYED = File(_unemployed, {"unemployment": "unemployment"}, f"{_data.WORK}; European Commission, AMECO database, CC BY 4.0",
                  note="Most European countries, Australia, Canada, New Zealand, South Korea, and Türkiye have the numbers of the European Commission. All others are estimates of the International Labour Organization, so small differences between countries mean little.")  # fmt: skip
GAP_AND_JOBS = File(lambda: _joined(_around_its_trend(_unemployed().rename(columns={"iso3": "code"}))), {i: i for i in ("gap", "cyclical", "unemployment")}, f"{_data.PENN}; {UNEMPLOYED.source}")
GAP_AND_PRICES = File(lambda: _joined(_with_changes()), {i: i for i in ("gap", "gap_change", "inflation", "inflation_change")}, f"{_data.PENN}; {_data.BANK}")
JOBS = File(lambda: _data._file("work.csv"), {"employment_rate": "employment_rate"}, _data.WORK)
PAY = File(lambda: _data._file("work.csv"), {"labor_share": "labor_share"}, _data.PENN)
GROWTH = File(lambda: _data._file("growth_prices.csv"), {"output_growth": "real", "price_growth": "prices", "nominal": "nominal"}, _data.BANK, shape=_nominal)
TWO_PRICES = File(lambda: _data._file("income_prices.csv"), {"at_exchange_rate": "at_exchange_rate", "at_common_prices": "at_common_prices"}, _data.BANK)
REAL_PARTS = File(_parts_in_real_terms, {i: i for i in ("output", "consumption", "investment")}, f"{_data.PENN}; {_data.BANK}")
SAVINGS = File(_saved, {i: i for i in ("deposit_rate", "inflation", "real", "investment")}, _data.BANK)
DEBT = File(lambda: _data._file("public_debt.csv"), {"debt": "debt"}, _data.FISCAL, last="The numbers of 2025 are first estimates.")
BANKS = File(_banks, {"policy_rate": "rate"}, f"{_data.RATES}. {_data.READ}", kept=False)
BANKS_YEARLY = File(_banks_and_prices, {"rate": "rate", "inflation": "inflation"}, f"{_data.RATES}. {_data.BANK}. {_data.READ}", kept=False)
BIG_MAC = File(lambda: _data._file("big_mac.csv").rename(columns={"date": "month"}), {"index": "index", "adjusted": "adjusted", "dollar_price": "dollar_price"}, "The Economist, Big Mac index, CC BY 4.0")


@lru_cache
def largest() -> list[str]:
    """The countries of Chapters 1, 8, and 11: at least one million people, and output for every year since 1970."""
    t = _data._penn()
    have = t.dropna(subset=["output_millions"]).groupby("iso3").year.nunique()
    people = t[t.year == _data.YEAR].set_index("iso3").pop_millions
    codes = [i for i in have.index if have[i] == t.year.nunique() and people[i] >= _data.SMALLEST]
    names = groups().set_index("code").country
    return sorted(names.get(i, i) for i in codes)

__all__ = ["BANK", "BANKS", "BANKS_YEARLY", "BASKET", "BIG_MAC", "CAPITAL", "DEBT", "GAP_AND_JOBS", "GAP_AND_PRICES", "GROWTH", "INCOME", "JOBS", "MONEY", "NORWAY", "OUTPUT", "PAY", "PENN", "REAL_PARTS", "SAVINGS", "SPENDING", "TWO_PRICES", "UNEMPLOYED", "File", "largest", "smooth"]
