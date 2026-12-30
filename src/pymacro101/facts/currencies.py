"""Currencies of other countries, and what happens after a crisis."""

from __future__ import annotations

import numpy as np
import pandas as pd

from pymacro101 import _data
from pymacro101._words import DOLLARS_SINCE, sucre
from pymacro101.facts._after import After
from pymacro101.facts._ask import What, when, who, year_of, years_of
from pymacro101.facts._core import Facts
from pymacro101.facts._countries import listed
from pymacro101.facts._files import BANK, PENN, File
from pymacro101.facts._lines import Lines
from pymacro101.facts._points import Points
from pymacro101.facts._shares import Shares
from pymacro101.facts._study import said
from pymacro101.facts._words import capital, the
from pymacro101.facts._years import is_group, people_of, table_of

OFFICIAL = "This is the official exchange rate, as an average of the year. People may have paid another one."
VALUES = {
    "value": What("value", "value of the currency", "dollars for one unit of the currency", (PENN,), kind="amount", label="value in dollars", note=f"A line that goes up means a stronger currency. {OFFICIAL}"),
    "price of a dollar": What("dollar_price", "price of one dollar", "units of the currency", (PENN,), kind="amount", label="price of one dollar", note=f"A line that goes up means a weaker currency, because one dollar costs more of it. {OFFICIAL}"),
}
SIX = ["Switzerland", "Denmark", "Bolivia", "Japan", "Kenya", "Türkiye"]
LEVEL = What("level", "real exchange rate", "prices in the United States = 100", (PENN,), kind="ratio", note="It compares the prices of all output of a country, in dollars, with those of the United States. Above 100, they are higher than there. Output is more than what families buy, so this is not the cost of living.")
FELL = 10.0  # percent: a smaller loss of value in the year before is no part of the crisis
CASES = ["Mexico", "Indonesia", "Argentina"]


def currency_value(countries=None, *, country=None, since=None, until=None, year=None, form="index", by=None, measure="value", data=None) -> Lines:
    """What the currency of a country is worth in dollars. A line that goes up means a stronger currency.

    In pymacro102, the usual line of this function is the price of a dollar, so there it goes up when the currency becomes weaker.
    measure: "value" is the value in dollars, and "price of a dollar" is what one dollar costs
    form: "index" with 100 in the first year, "level", "growth" in percent a year, or "log" for a ratio scale
    data: your own table with the columns country, year, and value

    pm.facts.currency_value()
    pm.facts.currency_value(["Japan", "Bolivia"], since=1990)
    pm.facts.currency_value("Kenya", measure="price of a dollar", form="level")
    """
    typed = locals()
    if year is not None and form == "index" and (isinstance(year, (int, tuple))):
        raise ValueError('One unit is worth very different amounts in different currencies, so compare years: write a period with since= and until=, or form="growth" with year=.')
    made = Lines("currency_value", typed, VALUES, SIX, 2000, 2023, topic="value of the currency", shade=False, story="Which currencies became stronger, and which ones lost most of their value?", story_one="In which years did the currency lose much value, and when did it become stronger?", story_year="Which currencies became stronger, and which ones weaker?")
    made.hint = "" if len(made.whats) > 1 or made.form in ("growth", "change") else ", up = stronger" if made.whats[0].column == "value" else ", up = weaker"
    seen = [made.people.marked] if made.people.marked else made.people.names if len(made.people.names) <= len(SIX) else []
    if data is None and "Ecuador" in seen and made.start - (made.form == "growth") < DOLLARS_SINCE:
        made.text += " " + sucre("the fall of the sucre is missing")
    return made


def real_exchange_rate(countries=None, *, country=None, since=None, until=None, year=None, form="level", by=None, average=None, data=None) -> Lines:
    """The prices of all output of a country, in dollars. The prices of all output in the United States are 100.

    form: "level", "change" over one year, "log" for a ratio scale, or "index" with 100 in the first year
    data: your own table with the columns country, year, and level

    pm.facts.real_exchange_rate()
    pm.facts.real_exchange_rate(["Bolivia", "Switzerland"], since=1990)
    pm.facts.real_exchange_rate("OECD", country="Japan", year=2023)
    """
    return Lines("real_exchange_rate", locals(), LEVEL, ["Japan"], 1970, 2023, topic="real exchange rate", shade=False, story="In which years were prices high, compared with the United States? What does that mean for exports?", story_year="Where are the prices of all output higher than in the United States, and where are they lower?")


