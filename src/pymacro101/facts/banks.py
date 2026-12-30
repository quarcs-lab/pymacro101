"""The interest rates of central banks. The library reads them from the internet, because their owner does not allow a copy."""

from __future__ import annotations

import pandas as pd

from pymacro101._words import near
from pymacro101.facts._ask import What, time_of, who
from pymacro101.facts._core import Facts
from pymacro101.facts._files import BANKS, BANKS_YEARLY
from pymacro101.facts._lines import Lines
from pymacro101.facts._panels import over_time
from pymacro101.facts._study import said
from pymacro101.facts._words import capital, the
from pymacro101.facts._years import Bars

RATE = What("rate", "central bank rate", "percent a year", (BANKS,), note="The rate is the one at the end of each month. For the United States, it is the average of the month. Japan has no rate in the years in which its central bank steered the amount of money.")
BESIDE = {
    "central bank rate": What("rate", "central bank rate", "percent a year", (BANKS_YEARLY,), label="central bank rate", note="The rate is the one of December."),
    "inflation": What("inflation", "inflation", "percent a year", (BANKS_YEARLY,), label="inflation"),
}
TWELVE = ["Mexico", "South Africa", "Indonesia", "Brazil", "Philippines", "Peru", "United States", "Poland", "Thailand", "Euro area", "Japan", "Switzerland"]


def _one_area(typed: dict) -> dict:
    """The euro area has one central bank."""
    name = typed.get("countries")
    return typed | {"countries": ["Euro area"]} if isinstance(name, str) and " ".join(name.lower().split()) in ("euro area", "the euro area", "eurozone") else typed


def central_bank_rate(countries=None, *, country=None, since=None, until=None, year=None, form="level", average=None, data=None) -> Lines:
    """The interest rate that a central bank chooses, month by month.

    since, until: a year, or a month such as since="2020-02"
    form: "level", or "change" for the change in percentage points over one year
    data: your own table with the columns country, year, and rate, in percent

    pm.facts.central_bank_rate()
    pm.facts.central_bank_rate(["Mexico", "Peru"], since=2015)
    pm.facts.central_bank_rate("all", year=2024)
    """
    return Lines("central_bank_rate", _one_area(locals()), RATE, ["Brazil", "United States", "Euro area", "Japan"], "2000-12", "2025-12", topic="central bank rate", shade=False, story="In which years did several central banks lower their rate at the same time?", story_year="Where is the rate of the central bank high? Is inflation high there too?")


def central_bank_rate_cuts(countries=None, *, country=None, since=None, until=None, data=None) -> Bars:
    """The rate of central banks before a crisis, and its lowest value in the crisis.

    since: the last month before the crisis, "2020-02" when you write nothing
    until: the last month of the crisis, "2021-06" when you write nothing
    data: your own table with the columns country, year, and rate, in percent

    pm.facts.central_bank_rate_cuts()
    pm.facts.central_bank_rate_cuts(["Bolivia", "Peru", "Chile"])
    pm.facts.central_bank_rate_cuts("all", since="2008-08", until="2009-12")
    """
    typed = _one_area(locals())
    if data is None:
        t, source = BANKS.table(), BANKS.source
        a, b = time_of("since", "2020-02" if since is None else since), time_of("until", "2021-06" if until is None else until, True)
        shown = [f"{i:%B %Y}" for i in (a, b)]
    else:
        from pymacro101.facts._own import own_table

        t, source = own_table(data, country, [RATE]), "your table"
        a, b = (int(t.time.min()) if since is None else int(since)), (int(t.time.max()) if until is None else int(until))
        shown = [str(a), str(b)]
    if a >= b:
        raise ValueError(f"since={since!r} needs to be earlier than until={until!r}.")
    w = t.pivot(index="time", columns="country", values="rate").sort_index()
    inside = w.loc[a:b]
    if len(inside) < 2 or inside.index[0] != (pd.Timestamp(a.year, a.month, 1) if data is None else a):
        raise ValueError(f"The data have the rates from {w.index[0]:%B %Y} to {w.index[-1]:%B %Y}. Choose since= and until= from these months." if data is None else "Your table does not have these years.")
    before, later = inside.iloc[0], inside.iloc[1:]
    frame = pd.DataFrame({"before": before, "lowest": later.min()})[before.notna() & later.iloc[-1].notna()]
    usual = TWELVE if data is None else list(frame.index)
    names = [i for i in who(country, typed["countries"], usual, t).names if i in frame.index]
    if not names:
        raise ValueError(f"The data have no central bank rate for this choice in {shown[0]}. They have {len(frame)} central banks, such as Mexico, Peru, and the euro area.")
    whats = {"before": What("before", f"rate in {shown[0]}", "percent a year", (), label=f"rate in {shown[0]}"), "lowest": What("lowest", f"lowest rate until {shown[1]}", "percent a year", (), label=f"lowest rate until {shown[1]}")}
    made = Bars("central_bank_rate_cuts", typed, frame, whats, usual, f"{shown[0]} to {shown[1]}", source=source, inside=f"from {shown[0]} to {shown[1]}", topic="cuts of central bank rates", story="Which central banks could cut the most: the ones with a high rate, or the ones with a rate near zero?", story_year="Which central banks could cut the most: the ones with a high rate, or the ones with a rate near zero?")
    cut = (frame.before - frame.lowest)[names]
    if len(cut) > 1:
        made.text += f" {int((cut > 0).sum())} of {len(cut)} central banks lowered their rate, by {near(cut.median(), 1):.1f} points in the middle."
    else:
        made.text = f"{capital(the(names[0]))}: {said(frame.before[names[0]], 2)} percent in {shown[0]}, and at the lowest {said(frame.lowest[names[0]], 2)} percent until {shown[1]}."
    return made


def central_bank_rate_and_inflation(countries=None, *, country=None, since=None, until=None, year=None, measure=None, data=None) -> Facts:
    """The rate of the central bank and inflation. When prices rise faster than the rate, borrowing is cheap.

    measure: "central bank rate", "inflation", or both
    data: your own table with the columns country, year, rate, and inflation, in percent

    pm.facts.central_bank_rate_and_inflation()
    pm.facts.central_bank_rate_and_inflation("Mexico", since=2005)
    pm.facts.central_bank_rate_and_inflation(["Brazil", "Peru", "Japan"], year=2022)
    """
    return over_time("central_bank_rate_and_inflation", _one_area(locals()), BESIDE, ["Brazil", "Türkiye"], 2019, 2024, several=["central bank rate", "inflation"], topic="central bank rate and inflation", story="Did the central bank raise its rate when prices rose faster? What happened to inflation later?", story_year="Where is the rate above inflation?")


__all__ = ["central_bank_rate", "central_bank_rate_cuts", "central_bank_rate_and_inflation"]
