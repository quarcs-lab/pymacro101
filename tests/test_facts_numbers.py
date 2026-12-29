"""A second calculation of the data functions, from the tables of the library and without its code.

Each test reads the plain csv files, does the arithmetic again in its own way, and compares the result with .data.
"""

from __future__ import annotations

import csv
import math
import statistics
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from pymacro101 import facts

FOLDER = Path(__file__).parents[1] / "src" / "pymacro101" / "datasets"


def rows(name: str) -> list[dict]:
    with (FOLDER / f"{name}.csv").open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def book(name: str, column: str) -> dict:
    """{(code, year): number}, without the empty cells"""
    return {(r["iso3"], int(r["year"])): float(r[column]) for r in rows(name) if r[column] not in ("", "NA")}


CODES = {r["country"]: r.get("iso3") or r["code"] for name in ("groups", "world_bank", "penn_110", "maddison_2023") for r in rows(name)}
PENN = {k: book("penn_110", k) for k in ("gdp_millions", "capital_millions", "pop_millions", "output_millions", "dollar_price", "price_level")}
BANK = {k: book("world_bank", k) for k in ("consumption", "investment", "government", "exports", "imports", "inflation", "money_growth")}
MADDISON = book("maddison_2023", "income")


def same(found, wanted, tolerance: float = 1e-6) -> None:
    assert found == pytest.approx(wanted, rel=tolerance, abs=tolerance)


def smooth(y: list[float], strength: float = 200.0) -> np.ndarray:
    """The line that is closest to the numbers and bends least: the first-order conditions, one equation for each year."""
    n = len(y)
    bend = np.zeros((n - 2, n))
    for i in range(n - 2):
        bend[i, i], bend[i, i + 1], bend[i, i + 2] = 1, -2, 1
    return np.linalg.solve(np.eye(n) + strength * bend.T @ bend, np.asarray(y, float))


def gap(code: str) -> dict[int, float]:
    years = sorted(y for c, y in PENN["output_millions"] if c == code)
    logs = [math.log(PENN["output_millions"][code, y]) for y in years]
    return {y: 100 * (math.exp(a - b) - 1) for y, a, b in zip(years, logs, smooth(logs), strict=True)}


def slope(x: list[float], y: list[float]) -> float:
    mx, my = statistics.fmean(x), statistics.fmean(y)
    return sum((a - mx) * (b - my) for a, b in zip(x, y, strict=True)) / sum((a - mx) ** 2 for a in x)


# Growth and income ------------------------------------------------------------------------------------------


def test_income_per_person():
    d = facts.income_per_person().data
    for i in d:
        assert 3_600 < MADDISON[CODES[i], 1950] < 4_100  # they began together
        same(d[i][1990], MADDISON[CODES[i], 1990])
    d = facts.income_per_person("Japan", form="growth", since=2000, until=2010).data["Japan"]
    same(d[2005], 100 * (MADDISON["JPN", 2005] / MADDISON["JPN", 2004] - 1))
    same(facts.income_per_person("Bolivia", form="relative", since=1960).data["Bolivia"][2000], 100 * MADDISON["BOL", 2000] / MADDISON["USA", 2000])


def test_income_then_and_now():
    d = facts.income_then_and_now().data
    both = {c for c, _ in MADDISON if all((c, y) in MADDISON for y in range(1950, 2023))}
    assert len(d) == len(both)
    same(sorted(d["now"] / d["then"]), sorted(MADDISON[c, 2022] / MADDISON[c, 1950] for c in both))


@pytest.mark.parametrize("group", [None, "first members of the OECD"])
def test_growth_and_income(group):
    f = facts.growth_and_income(group)
    codes = [CODES[i] for i in f.data.index]
    growth = [100 * ((MADDISON[c, 2022] / MADDISON[c, 1960]) ** (1 / 62) - 1) for c in codes]
    logs = [math.log2(MADDISON[c, 1960]) for c in codes]
    same(list(f.data["growth"]), growth)
    same(f.slope[0], slope(logs, growth))
    assert (f.slope[0] < -0.5) == (group is not None)  # only the first members of the OECD come together