def _start(s: pd.Series, a: int, b: int) -> int | None:
    """The last year before the largest fall of a currency, also when it already fell in the year before."""
    change = 100 * s.pct_change(fill_method=None)
    inside = change.loc[a:b].dropna()
    if inside.empty or inside.min() > -FELL:
        return None
    t = int(inside.idxmin()) - 1
    return t - 1 if t > a and t in change.index and change[t] <= -FELL and t - 1 in s.index else t


def currency_crises(countries=None, *, country=None, since=None, until=None, by=None, fall=25, data=None) -> Facts:
    """How much value a currency lost in a crisis, with the last year before the fall as 100.

    One to six countries have a line around their largest fall. A group has the share of countries in a crisis in each year.
    since, until: look for the largest fall in these years
    fall: for a group, a crisis is a year in which a currency lost at least this percent of its value
    data: your own table with the columns country, year, and value

    pm.facts.currency_crises()
    pm.facts.currency_crises(["Bolivia", "Türkiye"], since=2000)
    pm.facts.currency_crises("all", since=1980)
    """
    typed = locals()
    if isinstance(fall, bool) or not isinstance(fall, (int, float)) or not 0 < fall < 100:
        raise ValueError(f"fall is a loss of value in percent, such as fall=25, and not {fall!r}.")
    if by is not None or is_group(typed, CASES):
        value = What("value", "value of the currency", "dollars for one unit of the currency", (PENN,), kind="amount", note=OFFICIAL)
        euro = "The countries of the euro area count one by one." if countries in (None, "all") else ""
        made = Shares("currency_crises", typed | {"form": "growth"}, value, sorted(PENN.names()), 1971, 2023, test=lambda w: w <= -fall, words=f"with a currency crisis, a loss of at least {fall:g} percent", worst="largest loss", lowest=True, topic="Currency crises", story="In which years did many currencies lose much value at the same time?")
        made.text = " ".join(i for i in (made.text, euro) if i)
        return made
    when(since, until)
    table, source = table_of((VALUES["value"],), typed)
    people = people_of(typed, CASES, table)
    a, b = year_of("since", since) or int(table.time.min()), year_of("until", until, True) or int(table.time.max())
    rows, told, calm = {}, [], []
    book = countries is None and country is None and data is None and since is None and until is None
    for i in people.names:
        s = table[table.country == i].set_index("time")["value"].dropna().sort_index()
        t = _start(s, *({"Mexico": (1994, 1999), "Indonesia": (1996, 2001), "Argentina": (2001, 2006)}[i] if book else (a, b))) if len(s) > 2 else None
        if t is None:
            calm.append(i)
            continue
        path = 100 * s.reindex(range(t - 2, t + 5)) / s[t]
        rows[f"{i}, {t}"] = path.set_axis(range(-2, 5))
        low = path.loc[t:].idxmin()
        told.append(f"{capital(the(i))}: the value of the currency fell from 100 in {t} to {said(path[low], 0) if path[low] >= 1 else 'less than 1'} in {low}.")
    if not rows:
        lost = " " + sucre("the fall of the sucre is missing") if data is None and "Ecuador" in calm and a < DOLLARS_SINCE else ""
        raise ValueError(f"The currency of {listed([the(i) for i in people.names])} never lost more than {FELL:g} percent of its value in one year from {a} to {b}, so there is no crisis to show. See pm.facts.currency_value().{lost}")
    text = " ".join(i for i in [*told, f"No loss of more than {FELL:g} percent in one year: {listed([the(i) for i in calm])}." if calm else "", sucre("the fall of the sucre is missing") if data is None and "Ecuador" in calm and a < DOLLARS_SINCE else "", OFFICIAL if data is None else ""] if i)
    return After("currency_crises", typed, pd.DataFrame(rows), unit="last year before the fall = 100", what="value of the currency in dollars", source=source, topic="Currency crises", story="How much of its value did each currency lose, and did it come back?", text=text, zero=100, axis_name="Value in dollars (before the fall = 100)", x="Years after the last year before the fall")


