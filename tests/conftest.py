"""The rates of real central banks come from the internet, so the tests use invented numbers with the same form."""

import math

import pandas as pd

from pymacro101 import _data

HIGH = {"BRA": ("Brazil", 9.0), "MEX": ("Mexico", 6.0), "PER": ("Peru", 3.0), "ZAF": ("South Africa", 6.5)}
LOW = {"EMU": ("Euro area", 0.0), "JPN": ("Japan", -0.1), "CHE": ("Switzerland", -0.7)}
FAR = {"TUR": ("Turkey", 20.0), "USA": ("United States", 1.5), "KOR": ("Korea", 1.2)}


def invented() -> pd.DataFrame:
    rows = []
    for code, (country, level) in (HIGH | LOW | FAR).items():
        for month in range(12 * 27):
            year, date = 2000 + month // 12, f"{2000 + month // 12}-{month % 12 + 1:02d}-01"
            if code == "JPN" and 2013 <= year <= 2015:
                continue  # a bank without a rate for some years
            wave = 0 if code in LOW and year > 2015 else 0.3 * abs(level) * math.sin(month / 20)
            cut = 0.5 * level if code not in LOW and "2020-05" <= date[:7] <= "2021-12" else 0
            rows.append((code, country, date, round(level + wave - cut, 2)))
    return pd.DataFrame(rows, columns=["iso3", "country", "date", "policy_rate"])


# test_live.py draws its graphs while pytest collects the tests, so this happens here and not in a fixture
read_csv = _data.pd.read_csv


def instead(source, *args, **more):
    return invented() if source == _data.RATES_AT else read_csv(source, *args, **more)


_data.pd.read_csv = instead
