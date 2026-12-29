"""Write the tables of `pm.facts` that the models do not need, from the public data files of the book Macro 102.

    git clone https://github.com/quarcs-lab/macro102-site
    python tools/build_facts_data.py path/to/macro102-site/data

datasets/README.md names the source and the license of each file.
"""

import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parents[1] / "src" / "pymacro101" / "datasets"
OPEN = {"AMECO": "European Commission", "WDI (ILO modelled)": "World Bank"}  # the other rows of the file have their own terms


def unemployment(source: Path) -> pd.DataFrame:
    """Countries that are not in unemployment.csv, which has the five countries of the book."""
    d = pd.read_csv(source / "ch01" / "unemployment_world.csv")
    five = set(pd.read_csv(HERE / "unemployment.csv").iso3)
    d = d[d.source.isin(OPEN) & ~d.iso3.isin(five)]
    return d.assign(source=d.source.map(OPEN)).rename(columns={"unrate": "unemployment"})[["iso3", "country", "year", "unemployment", "source"]]


def work(source: Path) -> pd.DataFrame:
    """Two shares in percent: adults with a job, and the part of income that goes to workers."""
    jobs = pd.read_csv(source / "ch01" / "employment_world.csv").rename(columns={"emp_pop_ratio": "employment_rate"})
    pay = pd.read_csv(source / "ch02" / "labor_share_world.csv")
    pay = _measured(pay.assign(labor_share=(100 * pay.labor_share).round(2)))
    d = jobs[["iso3", "country", "year", "employment_rate"]].merge(pay[["iso3", "country", "year", "labor_share"]], on=["iso3", "year"], how="outer", suffixes=("", "_2"))
    return d.assign(country=d.country.fillna(d.country_2)).drop(columns="country_2").dropna(how="all", subset=["employment_rate", "labor_share"])


def _measured(t: pd.DataFrame) -> pd.DataFrame:
    """The source repeats one value before its first estimate and after its last one. Only the estimates stay."""
    keep = []
    for _, one in t.sort_values("year").groupby("iso3"):
        v = one.labor_share.to_numpy()
        a = next((i for i in range(1, len(v)) if v[i] != v[0]), None)
        b = next((i for i in range(len(v) - 2, -1, -1) if v[i] != v[-1]), None)
        if a is not None:  # a country whose value never moves has no estimate over the years
            keep.append(one.iloc[a - 1 : b + 2])
    return pd.concat(keep)


def big_mac(source: Path) -> pd.DataFrame:
    d = pd.read_csv(source)
    names = {"local_price": "local_price", "dollar_price": "dollar_price", "USD_raw": "index", "USD_adjusted": "adjusted"}
    d = d.assign(USD_raw=(100 * d.USD_raw).round(2), USD_adjusted=(100 * d.USD_adjusted).round(2), dollar_price=d.dollar_price.round(3))
    return d[["date", "iso3", "country", *names]].rename(columns=names)


def write(d: pd.DataFrame, name: str) -> None:
    d = d.assign(country=d.country.replace({"Turkey": "Türkiye"})).sort_values(["iso3", "date" if "date" in d else "year"])
    d.to_csv(HERE / name, index=False)
    print(name, len(d), d.iso3.nunique(), d.iloc[:, 2 if "year" in d else 0].min(), d.iloc[:, 2 if "year" in d else 0].max())


if __name__ == "__main__":
    data = Path(sys.argv[1])
    write(unemployment(data), "unemployment_countries.csv")
    write(work(data), "work.csv")
    if len(sys.argv) > 2:  # the Big Mac file of pymacro102, a copy of https://github.com/TheEconomist/big-mac-data
        write(big_mac(Path(sys.argv[2])), "big_mac.csv")
