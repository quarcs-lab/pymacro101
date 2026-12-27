"""Write the data files of the library from the public data files of the book Macro 102.

    git clone https://github.com/quarcs-lab/macro102-site
    python tools/build_data.py path/to/macro102-site/data

This script makes the files of the Penn World Table 11.0 and of the Maddison Project Database 2023. The files of the
World Bank come from its own interface, and they all hold the same update. datasets/README.md names the update and the
series, and it lists the rules for gaps. When you change one of these files, change all of them.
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
    print(len(first), first.isna().sum().to_dict())
    second = maddison(source, names)
    second.to_csv(HERE / "maddison_2023.csv", index=False)
    print(len(second), second.iso3.nunique(), second.isna().sum().to_dict())