def inflation_and_currency_value(countries=None, *, country=None, since=None, until=None, year=None) -> Points:
    """Inflation, and how much value a currency loses, as averages of some years. In the long run, both go together.

    Both numbers compare a country with the United States. On the dashed line, a currency loses value just as fast as its prices rise.
    year: one year, or a period for its average, such as year=(2013, 2023)

    pm.facts.inflation_and_currency_value()
    pm.facts.inflation_and_currency_value(country="Bolivia", since=2000)
    pm.facts.inflation_and_currency_value("Latin America and Caribbean", year=2023)
    """
    typed = locals()
    if year is not None:
        if since is not None or until is not None:
            raise ValueError("Choose years with year=, or a period with since= and until=, and not both.")
        a, b = years_of(year)[0]
        a = a - 1 if a == b else a
    else:
        when(since, until)
        a, b = year_of("since", since) or 1993, year_of("until", until, True) or 2023
    prices = BANK.table().pivot(index="country", columns="time", values="inflation")
    dollar = PENN.table().pivot(index="country", columns="time", values="dollar_price")
    if a < 1980 or b > 2023:
        raise ValueError("The data have inflation and currencies from 1980 to 2023. Choose since= and until= from these years.")
    years = list(range(a + 1, b + 1))
    p, d = prices[[a, *years]].dropna()[years], dollar[[a, *years]].dropna()
    mean = 100 * (np.exp(np.log1p(p / 100).mean(axis=1)) - 1)
    rise = 100 * ((d[b] / d[a]) ** (1 / (b - a)) - 1)
    t = pd.DataFrame({"gap": mean - mean["United States"], "rise": rise}).dropna().drop(index="United States")
    x = What("gap", "inflation minus the inflation of the United States", "points a year", (BANK,), label="more inflation than the United States")
    y = What("rise", "loss of value: the rise of the price of a dollar", "percent a year", (PENN,), label="rise of the price of a dollar", note=OFFICIAL)
    return Points("inflation_and_currency_value", typed, t, x, y, usual=sorted(t.index), when=str(b) if b == a + 1 else f"average of {a} to {b}", topic="Inflation and the value of the currency", story="Do the points lie close to the dashed line? Compare one year with 30 years.", source=f"{_data.PENN}; {_data.BANK}", line=False, equal=True, meaning=("the currency loses value as fast as prices rise", "the currency lost more value than its prices explain"), also={"Ecuador": sucre("the fall of the sucre is missing, and the point of Ecuador is too low")} if a < DOLLARS_SINCE else None)


# Crises of banks --------------------------------------------------------------------------------------------

BEFORE, YEARS, PEOPLE = 10, 10, 1.0
WITHOUT = {"Romania", "Democratic Republic of the Congo"}  # the World Bank shows no crisis for these two, and its source has some
CRISES = File(lambda: _data._bank_crises().rename(columns={"code": "iso3"}).assign(year=lambda t: t.start, one=1), {"one": "one"}, _data.CRISES)


def _paths(output: pd.DataFrame) -> pd.DataFrame:
    """For each country and each possible first year: the distance of output from the path of the ten years before, for the years 0 to 11."""
    logs, rows = np.log(output), {}
    for c in logs:
        s = logs[c].dropna()
        for t in range(int(s.index[0]) + BEFORE, int(s.index[-1]) - YEARS + 1):
            part = s.reindex(range(t - BEFORE, t + YEARS + 1))
            if part.notna().all():
                g = (s[t - 1] - s[t - BEFORE]) / (BEFORE - 1)
                rows[c, t] = [100 * (np.exp(s[k] - s[t - 1] - g * (k - t + 1)) - 1) for k in range(t - 1, t + YEARS + 1)]
    return pd.DataFrame.from_dict(rows, orient="index", columns=range(YEARS + 2)).set_axis(pd.MultiIndex.from_tuples(rows), axis=0)