def test_population_and_capital():
    same(facts.population().data["India"][2023], PENN["pop_millions"]["IND", 2023])
    same(facts.capital_per_person("Bolivia").data["Bolivia"][2000], PENN["capital_millions"]["BOL", 2000] / PENN["pop_millions"]["BOL", 2000])


def parts(code: str, year: int) -> tuple[float, float]:
    """Income and capital of each person, for each dollar of the United States."""
    return tuple(PENN[k][code, year] / PENN["pop_millions"][code, year] / (PENN[k]["USA", year] / PENN["pop_millions"]["USA", year]) for k in ("gdp_millions", "capital_millions"))


def test_predicted_and_actual_income():
    d = facts.predicted_and_actual_income().data
    for i in d.index:
        y, k = parts(CODES[i], 2023)
        same(list(d.loc[i, ["actual", "predicted"]]), [100 * y, 100 * k ** (1 / 3)])
    assert min(PENN["pop_millions"][CODES[i], 2023] for i in d.index) >= 1


def test_income_gaps_and_productivity():
    d = facts.sources_of_income_gaps().data
    for i in d.index:
        y, k = parts(CODES[i], 2023)
        same(list(d.loc[i]), [1 / y, k ** (-1 / 3), k ** (1 / 3) / y])
        same(d.loc[i].iloc[1] * d.loc[i].iloc[2], d.loc[i].iloc[0])
    y, k = parts("CHN", 1990)
    same(facts.productivity().data["China"][1990], 100 * y / k ** (1 / 3))


def test_researchers():
    many = {r["country"]: float(r["per_million"]) / 1000 for r in rows("researchers") if r["iso3"] in {c for c, y in MADDISON if y == 2022} and float(r["pop_millions"] or 0) >= 1}
    a, b = facts.researchers_and_income().data, facts.researchers_and_growth().data
    assert set(a["researchers"].round(5)) <= {round(v, 5) for v in many.values()}
    for i in a.index:
        same(a["income"][i], MADDISON[CODES[i], 2022])
        same(b["growth"][i], 100 * ((MADDISON[CODES[i], 2022] / MADDISON[CODES[i], 2000]) ** (1 / 22) - 1))


def test_investment_and_income():
    d = facts.investment_and_income().data
    same(d["investment"]["Japan"], statistics.fmean(BANK["investment"]["JPN", y] for y in range(1990, 2023)))
    same(d["income"]["Japan"], MADDISON["JPN", 2022])


# Output -----------------------------------------------------------------------------------------------------


def large() -> list[str]:
    years = defaultdict(set)
    for c, y in PENN["output_millions"]:
        years[c].add(y)
    return [c for c, y in years.items() if set(range(1970, 2024)) <= y and PENN["pop_millions"][c, 2023] >= 1]


def test_countries_with_falling_output():
    d, codes, out = facts.countries_with_falling_output().data.iloc[:, 0], large(), PENN["output_millions"]
    assert len(codes) == 127
    for y in (1982, 2009, 2020, 2023):
        same(d[y], 100 * sum(out[c, y] < out[c, y - 1] for c in codes) / len(codes), 1e-4)


def test_real_and_nominal_growth():
    d = facts.real_and_nominal_growth().data
    real, prices = book("growth_prices", "output_growth"), book("growth_prices", "price_growth")
    for i in d.index:
        a, b = real[CODES[i], 2023], prices[CODES[i], 2023]
        same(list(d.loc[i]), [a, b, a + b + a * b / 100])


def test_income_at_common_prices():
    d = facts.income_at_common_prices().data
    for column, table in zip(d, ("at_exchange_rate", "at_common_prices"), strict=True):
        numbers = book("income_prices", table)
        same(list(d[column]), [numbers[CODES[i], 2023] for i in d.index])


def test_parts_of_output():
    d = facts.parts_of_output().data
    for i in d.index:
        c = CODES[i]
        wanted = [BANK[k][c, 2023] for k in ("consumption", "investment", "government")]
        net = BANK["exports"][c, 2023] - BANK["imports"][c, 2023]
        same(list(d.loc[i]), [*wanted, net])
        same(sum(wanted) + net, 100, 0.006)
    same(facts.parts_of_output("Japan", measure="consumption").data["Japan"][2000], BANK["consumption"]["JPN", 2000])


