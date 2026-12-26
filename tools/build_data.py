"""Write the data files of the library from the public data files of the book Macro 102.

    git clone https://github.com/quarcs-lab/macro102-site
    python tools/build_data.py path/to/macro102-site/data

The files there come from the Penn World Table 11.0, from the World Development Indicators of the World Bank, and from
the Maddison Project Database 2023. The file researchers.csv comes from the World Bank, and datasets/README.md describes it.
"""

import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parents[1] / "src" / "pymacro101" / "datasets"


def digits(x: pd.Series, n: int) -> pd.Series:
    return x.map(lambda v: float(f"{v:.{n}g}") if pd.notna(v) else v)


def penn(source: Path) -> pd.DataFrame:
    """Three more columns: output at the prices of one year, the price of one US dollar, and the price level."""
    keep = ["iso3", "country", "region", "year", "gdp_millions", "capital_millions", "pop_millions"]
    old = pd.read_csv(HERE / "penn_110.csv")[keep]
    output = pd.read_csv(source / "appD" / "pwt_accounting.csv")[["iso3", "year", "rgdpna"]]
    dollar = pd.read_csv(source / "snapshots" / "country_snapshots.csv")[["iso3", "year", "xr", "price"]]
    home = dollar[dollar.iso3 == "USA"].set_index("year").price
    dollar["price_level"] = digits(dollar.price / dollar.year.map(home), 5)
    new = old.merge(output, how="left", on=["iso3", "year"]).merge(dollar, how="left", on=["iso3", "year"])
    new = new.drop(columns="price").rename(columns={"rgdpna": "output_millions", "xr": "dollar_price"})
    new["output_millions"], new["dollar_price"] = digits(new.output_millions, 5), digits(new.dollar_price, 5)
    assert len(new) == len(old)
    return new


def world_bank(source: Path, names: pd.Series) -> pd.DataFrame:
    """Spending, trade, money, and prices, 1980 to 2024."""
    at = ["iso3", "year"]
    spending = pd.read_csv(source / "ch02" / "expenditure_world.csv").drop(columns="net_exports")
    trade = pd.read_csv(source / "ch19" / "wdi_trade.csv").drop(columns="trade_balance")
    prices = pd.read_csv(source / "ch20" / "inflation_wdi.csv")
    money = pd.read_csv(source / "ch14" / "money_world.csv").drop(columns="region")
    money = money[money.iso3 != "EMU"].rename(columns={"broad_money_growth": "money_growth"})  # another source
    parts = [spending, trade, prices, money]
    known = pd.concat([p[["iso3", "country"]] for p in parts]).drop_duplicates("iso3").set_index("iso3").country
    table = None
    for p in parts:
        p = p.drop(columns="country")
        table = p if table is None else table.merge(p, how="outer", on=at)
    table = table[table.year.between(1980, 2024)]
    table.insert(1, "country", table.iso3.map(names).fillna(table.iso3.map(known)))
    return table.sort_values(at).round(2)


def maddison(source: Path, names: pd.Series) -> pd.DataFrame:
    """Income per person since 1870. Former states stay out, because their parts are in the table."""
    d = pd.read_csv(source / "ch03" / "maddison_world.csv")
    d = d[~d.iso3.isin(["SUN", "YUG", "CSK"])]
    d["country"] = d.iso3.map(names).fillna(d.country).replace({"D.P.R. of Korea": "North Korea"})
    return d[["iso3", "country", "year", "gdppc"]].rename(columns={"gdppc": "income"}).sort_values(["iso3", "year"])


if __name__ == "__main__":
    source = Path(sys.argv[1])
    first = penn(source)
    first.to_csv(HERE / "penn_110.csv", index=False)
    names = first.drop_duplicates("iso3").set_index("iso3").country
    second = world_bank(source, names)
    second.to_csv(HERE / "world_bank.csv", index=False)
    print(len(first), first.isna().sum().to_dict())
    print(len(second), second.iso3.nunique(), second.isna().sum().to_dict())
    third = maddison(source, names)
    third.to_csv(HERE / "maddison_2023.csv", index=False)
    print(len(third), third.iso3.nunique(), third.isna().sum().to_dict())