def output_after_bank_crises(countries=None, *, country=None, since=None, until=None) -> After:
    """How far output is from its old path in the ten years after a crisis of banks.

    The old path goes on with the growth of the ten years before the crisis. The lines show the crisis in the middle, and countries without a crisis in the same years.
    countries: only crises in this group
    country: one country, with a line for each of its crises
    since, until: only crises that began in these years

    pm.facts.output_after_bank_crises()
    pm.facts.output_after_bank_crises("low income")
    pm.facts.output_after_bank_crises(country="Sweden")
    """
    typed = locals()
    when(since, until)
    a, b = year_of("since", since) or 0, year_of("until", until, True) or 9999
    t = PENN.table()
    people = t[t.time == 2000].set_index("country").population
    wide = t.pivot(index="time", columns="country", values="output")
    wide = wide[[c for c in wide if people.get(c, 0) >= PEOPLE and c not in WITHOUT]]
    paths = _paths(wide)
    crises = CRISES.table()
    starts = set(zip(crises.country, crises.time, strict=True))
    near = {(c, k + j) for c, k in starts for j in range(-YEARS, YEARS + 1)}
    calm = paths[[k not in near for k in paths.index]]
    middle = calm.groupby(level=1).median()
    chosen = None
    if countries is not None or country is not None:
        chosen = set(who(country, countries, [], t).names)
    crisis = paths[[k in starts and a <= k[1] <= b and (chosen is None or k[0] in chosen) for k in paths.index]]
    if crisis.empty:
        have = crises[crises.country.isin(chosen or [])]
        more = f" The list has crises there that began in {listed([str(k) for k in sorted(set(have.time))])}, but output needs ten years before and ten years after them." if len(have) else ""
        raise ValueError(f"There is no crisis of banks for this choice.{more} The graph has crises that began from {min(k[1] for k in paths.index if k in starts)} to {max(k[1] for k in paths.index if k in starts)}.")
    source = f"{_data.CRISES}; {_data.PENN}"
    about = "The old path goes on with the growth of the ten years before the crisis. Year 0 is the last year before the crisis."
    others = pd.DataFrame([middle.loc[k] for _, k in crisis.index])
    if country is not None and countries is None:
        path = pd.DataFrame({f"crisis of {k}": crisis.loc[(c, k)] for c, k in crisis.index})
        name = crisis.index[0][0]
        told = [f"Ten years after the crisis of {k} began, output of {the(name)} was {said(abs(crisis.loc[(c, k)].iloc[-1]))} percent {'below' if crisis.loc[(c, k)].iloc[-1] < 0 else 'above'} its old path." for c, k in crisis.index]
        return After("output_after_bank_crises", typed, path, unit="percent of the old path", what="distance of output from its old path", source=source, topic=f"Output after crises of banks in {the(name)}", story="Did output come back to its old path?", text=" ".join([*told, about]), zero=0, axis_name="Distance from the old path (percent)")
    path = pd.DataFrame({"with a crisis of banks": crisis.median(), "without a crisis in the same years": others.median()})
    band = pd.DataFrame({"low": crisis.quantile(0.25), "high": crisis.quantile(0.75)}) if len(crisis) >= 8 else None
    end = path.iloc[-1]
    n = len({c for c, _ in crisis.index})
    text = f"{len(crisis)} crises in {n} {'countries' if n > 1 else 'country'}, which began from {min(k for _, k in crisis.index)} to {max(k for _, k in crisis.index)}. Ten years after the start, output of the country in the middle is {said(abs(end.iloc[0]))} percent {'below' if end.iloc[0] < 0 else 'above'} its old path. Without a crisis, it is {said(abs(end.iloc[1]))} percent {'below' if end.iloc[1] < 0 else 'above'}. {about}"
    return After("output_after_bank_crises", typed, path, unit="percent of the old path", what="distance of output from its old path", source=source, topic="Output after crises of banks", story="Does output come back to its old path after a crisis of banks?", text=text, band=band, bold="with a crisis of banks", zero=0, axis_name="Distance from the old path (percent)")


__all__ = ["currency_value", "currency_crises", "inflation_and_currency_value", "real_exchange_rate", "output_after_bank_crises"]