def test_output_and_its_trend():
    d, wanted = facts.output_and_trend().data, gap("JPN")
    same(list(100 * (d["Output"] / d["Trend"] - 1)), [wanted[y] for y in d.index], 1e-5)
    same(d["Output"][2000], PENN["output_millions"]["JPN", 2000] / 1000)
    same(facts.real_output().data["China"][1995], PENN["output_millions"]["CHN", 1995] / 1000)
    same(facts.output_gap().data["United States"][2009], gap("USA")[2009], 1e-5)


def test_growth_and_output_gap():
    d, wanted, out = facts.growth_and_output_gap().data, gap("EGY"), PENN["output_millions"]
    same(list(d.iloc[:, 1]), [wanted[y] for y in d.index], 1e-5)
    same(list(d.iloc[:, 0]), [100 * (out["EGY", y] / out["EGY", y - 1] - 1) for y in d.index])


def test_output_gap_and_unemployment():
    numbers = book("unemployment", "unemployment") | book("unemployment_countries", "unemployment")
    f = facts.output_gap_and_unemployment()
    for i, line in f.slopes.items():
        c = CODES[i]
        years = sorted(y for k, y in numbers if k == c)
        trend = dict(zip(years, smooth([numbers[c, y] for y in years]), strict=True))
        g = gap(c)
        years = [y for y in years if 1991 <= y <= 2023]
        same(line[0], slope([g[y] for y in years], [numbers[c, y] - trend[y] for y in years]), 1e-4)
        assert line[0] < 0


def test_output_gap_and_inflation():
    f, p = facts.output_gap_and_inflation(), BANK["inflation"]
    for i, line in f.slopes.items():
        g, c = gap(CODES[i]), CODES[i]
        years = [y for y in range(1981, 2024) if (c, y) in p and (c, y - 1) in p]
        same(line[0], slope([g[y] for y in years], [p[c, y] - p[c, y - 1] for y in years]), 1e-4)
    d = facts.output_gap_and_inflation(year=2009).data
    g = gap("BOL")
    same(list(d.loc["Bolivia"]), [g[2009] - g[2008], p["BOL", 2009] - p["BOL", 2008]], 1e-4)


def test_growth_of_investment_and_consumption():
    d, out = facts.growth_of_investment_and_consumption().data, PENN["output_millions"]
    for i in d.index:
        c = CODES[i]
        same(list(d.loc[i]), [100 * (out[c, 2009] * BANK[k][c, 2009] / (out[c, 2008] * BANK[k][c, 2008]) - 1) for k in ("investment", "consumption")])


# Work -------------------------------------------------------------------------------------------------------


def test_unemployment_and_work():
    numbers = book("unemployment", "unemployment") | book("unemployment_countries", "unemployment")
    d = facts.unemployment_rate().data
    for i in d:
        same(d[i][2010], numbers[CODES[i], 2010])
    same(facts.employment_rate("Bolivia").data["Bolivia"][2010], book("work", "employment_rate")["BOL", 2010])
    same(facts.labor_share("Mexico").data["Mexico"][2010], book("work", "labor_share")["MEX", 2010])


@pytest.mark.parametrize(("name", "column", "mine"), [("unemployment_and_income", "unemployment", "unemployment"), ("self_employment_and_income", "self_employed", "self_employed")])
def test_work_and_income(name, column, mine):
    d, numbers = getattr(facts, name)().data, book("jobs_2023", column)
    for i in d.index:
        same([d[mine][i], d["income"][i]], [numbers[CODES[i], 2023], 100 * parts(CODES[i], 2023)[0]])


# Prices and money -------------------------------------------------------------------------------------------


def test_inflation():
    d, p = facts.inflation().data, BANK["inflation"]
    codes = [c for c in large() if all((c, y) in p for y in range(2015, 2025))]
    assert {CODES[i] for i in d} == set(codes)
    same(d.median(axis=1)[2022], statistics.median(p[c, 2022] for c in codes))


def test_price_of_a_basket():
    d, p = facts.price_of_a_basket().data.iloc[:, 0], BANK["inflation"]
    for i in d.index:
        cost = 100.0
        for y in range(2000, 2025):
            cost += cost * p[CODES[i], y] / 100
        same(d[i], cost)


def test_money_growth_and_inflation():
    older = book("money_bolivia", "broad_money")
    d = facts.money_growth_and_inflation().data
    for y in (1983, 1985, 1989):
        money = BANK["money_growth"].get(("BOL", y), 100 * (older["BOL", y] / older["BOL", y - 1] - 1) if ("BOL", y - 1) in older else None)
        same(list(d.loc[y]), [money, BANK["inflation"]["BOL", y]], 1e-3)
    d = facts.money_growth_and_inflation("all").data
    same(d["inflation"]["Kenya"], 100 * (math.prod(1 + BANK["inflation"]["KEN", y] / 100 for y in range(1994, 2024)) ** (1 / 30) - 1))
    same(d["money_growth"]["Kenya"], 100 * (math.prod(1 + BANK["money_growth"]["KEN", y] / 100 for y in range(1994, 2024)) ** (1 / 30) - 1))
    same(facts.money_growth("China").data["China"][2010], BANK["money_growth"]["CHN", 2010])
    assert ("JPN", 2001) in BANK["money_growth"]
    assert pd.isna(facts.money_growth("Japan").data["Japan"].get(2001, float("nan")))  # a new definition


def saved() -> dict:
    rate = book("deposit_rates", "deposit_rate")
    return {k: (v, BANK["inflation"][k]) for k, v in rate.items() if k in BANK["inflation"]}


def test_savings():
    both, d = saved(), facts.deposit_rate_and_inflation().data
    for i in d.index:
        mine = [v for (c, y), v in both.items() if c == CODES[i] and 2002 <= y <= 2024]
        same(list(d.loc[i]), [statistics.fmean(v[k] for v in mine) for k in (0, 1)], 1e-5)
    a, b = both["BOL", 2010]
    same(facts.real_interest_rate("Bolivia").data["Bolivia"][2010], a - b)


def test_real_interest_rate_and_investment():
    both, d = saved(), facts.real_interest_rate_and_investment().data.iloc[:, 0]
    for i in d.index:
        years = [(v[0] - v[1], BANK["investment"][k]) for k, v in both.items() if k[0] == CODES[i] and 1995 <= k[1] <= 2024 and k in BANK["investment"]]
        middle = statistics.median(r for r, _ in years)
        high, low = [k for r, k in years if r > middle], [k for r, k in years if r <= middle]
        same(d[i], statistics.fmean(high) - statistics.fmean(low), 1e-5)


def test_countries_with_high_inflation():
    d, p = facts.countries_with_high_inflation().data.iloc[:, 0], BANK["inflation"]
    have = [v for (c, y), v in p.items() if y == 1994 and c != "EMU"]
    same(d[1994], 100 * sum(v > 25 for v in have) / len(have), 1e-4)


def test_big_mac_index():
    d = facts.big_mac_index("Japan").data["Japan"]
    last = max((r for r in rows("big_mac") if r["iso3"] == "JPN" and r["index"]), key=lambda r: r["date"])
    home = next(r for r in rows("big_mac") if r["iso3"] == "USA" and r["date"] == last["date"])
    same(d.iloc[-1], 100 * (float(last["dollar_price"]) / float(home["dollar_price"]) - 1), 2e-3)


# Government and trade ---------------------------------------------------------------------------------------


def test_debt():
    debt = book("public_debt", "debt")
    d = facts.government_debt_ratio().data
    same([d[i][2020] for i in d], [debt[CODES[i], 2020] for i in d])
    d, interest = facts.debt_and_interest_payments().data, {r["iso3"]: float(r["interest"]) for r in rows("interest_2022") if r["interest"]}
    for i in d.index:
        same(sorted(d.loc[i]), sorted([debt[CODES[i], 2022], interest[CODES[i]]]))


def test_trade():
    d = facts.exports_and_imports().data
    for i in d.index:
        same(list(d.loc[i]), [BANK[k][CODES[i], 2023] for k in ("exports", "imports")])
    d = facts.trade_balance().data.iloc[:, 0]
    same(list(d), [BANK["exports"][CODES[i], 2023] - BANK["imports"][CODES[i], 2023] for i in d.index])
    d, older = facts.saving_and_investment().data, rows("norway_1970s")[2]
    same(d["Saving"][int(older["year"])], float(older["investment"]) + float(older["exports"]) - float(older["imports"]))
    same(d["Investment"][2010], BANK["investment"]["NOR", 2010])


# Currencies and crises --------------------------------------------------------------------------------------


def test_currencies():
    price, level = PENN["dollar_price"], PENN["price_level"]
    d = facts.currency_value().data
    for i in d:
        same(d[i][2023], 100 * price[CODES[i], 2000] / price[CODES[i], 2023])
    same(facts.real_exchange_rate().data["Japan"][1995], 100 * level["JPN", 1995])
    d = facts.currency_crises().data
    same(d["Mexico, 1994"][1], 100 * price["MEX", 1994] / price["MEX", 1995])
    d = facts.currency_crises("all").data.iloc[:, 0]
    both = [c for c, y in price if y == 1994 and (c, 1993) in price and c != "ZWE" and c != "USA"]
    same(d[1994], 100 * sum(price[c, 1993] / price[c, 1994] - 1 <= -0.25 for c in both) / len(both), 0.01)


def test_inflation_and_currency_value():
    d, p, price = facts.inflation_and_currency_value().data, BANK["inflation"], PENN["dollar_price"]

    def mean(c: str) -> float:
        return 100 * (math.prod(1 + p[c, y] / 100 for y in range(1994, 2024)) ** (1 / 30) - 1)

    for i in d.index:
        c = CODES[i]
        same(list(d.loc[i]), [mean(c) - mean("USA"), 100 * ((price[c, 2023] / price[c, 1993]) ** (1 / 30) - 1)], 1e-5)


def test_output_after_bank_crises():
    out = PENN["output_millions"]
    d = facts.output_after_bank_crises(country="Sweden").data["crisis of 1991"]
    growth = (out["SWE", 1990] / out["SWE", 1981]) ** (1 / 9)  # the ten years before the crisis of 1991
    same(d[11], 100 * (out["SWE", 2001] / (out["SWE", 1990] * growth**11) - 1))


@pytest.fixture
def banks(monkeypatch):
    """Rates of three central banks, made up for this test, because the real ones come from the internet."""
    from pymacro101 import _data
    from pymacro101.facts import _files

    months = pd.date_range("2018-01-01", "2024-12-01", freq="MS")
    t = pd.concat([pd.DataFrame({"iso3": c, "country": n, "month": months.strftime("%Y-%m"), "date": months.strftime("%Y-%m-%d"), "policy_rate": [level + (k % 12) / 4 - (2 if m.year == 2020 and m.month > 2 else 0) for k, m in enumerate(months)]}) for c, n, level in (("BRA", "Brazil", 6.0), ("USA", "United States", 3.0), ("JPN", "Japan", 2.5))])
    monkeypatch.setattr(_data, "_monthly_rates", lambda: t)
    _files._shaped.cache_clear()
    _data._central_banks.cache_clear()
    yield t
    _data._central_banks.cache_clear()
    _files._shaped.cache_clear()


def test_central_banks(banks):
    d = facts.central_bank_rate(["Brazil", "Japan"], since=2019, until=2021).data
    same(d["Brazil"].iloc[0], 6.0)
    same(d["Japan"].iloc[14], 2.5 + 2 / 4 - 2)
    d = facts.central_bank_rate_cuts(["Brazil", "United States"], since="2020-02", until="2021-06").data
    same(list(d.loc["Brazil"]), [6.25, 4.5])  # March 2020 has the lowest rate
    d = facts.central_bank_rate_and_inflation("Brazil", since=2019, until=2022).data
    same(list(d.loc[2020]), [6 + 11 / 4 - 2, BANK["inflation"]["BRA", 2020]])
