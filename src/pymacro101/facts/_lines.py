"""Lines over the years, and bars for chosen years: one for each country, each group of countries, or each variable of one country."""

from __future__ import annotations

import inspect
import math
import re
from collections.abc import Callable
from dataclasses import dataclass, replace

import numpy as np
import pandas as pd

from pymacro101._live import NAME, Graph, pick, words
from pymacro101._look import ALONG, BLUE, GAP, GUESS, INK, SHIFT, axis
from pymacro101._table import Table
from pymacro101.facts._ask import (
    What,
    asked,
    by_of,
    choose,
    form_of,
    having,
    in_file,
    no_numbers,
    of_own,
    time_of,
    when,
    who,
    without,
    year_of,
    years_of,
)
from pymacro101.facts._core import Facts, digits, fine, once
from pymacro101.facts._countries import OWN, groups, listed, world
from pymacro101.facts._own import own_table, small
from pymacro101.facts._paper import first_of, numbers, paper, ratio_ticks
from pymacro101.facts._study import said
from pymacro101.facts._words import capital, clean, named, numbers_of, small_start, suggest, the

COLORS = (BLUE, ALONG, SHIFT, INK, GUESS, GAP, "#5a7d9a", "#b0413e", "#7a5195", "#3f7f3f")
MANY = 8  # more countries are gray lines around their middle
FEWEST = 3  # countries for the middle of a group
COVER = 0.9
NAMED = 30  # more bars have no names below them
PALE = "#c9c9c9"
LONGEST = 46  # letters that fit beside the vertical axis
HIDES = 20  # a number so many times larger than almost all others hides them
OTHER = 0.03  # two files with a larger difference than this have other numbers for one country
CHANGED = ("In which years did it move the most, and in which direction?", "Where did it move the most, and in which direction?")
LARGEST = "Which countries have the largest numbers, and what do they have in common?"
WHEN = "When was the number largest, and how large are the differences between these years?"
UNITS = {1: "years", 2: "dates", 4: "quarters", 12: "months", 52: "weeks"}
RECESSIONS = (  # of the United States, the first and the last month: National Bureau of Economic Research
    ("1929-09", "1933-03"), ("1937-06", "1938-06"), ("1945-03", "1945-10"), ("1948-12", "1949-10"), ("1953-08", "1954-05"), ("1957-09", "1958-04"), ("1960-05", "1961-02"), ("1970-01", "1970-11"),
    ("1973-12", "1975-03"), ("1980-02", "1980-07"), ("1981-08", "1982-11"), ("1990-08", "1991-03"), ("2001-04", "2001-11"), ("2008-01", "2009-06"), ("2020-03", "2020-04"),
)  # fmt: skip


@dataclass(frozen=True)
class Beside:
    """A line that belongs to another one: the average of all years, or growth of 2 percent a year."""

    name: str
    make: Callable[[pd.Series], pd.Series]
    forms: tuple[str, ...] = ("level", "log")


def slope(names: list[str]) -> int:
    """The names below bars stand at an angle when a phone has no room for them side by side."""
    return -45 if len(names) * max(len(i) for i in names) > 36 else 0


def short_unit(unit: str) -> str:
    """The unit without its details, but an index keeps its base: 2012 = 100."""
    parts = unit.split(", ")
    base = next((i.strip() for i in parts if "=" in i), None)
    return base or parts[0]


def together(names: list[str]) -> str:
    """real price of copper, tin, and coal, and not three times the same words"""
    cut = [i.split(" ") for i in names]
    n = next((k for k in range(min(map(len, cut))) if len({i[k] for i in cut}) > 1), 0) if len(names) > 1 else 0
    return f"{' '.join(cut[0][:n])} {listed([' '.join(i[n:]) for i in cut])}" if n > 1 and cut[0][n - 1] in ("of", "for", "in") else listed(names)


AVERAGE = Beside("average of these years", lambda s: pd.Series(s.mean(), s.index), ("level",))


class Lines(Facts):
    """The answer of a function that follows something over the years."""

    graphs = {"over time": "_draw"}
    tables = {"years": "_years_table", "countries": "_countries_table"}
    hint = ""  # what a line that goes up means, for the vertical axis
    rows = "years"  # what stands on the horizontal axis
    projected = projection = None
    always_measures = False  # one measure alone is still a line with the name of the measure
    several: tuple[str, ...] = ()
    lost: tuple = ()  # measures that one country does not have
    count: dict[str, int] = {}  # countries in each group
    small_groups: tuple[str, ...] = ()
    base_at = None  # the year with 100
    decades: tuple[str, ...] = ()  # what to know about decades with few years
    asked_whats: tuple = ()
    averaged = ""  # why months became years
    asked_ends: tuple = (None, None)
    as_book = False

    def __init__(
        self, function: str, typed: dict, what: What | dict[str, What], usual: list[str], start: object = None, end: object = None, *, year: object = None, several: list[str] | None = None, topic: str = "",
        model: str = "", story: str = "", story_one: str = "", beside: tuple[Beside, ...] = (), shade: bool = True, projected: tuple[int, str] | None = None, story_year: str = "",
    ):  # fmt: skip
        """usual, start, end, year: what the figure of the book shows. They count only when the student types no countries and no years.
        several: the measures that stand together in one graph of one country, when the student chooses none.
        projected: the first year that is a projection, and whose projection it is.
        story_year: the question for the bars of year=. Without it, the bars have a neutral question."""
        self.function, self.typed, self.model, self.story, self.topic = function, typed, model, story, topic
        self.by, self.average = by_of(typed.get("by")), typed.get("average")
        country, countries, own = typed.get("country"), typed.get("countries"), typed.get("data")
        if self.by in ("region", "income") and country is None and countries is None and own is None:
            countries = "all"
        self.whats = self._measures(what, typed.get("measure"), several, typed)
        self.several = tuple(what[i].column for i in several) if several and isinstance(what, dict) else ()
        self.as_book = as_book = country is None and countries is None and own is None
        if typed.get("year") is None and typed.get("since") is None and typed.get("until") is None:
            year, start, end = (None if self.by or self.average else year, start, end) if as_book else (None, None, None)
        else:
            year, start, end = typed.get("year"), typed.get("since"), typed.get("until")
            self.asked_ends = (start, end)
        if year is not None and (start is not None or end is not None):
            raise ValueError("Choose years with year=, or a period with since= and until=, and not both.")
        when(start, end)
        self.years = None if year is None else years_of(year)
        form = "level" if typed.get("form") is None else typed["form"]
        if self.years and len(self.years) == 1 and self.years[0][0] == self.years[0][1] and form == "index":
            raise ValueError(f"An index compares years, and here is only {self.years[0][0]}. Write two years, such as year=[{self.years[0][0] - 10}, {self.years[0][0]}], and the first one is 100.")
        if self.years and self.by == "decade":
            raise ValueError('by="decade" needs a period with since= and until=, and not year=.')
        if self.average is not None and (isinstance(self.average, bool) or not isinstance(self.average, (int, np.integer)) or self.average < 1):
            raise ValueError(f"average is a number of years, such as average=10, and not {self.average!r}.")
        if self.average and self.by == "decade":
            raise ValueError('by="decade" gives one number for ten years already. Leave out average=.')
        if self.average and self.years and any(a != b for a, b in self.years):
            raise ValueError("A period in year= gives one number for all of its years already. Leave out average=.")
        self.own = own is not None
        early = typed.get("since") if typed.get("since") is not None else min(a for a, _ in self.years) if self.years and not as_book else None
        self.file = None if self.own else self._choose(country, countries, usual, early)
        self.asked_whats = tuple(self.whats)  # before a file changes their unit
        self.whats = [in_file(w, self.file) for w in self.whats]
        for w in self.whats:
            self.form = form_of(form, w)
        table = own_table(own, country, self.whats) if self.own else self.file.table()
        if self.own:
            self.whats = [of_own(w) for w in self.whats]
        self.people = who(country, countries, list(dict.fromkeys(table.country)) if self.own else usual, table)
        self._look(table)
        self.what = self.whats[0]
        self.lines_of = "variables" if len(self.whats) > 1 or self.always_measures else "countries"
        if len(self.whats) > 1 and len(self.people.names) > 1 and self.years and len(self.years) == 1 and self.by is None:
            self.lines_of = "both"  # one year: a bar for each measure of each country
        elif len(self.whats) > 1 and len(self.people.names) > 1:
            names = [w.short for w in self.whats]
            some = f"{len(names)} measures, such as {names[0]} and {names[1]}" if len(names) > 4 else f"{len(names)} measures: {listed(names)}"
            raise ValueError(f"For one country, this graph shows {some}. For {len(self.people.names)} countries, choose one of them, such as measure={self._first_measure!r}, or one year with year=.")
        if self.lines_of == "variables" and len(self.whats) > len(COLORS) and not self.years:
            raise ValueError(f"A graph with {len(self.whats)} lines is hard to read. Choose at most {len(COLORS)} measures, or years with year=.")
        self.projection = projected if not self.own else None
        self.projected = self.projection if self.years is None and self.by is None else None
        self._read(table, start, end, as_book)
        if self.projected and self.projected[0] > int(self.end if not self.dated else self.end.year):
            self.projected = None
        self.beside = {b.name: b.make(self.path.iloc[:, 0].dropna()) for b in beside if self.years is None and self.by is None and self.path.shape[1] == 1 and self.form in b.forms and self.average is None}
        self.data = self.path.copy()
        self.worlds = (next(iter(self.graphs)),) if self._crowd else ()
        self.shade = shade and self.lines_country == "United States" and self.years is None and self.by is None
        self.text = self._said()
        if self.years and not as_book:
            self.story = "Which group has the largest number, and how large are the differences between the groups?" if self.by else story_year or (LARGEST if len(self.levels_of) > 1 else WHEN if len(self.path.columns) > 1 else "Is this number large or small? Compare it with other countries or with other years.")
        elif self.years and story_year:
            self.story = story_year
        elif story_one and self.lines_country:  # a question for one country, and not for a comparison
            self.story = story_one
        if self.form == "change" and not as_book and not self.story.startswith(CHANGED[0][:17]):
            self.story = CHANGED[self.years is not None]
        self.story = self._fitting(self.story)

    def _fitting(self, story: str) -> str:
        """A question about the ratio scale belongs to form="log", and with the level it says how to get one."""
        parts = re.split(r"(?<=[.?]) (?=[A-Z])", story)
        if self.form == "log":
            parts = [capital(i.removeprefix('With form="log", ')) for i in parts]
        elif self.form != "level" or self.years:
            parts = [i for i in parts if 'form="log"' not in i]
        return " ".join(parts) or story

    # What the student chose ----------------------------------------------------------------------------

    def _choose(self, country: object, countries: object, usual: list[str], start: object):
        """The file with all measures. A country may lack one of them in every file, and then the first measure decides."""
        first, end = self.whats[0], self.typed.get("until")
        columns = tuple(dict.fromkeys(w.column for w in self.whats))
        every = replace(first, files=tuple(dict.fromkeys(f for w in self.whats for f in w.files)))
        if len(self.whats) > 1 and (len(columns) < len(self.whats) or not any(set(columns) <= set(f.columns.values()) for f in every.files)):
            raise ValueError(f"{capital(listed([w.short for w in self.whats]) if len({w.short for w in self.whats}) > 1 else f'the {len(self.whats)} measures of {named(first.name)}')} come from different sources, so they need two graphs. Choose one measure.")
        found = choose(every, country, countries, usual, start, end, columns)
        names, _ = asked(country, countries)
        if len(self.whats) > 1 and self.typed.get("measure") is None and names and not {i.lower() for i in names} <= having(found, columns):
            other = choose(first, country, countries, usual, start, end)
            if {i.lower() for i in names} <= having(other, (first.column,)):
                return other
        return found

    def _look(self, table: pd.DataFrame) -> None:
        """Before all other questions: does the topic have these countries, and all of its measures for them?"""
        names = self.people.names
        if self.own:
            return
        good = [w for w in self.whats if w.column in table and table.loc[table.country.isin(names), w.column].notna().any()]
        files = tuple(dict.fromkeys(f for w in self.whats for f in w.files))
        if not good:
            gone = [i for i in names if i in self.people.asked] or names
            raise ValueError(self._none(gone))
        if len(good) < len(self.whats):
            gone = [w for w in self.whats if w not in good]
            if self.typed.get("measure") is not None:
                raise ValueError(no_numbers(replace(gone[0], files=tuple(f for f in gone[0].files if f is not self.file) or gone[0].files), names))
            self.whats, self.lost = good, tuple(gone)
        only = {f.country if not getattr(f, "plus", None) else None for f in files}
        if len(names) > 1 and len(only) == 1 and None not in only:
            here, others = the(only.pop()), [the(i) for i in names if i not in {f.country for f in files}]
            if self.by:
                raise ValueError(f"These numbers are about {here} alone, so there are no groups of countries. Leave out by=.")
            raise ValueError(f"These numbers are about {here} alone, so there is no comparison with {listed(others) if len(others) < 4 else f'{len(others)} other countries'}. Write only {here.removeprefix('the ')!r}, or use your own table with data=.")

    def _none(self, names: list[str]) -> str:
        files = tuple(dict.fromkeys(f for w in self.whats for f in w.files))
        return no_numbers(replace(self.whats[0], files=files), names)

    def _measures(self, what: What | dict[str, What], typed: object, several: list[str] | None, all_typed: dict) -> list[What]:
        if isinstance(what, What):
            return [what]
        self._first_measure = next(iter(what))
        if typed is None:
            return [what[i] for i in several] if several else [what[self._first_measure]]
        names = [typed] if isinstance(typed, str) else list(typed) if isinstance(typed, (list, tuple)) else [str(typed)]
        found = []
        for i in names:
            word = " ".join(str(i).lower().replace("_", " ").split())
            key = next((k for k, w in what.items() if word in (k.lower(), w.name.lower(), w.short.lower())), None)
            if key is None:
                raise ValueError(f"There is no measure {i!r} here.{suggest(word, what)} You can choose: {', '.join(repr(k) for k in what)}.")
            if what[key] not in found:
                found.append(what[key])
        if len({(w.unit.split(",")[0], w.kind) for w in found}) > 1 and str(all_typed.get("form")).lower() not in ("growth", "index"):
            raise ValueError(f"{capital(listed([w.short for w in found]))} have different units, so they need two graphs. Choose one measure.")
        return found

    @property
    def lines_country(self) -> str | None:
        """The one country of the whole graph, or None."""
        return self.levels_of[0] if len(self.levels_of) == 1 else None

    @property
    def _crowd(self) -> bool:
        return self.lines_of == "countries" and self.path.shape[1] > MANY if self.years is None else len(self.path) > NAMED

    # The numbers ---------------------------------------------------------------------------------------

    def _read(self, table: pd.DataFrame, start: object, end: object, as_book: bool) -> None:
        dated = isinstance(table.time.iloc[0], pd.Timestamp)
        names = [i for i in self.people.names if i in set(table.country)]
        if self.lines_of == "both":
            self._bars_of_measures(table, names, as_book)
            return
        if self.lines_of == "variables":
            wide = table[table.country == self.people.names[0]].set_index("time")[[w.column for w in self.whats]].rename(columns={w.column: capital(w.short) for w in self.whats}).sort_index()
            names = list(wide)
        else:
            keep = [*names, *(["United States"] if self.form == "relative" else [])]
            wide = table[table.country.isin(keep)].pivot(index="time", columns="country", values=self.what.column)
        wide = wide.dropna(how="all")
        if wide.empty:
            raise ValueError(no_numbers(self.what, self.people.names, list(dict.fromkeys(table.country))) if self.own else self._none(self.people.names))
        if self.form == "relative" and (self.lines_of == "variables" or names == ["United States"]):
            raise ValueError(f'form="relative" compares other countries with the United States. Choose them, such as ["Bolivia", "Japan"]{", and one measure with measure=" if self.lines_of == "variables" else ""}.')
        if self.form == "relative" and "United States" not in wide:
            raise ValueError('form="relative" compares with the United States, and these data do not have it. Try form="index".')
        self.step = 1
        if dated:
            gap = float(np.median(np.diff(wide.index.to_numpy()).astype("timedelta64[D]").astype(float))) if len(wide) > 1 else 365
            self.step = 52 if gap < 10 else 12 if gap < 45 else 4 if gap < 120 else 2 if gap < 250 else 1
            crowd = self.lines_of == "countries" and len(names) > MANY
            if self.step > 1 and (self.years or self.by or crowd):
                why = f"because there are more than {MANY} countries" if crowd and not self.by and not self.years else ""
                for name, v in (("since", start), ("until", end)):
                    if isinstance(v, str) and not re.fullmatch(r"\s*\d{4}\s*", v):
                        raise ValueError(f"Here the graph has yearly averages, {why or 'because of by='}, so months and quarters are not possible. Write {name}={year_of(name, v)}, or {'choose fewer countries' if why else 'leave out by='}.")
                unit = UNITS[self.step] if self.step != 2 else "numbers"
                self.averaged = f"These are yearly averages, {why}." if why else f"Each year is the average of its {unit}."
                wide = self._yearly(wide)
                dated = False
            elif self.step in (4, 12):
                wide = wide.asfreq("QS" if self.step == 4 else "MS")
        if not dated:
            self.step = 1
            wide = wide.reindex(range(int(wide.index.min()), int(wide.index.max()) + 1))
        self.dated = dated
        first, last = self._ends(wide, start, end)
        if self.lines_of == "variables" and self.form == "index" and len(whole := wide.loc[first:last].dropna()):
            first = whole.index[0]  # all variables need the same first year, or their indexes do not fit together
        inside = wide.loc[first:last]
        self.wide = wide
        if self.years:
            self._bars(wide, names, as_book)
            return
        good = [i for i in names if i in wide and inside[i].notna().sum() >= 2]
        self.missing = [i for i in self.people.asked if self.lines_of == "countries" and i not in good]
        if not good:
            mine = wide[[i for i in names if i in wide]].dropna(how="all")
            who_ = listed([the(i) for i in self.people.names[:3]]) if len(self.people.names) < 4 else f"these {len(self.people.names)} countries"
            if start is not None and len(inside.dropna(how="all")) == 1:
                when_ = self._time(inside.dropna(how="all").index[0])
                bars = self.step == 1 and "year" in inspect.signature(self._call(self.function)).parameters
                raise ValueError(f"A line needs more than one {UNITS[self.step].removesuffix('s')}, and here is only {when_}. {f'For bars of one year, write year={when_}.' if bars else 'Choose a longer period.'}")
            why = " ".join(w.about[i] for w in self.whats for i in self.people.asked if i in w.about)
            raise ValueError(f"The data have too few {numbers_of(self.what.name)} for {who_} in this period. They begin {self._on(mine.index[0])} and end {self._on(mine.index[-1])}." + (f" {why}" if why else ""))
        self.levels = wide[good]
        self.levels_of = good if self.lines_of == "countries" else [self.people.names[0]]
        self.path = self._formed(wide, good, first).loc[first:last].dropna(how="all")
        if self.path.empty:
            mine = self.levels.dropna(how="all")
            more = f" With average={self.average}, each number needs {self.average} years before it." if self.average else ""
            raise ValueError(f"There are too few {UNITS[self.step]} for form={self.form!r} here.{more} The data begin {self._on(mine.index[0])} and end {self._on(mine.index[-1])}. Choose a longer period.")
        if self.by == "decade":
            self.path = self._decades(first, last)
        elif self.by:
            self.path = self._middles(self.path)
        self.path = self.path.dropna(axis=1, how="all")
        self.path.index.name = "decade" if self.by == "decade" else {1: "year", 2: "date", 4: "quarter", 12: "month", 52: "week"}[self.step]
        self.path.columns.name = None
        self.start, self.end = self.path.index[0], self.path.index[-1]
        if self.lines_of == "countries" and self.by is None:
            self.levels_of = [i for i in good if i in self.path]
            self.missing += [i for i in self.people.asked if i in good and i not in self.path]

    def _yearly(self, wide: pd.DataFrame) -> pd.DataFrame:
        """The average of each year with at least 80 percent of its months."""
        g = wide.groupby(wide.index.year)
        return g.mean().where(g.count() >= 0.8 * self.step) if self.step > 2 else g.mean()

    def _ends(self, wide: pd.DataFrame, start: object, end: object) -> tuple:
        if self.dated:
            a, b = time_of("since", start), time_of("until", end, True)
            if a is not None and self.step == 4:  # June belongs to the second quarter
                a = a.to_period("Q").start_time
            return wide.index[0] if a is None else a, wide.index[-1] if b is None else b
        a, b = (v if v is None or isinstance(v, (int, np.integer)) else time_of(n, v).year for n, v in (("since", start), ("until", end)))
        return wide.index[0] if a is None else a, wide.index[-1] if b is None else b

    def _formed(self, wide: pd.DataFrame, names: list[str], first: object, exact: bool = False) -> pd.DataFrame:
        w, n = wide[names], self.step * (self.average or 1)
        if self.dated and self.step == 2 and (self.form in ("growth", "change") or self.average):
            raise ValueError("The dates of these numbers are not equally far apart, so a change over one year is not possible. Compare years with year=, such as year=[2005, 2025].")
        if self.form in ("growth", "log", "index", "relative") and (low := w.columns[(w <= 0).any()]).size:
            raise ValueError(f'form="{self.form}" needs numbers above zero, and the numbers of {named(self.what.name) if self.lines_of == "countries" else small_start(low[0])} are zero or below in some {UNITS[self.step]}. Try form="level".')
        if self.form == "growth":  # over one year, or over the years of average=, as a rate for one year
            return 100 * ((w / w.shift(n)) ** (self.step / n) - 1)
        if self.form == "change":
            w = w.diff(self.step)
        elif self.form == "relative":
            w = 100 * w.div(wide["United States"], axis=0)
        if self.average and self.average > 1:
            w = w.rolling(n).mean()
        if self.form == "index":  # after the average, so that the first number is 100
            self.base_at = first if exact else self._first_common(w.loc[first:])
            base = w.loc[self.base_at] if self.base_at is not None else w.loc[first:].bfill().iloc[0]
            w = 100 * w / base
        return w

    def _first_common(self, w: pd.DataFrame) -> object:
        """The first year in which all countries have a number, or almost all of a large group. None when there is no such year."""
        have = w.notna()
        good = have.mean(axis=1) >= (1 if w.shape[1] <= MANY else COVER)
        if self.people.marked in w:
            good &= have[self.people.marked]
        return good.index[good][0] if good.any() else None

    def _decades(self, first: int, last: int) -> pd.DataFrame:
        """One number for each ten years: an average, or the constant rate of growth that gives the same rise."""
        rows, few, gone = {}, [], []
        source = self.levels if self.form == "growth" else self.path
        for a in range(first // 10 * 10, last + 1, 10):
            w = source.loc[max(a, first) : min(a + (10 if self.form == "growth" else 9), last)].dropna(how="all")
            if not len(w):
                continue
            if len(w) < 5:
                gone.append(f"the {a}s")
            elif self.form == "growth":
                rows[a] = 100 * ((w.iloc[-1] / w.iloc[0]) ** (1 / (w.index[-1] - w.index[0])) - 1)
            else:
                rows[a] = w.mean().where(w.notna().sum() >= COVER * len(w))
            if 5 <= len(w) < 10:
                few.append(f"the {a}s ({w.index[0]} to {w.index[-1]})")
        if not rows:
            raise ValueError('by="decade" needs at least five years. Choose a longer period.')
        self.decades = (*([f"With fewer years: {listed(few)}."] if few else []), *([f"{capital(listed(gone))} are left out, because they have fewer than five years with data."] if gone else []))
        return pd.DataFrame(rows).T

    def _middles(self, t: pd.DataFrame, least: float = COVER) -> pd.DataFrame:
        """The median country of each group, always of the same countries, so that a line does not move because a country comes in."""
        g = groups().set_index("country")
        column = g["region" if self.by == "region" else "income"]
        full = t.dropna(axis=1, thresh=math.ceil(least * len(t)))
        self.count, out, small = {}, {}, []
        order = ["high", "upper middle", "lower middle", "low"] if self.by == "income" else sorted(column.dropna().unique())
        for name in order:
            mine = [i for i in full if column.get(i) == name]
            label = f"{name.capitalize()} income" if self.by == "income" else name
            if len(mine) >= FEWEST:
                out[label], self.count[label] = full[mine].median(axis=1), len(mine)
            elif any(column.get(i) == name for i in self.people.names):
                small.append(label)
        self.small_groups = tuple(small)
        if not out:
            if not self.own and self.file.country:
                raise ValueError(f"These numbers are about {the(self.file.country)} alone, so there are no groups of countries. Leave out by=.")
            raise ValueError("No group has three countries with data for almost all of these years. Choose a later start, or more countries.")
        return pd.DataFrame(out)

    def _bars(self, wide: pd.DataFrame, names: list[str], as_book: bool) -> None:
        """One number for each country and each year, or for the average of a period."""
        out = {}
        for a, b in self.years:
            key = str(a) if a == b else f"{a} to {b}"
            if a not in wide.index or b not in wide.index:
                raise ValueError(f"The data have the years {wide.index[0]} to {wide.index[-1]}, and not {key}.")
            here = [i for i in names if i in wide]
            if self.form == "growth" and a != b:
                out[key] = 100 * ((wide[here].loc[b] / wide[here].loc[a]) ** (1 / (b - a)) - 1)
            elif self.form == "change" and a != b:
                out[key] = wide[here].loc[b] - wide[here].loc[a]
            else:
                t = self._formed(wide, here, wide.index[0] if self.form != "index" else self.years[0][0], True).loc[a:b]
                out[key] = t.mean().where(t.notna().sum() >= COVER * len(t))
        t = pd.DataFrame(out)
        t = t.dropna() if self.lines_of == "countries" and len(names) > MANY else t.dropna(how="all")
        if t.empty:
            mine = wide[[i for i in names if i in wide]].dropna(how="all")
            who_ = listed([the(i) for i in self.people.names[:3]]) if len(self.people.names) < 4 else f"these {len(self.people.names)} countries"
            why = " ".join(w.about[i] for w in self.whats for i in self.people.asked if i in w.about)
            raise ValueError(f"The data have no {numbers_of(self.what.name)} for {who_} in {listed(list(out))}. They have the years {mine.index[0]} to {mine.index[-1]}." + (f" {why}" if why else ""))
        if self.what.kind == "index" and self.form in ("level", "log") and len(t) > 1 and t.shape[1] == 1 and t.iloc[:, 0].round(6).nunique() == 1:
            raise ValueError(f"The index is {digits(t.iloc[0, 0]):g} for every country in {t.columns[0]}, because this is its base. Choose another year, or two years with form=\"index\".")
        self.missing = [i for i in self.people.asked if self.lines_of == "countries" and i not in t.index]
        self.levels_of = list(t.index) if self.lines_of == "countries" else [self.people.names[0]]
        self.levels = wide
        if self.by:
            t = self._middles(t.T, 1.0).T
        elif not as_book:
            t = t.sort_values(t.columns[-1], ascending=False)
        t.index.name, t.columns.name = "group" if self.by else "country" if self.lines_of == "countries" else "", None
        self.path, self.start, self.end = t, self.years[0][0], self.years[-1][1]
        self.graphs, self.tables = {"countries": "_draw_bars"}, {"countries": "_bars_table"}

    def _bars_of_measures(self, table: pd.DataFrame, names: list[str], as_book: bool) -> None:
        """One year, or the average of one period: for each country one number of each measure."""
        out = {}
        whats, people = self.whats, self.people
        for w in whats:
            self.what, self.lines_of = w, "countries"
            try:
                self._read(table, None, None, as_book)
            except ValueError:  # none of these countries has this measure in this year
                self.lost += (w,)
                continue
            out[capital(w.short)] = self.path.iloc[:, 0]
        if not out:
            self._read(table, None, None, as_book)  # says why
        whats = self.whats = [w for w in whats if w not in self.lost]
        self.years_said = self.path.columns[0]
        self.what, self.lines_of = whats[0], "both"
        t = pd.DataFrame(out).dropna(how="all")
        t = t.loc[[i for i in names if i in t.index]] if as_book else t.sort_values(t.columns[0], ascending=False)
        t.index.name, self.levels_of = "country", list(t.index)
        self.missing = [i for i in people.asked if i not in t.index]
        self.path = t

    # Words ---------------------------------------------------------------------------------------------

    def _time(self, t: object, long: bool = True) -> str:
        if not isinstance(t, pd.Timestamp):
            return str(int(t))
        step = self.step
        if step == 4:
            return f"{t.year} Q{t.quarter}"
        if step in (1, 2, 12):
            return f"{t:%B %Y}" if long else f"{t:%Y-%m}"
        return f"{t:%B} {t.day}, {t.year}" if long else f"{t:%Y-%m-%d}"

    def _on(self, t: object) -> str:
        """in 1990, in June 2008, on January 3, 2007, or in the 1990s"""
        return f"{'on' if isinstance(t, pd.Timestamp) and self.step == 52 else 'in'} {'the ' if self.by == 'decade' else ''}{self._time(t)}{'s' if self.by == 'decade' else ''}"

    def _in_years(self, key: str) -> str:
        """In 2010, or for a period: its average, its growth, or its change."""
        if " to " not in key:
            return f"In {key}"
        return f"From {key}" if self.form in ("growth", "change") else f"In the average of {key}"

    @property
    def _last_year(self) -> int:
        return self.end.year if isinstance(self.end, pd.Timestamp) else int(self.end) + (9 if self.by == "decade" else 0)

    @property
    def source(self) -> str:
        return OWN if self.own else self.file.said

    @property
    def unit(self) -> str:
        change = "percentage points" if self.what.unit.startswith("percent") else self.what.unit
        return {"growth": "percent a year", "change": change, "index": f"{self._base} = 100", "relative": "United States = 100"}.get(self.form, self.what.unit)

    @property
    def _base(self) -> str:
        if self.years:
            return str(self.years[0][0])
        if self.base_at is None:
            return "first year of each country"
        return self._time(self.base_at)

    @property
    def title(self) -> str:
        one = len(self.whats) == 1
        name = self.what.name if one else self._topic_of_measures()
        if self.form in ("growth", "change"):
            name = named(name) if one else small_start(name)
        else:
            name = name.removeprefix("the ")
        t = {"growth": f"Growth of {name}", "change": f"Change of {name}", "relative": f"{capital(name)}, compared with the United States"}.get(self.form, capital(name))
        where = "" if not self.lines_country else " in your data" if self.lines_country == "My data" else f" in {the(self.lines_country)}"
        by = {"region": " by region", "income": " by income group", "decade": " by decade"}.get(self.by or "", "")
        front, colon, measures = t.partition(": ")  # Money growth in Japan: M1 and M2
        return front + where + by + colon + measures

    def _topic_of_measures(self) -> str:
        """The name of the topic, or for chosen measures their names, with the topic in front when they do not say it."""
        names = together([w.short for w in self.whats])
        if not self.topic:
            return names
        if self.typed.get("measure") is None and not self.lost or len(self.whats) > 4 or {w.column for w in self.whats} == set(self.several):
            return self.topic
        main = [i for i in re.findall(r"[a-z]{4,}", self.topic.lower()) if i not in ("with", "from", "their")]
        gone = [i for i in main if i[:5] not in names.lower()]
        return f"{self.topic}: {names}" if len(gone) > len(main) / 2 else names

    @property
    def _back(self) -> str:
        """What follows a number: percent, points, or nothing."""
        points = self.what.unit.startswith("percentage points")
        percent = self.what.unit.startswith("percent") and not points
        size = " points" if points else self.what.after or (f" {self._size[0]}" if self._size else "")
        return {"growth": " percent", "change": " points" if percent else size, "index": "", "relative": " percent"}.get(self.form, " percent" if percent else size)

    @property
    def _size(self) -> tuple[str, str] | None:
        """Of a unit such as millions of people, or trillions of dollars: the word after a number, and the sign in front of it."""
        found = re.match(r"(thousand|million|billion|trillion|year)s? of ((?:US )?dollars)?", self.what.unit)
        return (f"{found[1]}s" if found[1] == "year" else found[1], "$" if found[2] else "") if found else None

    def _number(self, v: float) -> str:
        level = self.form in ("level", "log")
        if v and abs(v) < 0.005 and level:
            return "almost 0" + self._back
        if level and self._size and not self.what.after:
            text = f"{self._size[1]}{said(v) if abs(v) >= 1 or v == 0 else said(v, 2)}"
        elif level:
            text = f"${v:,.0f}" if self.what.money and abs(v) >= 100 else ("$" if self.what.money else "") + said(v, 2 if 0 < abs(v) < 1 or self.what.kind == "ratio" and abs(v) < 10 else 1)
        else:
            text = said(v, 2) if self.form == "change" and self.what.kind == "ratio" and 0.005 <= abs(v) < 10 else fine(v)
        text = text.replace("$−", "−$").replace("$-", "−$")
        back = self._back
        return text + (" point" if back == " points" and text in ("1", "−1") else back)

    def _countries_said(self) -> str:
        if self.by in ("region", "income"):
            span = "" if self.years and all(a == b for a, b in self.years) else " for almost all of these years"
            return f"{sum(self.count.values())} {self.people.words or 'countries'} with data{span}"
        n = len(self.levels_of)
        if n > 1 and self.people.words and self.people.marked and self.people.added:
            return f"{n - 1} {self.people.words}, and {the(self.people.marked)}"
        if n > 2 and "Euro area" in self.levels_of:  # it is no country
            return f"{n - 1} {self.people.words or 'countries'} and the euro area"
        if n == 2 and not self.people.words:
            return listed([the(i) for i in self.levels_of])
        return f"{n} {self.people.words or 'countries'}" if n > 1 else the(self.levels_of[0])

    def _span_said(self) -> str:
        if self.start == self.end:
            return f"the {self._time(self.start)}s" if self.by == "decade" else self._time(self.start)
        return f"the {self._time(self.start)}s to the {self._time(self.end)}s" if self.by == "decade" else f"{self._time(self.start)} to {self._time(self.end)}"

    @property
    def _is_index(self) -> bool:
        return self.form == "index" or self.what.kind == "index" and self.form in ("level", "log")

    def _line_said(self, i: str) -> str:
        s = self.path[i].dropna()
        a, b = s.index[0], s.index[-1]
        who_ = i if self.by in ("region", "income") or self.lines_of == "variables" else capital(the(i))
        if len(s) == 1:
            return f"{who_}: {self._number(s.iloc[0])} {self._on(a)}."
        if self._is_index:  # an index says nothing without its years
            return f"{who_}: from {self._number(s.iloc[0])} {self._on(a)} to {self._number(s.iloc[-1])} {self._on(b)}."
        label = f"the {a}s to the {b}s" if self.by == "decade" else f"{self._time(a)} to {self._time(b)}"
        return f"{who_}: from {self._number(s.iloc[0])} to {self._number(s.iloc[-1])}, {label}."

    def _most_and_least(self, s: pd.Series) -> str:
        """Switzerland has the largest number, 46.9 percent, and Taiwan the smallest, −60.3 percent."""
        s = s.dropna().sort_values(ascending=False)
        name = the if self.by not in ("region", "income") else lambda i: f"the {small_start(i)} group" if self.by == "income" else i
        if self._number(s.iloc[0]) == self._number(s.iloc[-1]):
            return f"all numbers are {self._number(s.iloc[0])}."
        if self._is_index:  # each country has its own index, so a high number is much growth, and not a high level
            return f"the index of {name(s.index[0])} is the highest, {self._number(s.iloc[0])}, and the index of {name(s.index[-1])} the lowest, {self._number(s.iloc[-1])}. A higher index means more growth since the base year, and not a higher level."
        return f"{name(s.index[0])} has the largest number, {self._number(s.iloc[0])}, and {name(s.index[-1])} the smallest, {self._number(s.iloc[-1])}."

    def _groups_said(self) -> list[str]:
        """How many countries stand behind each group, and which groups have too few."""
        if self.by not in ("region", "income") or not self.count:
            return []
        name = small_start if self.by == "income" else str
        found = [f"Countries in each group: {listed([f'{name(i)} {n}' for i, n in self.count.items()])}."]
        if self.small_groups:
            later = not self.years and self.asked_ends[0] is None and self._span > 40
            found.append(f"Too few countries with data: {listed([name(i) for i in self.small_groups])}.{' A later start, such as since=1990, has more countries.' if later else ''}")
        return found

    @property
    def _front(self) -> str:
        """The text above a graph. The sizes of the groups go below it, because a phone has little room."""
        text = self.text
        for i in self._groups_said():
            text = text.replace(f" {i}", "", 1)
        return text

    @property
    def _below(self) -> str:
        return " ".join([f"{capital(self._countries_said())}.", *self._groups_said()])

    def _bars_said(self) -> list[str]:
        parts, last = [], self.path.columns[-1]
        s = self.path[last].dropna().sort_values(ascending=False)
        if self.lines_of == "both":
            parts.append(f"{capital(self._countries_said())}, {self.years_said}.")
            named_ = [self.people.marked] if self.people.marked in self.path.index else list(self.path.index)[:3]
            words_ = {capital(w.short): w.short for w in self.whats}
            for i in named_:
                parts.append(f"{capital(the(i))}: {listed([f'{words_.get(k, k)} {self._number(v)}' for k, v in self.path.loc[i].dropna().items()])}.")
            return parts

        def told(k: str) -> str:
            return small_start(self._in_years(k))

        if self.lines_of == "variables":
            parts += [f"{i}: {listed([f'{self._number(v)} {told(k)}' for k, v in self.path.loc[i].dropna().items()])}." for i in s.index]
        else:
            if len(s) > 1:
                parts.append(f"{capital(self._countries_said())}.")
                parts.append(f"{self._in_years(last)}, {self._most_and_least(s)}")
            marked = self.people.marked if self.people.marked in s.index else s.index[0] if len(s) == 1 else None
            if marked and not (self.path.shape[1] == 1 and len(s) > 1 and marked in (s.index[0], s.index[-1])):  # it stands in the sentence before
                parts.append(f"{marked if self.by else capital(the(marked))}: {listed([f'{self._number(v)} {told(k)}' for k, v in self.path.loc[marked].dropna().items()])}.")
        if self.form in ("growth", "change") and any(a == b for a, b in self.years):
            word = "rate of growth" if self.form == "growth" else "change"
            singles = [str(a) for a, b in self.years if a == b]
            parts.append(f"{'Each number' if len(singles) == len(self.years) else 'A number for one year'} is the {word} from the year before." + (f" For the {word} between two years, write year=({singles[0]}, {singles[-1]})." if len(singles) > 1 and singles[0] < singles[-1] else ""))
        return parts

    def _lines_said(self) -> list[str]:
        parts, several = [], self.path.shape[1] > 1
        names = [self.people.marked] if self.people.marked in self.path and len(self.whats) == 1 else list(self.path)[: 6 if self.lines_of == "variables" else 3]
        if several:
            parts.append(f"{capital(self._countries_said())}, {self._span_said()}.")
        if self.by in ("region", "income"):
            last = self.path.iloc[-1].dropna()
            parts.append(f"{capital(self._on(self.path.index[-1]))}, {self._most_and_least(last)}" if len(last) > 1 else self._line_said(names[0]))
        else:
            told = f", {self._span_said()}."  # said once for all lines
            parts += [self._line_said(i).replace(told, ".") if several else self._line_said(i) for i in names]
        if not several and len(s := self.path.iloc[:, 0].dropna()) > 4:
            ends = {self._number(s.iloc[0]), self._number(s.iloc[-1])}
            told = [f"{name} number is {self._number(s[k])} {self._on(k)}" for name, k in (("the largest", s.idxmax()), ("the smallest", s.idxmin())) if k not in (s.index[0], s.index[-1]) and self._number(s[k]) not in ends]
            parts += [f"{capital(' and '.join(told))}."] if told else []
        return parts + self._hidden()

    def _hidden(self) -> list[str]:
        """A few numbers can be so large that all others look like zero: the hyperinflation of 1985."""
        if self.by or self.form == "log" or self._crowd:
            return []
        every = self.path.abs().stack().dropna()
        if len(every) < 10 or every.max() <= HIDES * every.quantile(0.9):
            return []
        if self.what.kind != "rate" or self.form == "index":  # an amount or an index: the ratio scale shows large and small numbers together
            forms = ["index", "log"] if self.form == "level" and self.path.shape[1] > 1 else ["log"]
            return [f"A few numbers are so large that they hide the others. Try {' or '.join(f'form={chr(34)}{i}{chr(34)}' for i in forms)}."]
        at, name = every.idxmax()
        rest, start = self.path, None
        while len(rest) > 10:
            v = rest.abs().stack().dropna()
            if not len(v) or v.max() <= 8 * v.quantile(0.9):
                break
            k = v.idxmax()[0]
            rest = rest.loc[rest.index > k]
            start = rest.index[0] if len(rest) else None
        most = self._number(self.path.loc[at, name])
        text = f"The number of {self._time(at)} hides" if self.path.shape[1] == 1 else f"The number of {the(name)} {self._on(at)}, {most}, hides"
        text += f" the other {UNITS[self.step]}."
        if start is not None and len(rest) >= 10:
            typed = repr(self._time(start, long=False)) if self.dated else str(int(start))
            return [f"{text} Try since={typed}."]
        return [f"{text} Choose other years with since= and until=."]

    def _limits_said(self) -> list[str]:
        """The student asked for earlier or later years than the data have."""
        start, end = self.asked_ends
        if self.years or self.by == "decade" or start is None and end is None:
            return []
        have = self.levels.dropna(how="all").index
        told = []
        if start is not None and have[0] > (time_of("since", start) + pd.Timedelta(days=400 / self.step) if self.dated else year_of("since", start)):
            told.append(f"begin {self._on_data(have[0])}")
        if end is not None and have[-1] < (time_of("until", end, True) - pd.Timedelta(days=400 / self.step) if self.dated else year_of("until", end, True)):
            told.append(f"end {self._on_data(have[-1])}")
        return [f"These data {' and '.join(told)}."] if told else []

    def _on_data(self, t: object) -> str:
        return f"in {int(t)}" if not isinstance(t, pd.Timestamp) else self._on(t)

    def _elsewhere(self) -> list[str]:
        """A country without data here can have some in another file of the topic, and a country can have other numbers when it is alone."""
        if self.own or self.by in ("region", "income"):
            return []
        first = self.whats[0]
        files = tuple(dict.fromkeys(f for w in self.whats for f in w.files if f is not self.file))
        columns = tuple(w.column for w in self.whats)
        found = []
        for i in self.missing[:3]:
            if i.lower() not in having(self.file, columns) and any((f.kept or f.country) and i.lower() in having(f, (first.column,)) for f in files if first.column in f.columns.values()):
                found.append(f"{capital(the(i))} has only another kind of number for this topic, so it is not in this graph. See it alone, with country={i!r}.")
        if len(self.levels_of) < 2 or self.form not in ("level", "log", "change"):
            return found
        other: dict[str, list[str]] = {}
        every = replace(first, files=(self.file, *files) if self.file not in first.files else first.files)
        start = self.typed.get("since") if self.years is None else min(a for a, _ in self.years)
        for i in [i for i in self.people.asked if i in self.levels_of][:4] if not self.as_book else []:
            f = choose(every, i, None, None, start, self.typed.get("until"), columns)
            if f is self.file or not f.kept or first.column not in f.columns.values() or in_file(self._typed_what(first), f).unit != first.unit:
                continue
            a, b = (self._by_year(t, i, first.column) for t in (f.table(), self.file.table()))
            both = a.index.intersection(b.index)
            begin = self.start.year if isinstance(self.start, pd.Timestamp) else int(self.start)
            both = both[(both >= begin) & (both <= self._last_year)]
            if len(both) and (a[both] - b[both]).abs().mean() > OTHER * b[both].abs().mean():
                other.setdefault(f.said, []).append(i)
        for source, names in other.items():
            found.append(f"Alone, {listed([the(i) for i in names])} {'has' if len(names) == 1 else 'have'} other numbers here, from {source}.")
        return found

    def _typed_what(self, w: What) -> What:
        return next((i for i in self.asked_whats if i.column == w.column), w)

    @staticmethod
    def _by_year(t: pd.DataFrame, country: str, column: str) -> pd.Series:
        s = t[t.country == country].set_index("time")[column].dropna()
        return s.groupby(s.index.year).mean() if len(s) and isinstance(s.index[0], pd.Timestamp) else s

    def _notes_said(self) -> str:
        """What a reader has to know about the measures and the file of this answer."""
        if self.own:  # a table of the student has its own meaning
            return ""
        columns = tuple(w.column for w in self.whats)
        file = self.file.noted(columns) if hasattr(self.file, "noted") else self.file.notes
        last = getattr(self.file, "last", "")
        if last:
            end = self.file.table().time.max()
            seen = [b for _, b in self.years] if self.years else [self._last_year]
            last = last if (end.year if isinstance(end, pd.Timestamp) else int(end)) in seen else ""
        notes = [w.note_change if self.form == "change" and w.note_change else w.note for w in self.whats]
        if self.lines_of == "countries" and len(self.people.names) == 1:  # a sentence about a comparison of countries
            notes = [re.sub(r"(Each|Every) country has its own index[^.]*\. ?", "", i) for i in notes]
        return once(*notes, file, last, *(text for w in self.whats for i, text in w.about.items() if i in self.people.asked))

    def _said(self) -> str:
        parts = self._bars_said() if self.years else self._lines_said()
        if self.average and self.average > 1:
            parts.append(f"Each number is the {'yearly rate of growth' if self.form == 'growth' else 'average'} of the {self.average} years that end there.")
        if self.by == "decade":
            parts.append(f"Each number is the {'yearly rate of growth' if self.form == 'growth' else 'average'} of ten years.")
            parts += self.decades
        if self.averaged:
            parts.append(self.averaged)
        elif self.dated and self.step in (4, 12, 52) and self.form in ("growth", "change") and not self.average:
            each = f"Each {UNITS[self.step][:-1]} is compared with the same {UNITS[self.step][:-1]} one year before."
            parts += [each] if each not in self._notes_said() else []
        if self.by in ("region", "income"):
            parts.append("Each number is the one of the median country of a group, and every country counts the same.")
            parts += self._groups_said()
            parts.append("The groups are the ones of the World Bank of today.")
            if self.typed.get("data") is None and len(self.path) > 1 and not self.years and "year" in self.typed:
                parts.append("The lines follow the same countries in all years. For one year alone, year= takes all countries with data, so its numbers can be a little different.")
        elif self.people.words not in ("", "countries") and len(self.levels_of) > 1:
            parts.append("The group has its members of today in every year.")
        if self.form == "index" and self.years is None and self.path.shape[1] > 1:
            if self.base_at is None:
                parts.append("There is no year with data for all of them, so each line has 100 in its own first year.")
            elif self.base_at != self.path.index[0] and self.by is None:
                parts.append(f"The index is 100 {self._on(self.base_at)}, the first {UNITS[self.step][:-1]} with data for {'all' if self.path.shape[1] <= MANY else 'almost all'} of them.")
        elif self._is_index and self.form != "index" and "=" in self.what.unit:
            parts.append(f"The numbers are an index, with {short_unit(self.what.unit)}.")
        if self.dated and self.form in ("level", "log") and any("at a yearly rate" in w.unit for w in self.whats):
            parts.append(f"Each {UNITS[self.step][:-1]} counts at a yearly rate, as if the whole year were like it.")
        if self.shade and self._span <= 110:
            parts.append("Gray areas are recessions.")
        if self.projected:
            parts.append(f"From {self.projected[0]} on, the dashed {'lines are projections' if self.path.shape[1] > 1 else 'line is a projection'} ({self.projected[1]}).")
        elif self.projection and self._last_year >= self.projection[0]:
            parts.append(f"Numbers for {self.projection[0]} and later years are projections ({self.projection[1]}).")
        parts += self._limits_said()
        if self.lost:
            parts.append(f"The data have no numbers of {listed([named(w.name) for w in self.lost])} for {the(self.people.names[0]) if len(self.people.names) == 1 else 'these countries'}.")
        parts.append(self._notes_said())
        elsewhere = self._elsewhere()
        told = [i for i in self.missing if any(capital(the(i)) + " has only another kind" in k for k in elsewhere)]
        parts += [without([i for i in self.missing if i not in told]), *elsewhere]
        if self.own and self.lines_of == "countries":
            parts.append(small(self.levels.reset_index().rename(columns={self.levels.columns[0]: self.what.column}), [self.what]))
        return " ".join(dict.fromkeys(i for i in parts if i))

    def _sources(self) -> list[dict]:
        years = f"{self._time(self.start)} to {self._time(self.end)}" if not self.years else self.years_said if self.lines_of == "both" else ", ".join(self.path.columns)
        return [{"variable": w.short, "what it is": capital(w.name), "unit": w.unit, "years": years, "source": self.source} for w in self.whats]

    # Tables --------------------------------------------------------------------------------------------

    def _note(self, more: str = "") -> str:
        unit = "natural logarithm" if self.form == "log" else short_unit(self.unit) if self.lines_of == "both" else self.unit
        return f"{more}{capital(unit)}. Data: {self.source}"

    def _timed(self, t: pd.DataFrame) -> pd.DataFrame:
        if self.dated:
            name = t.index.name
            t = t.set_axis([self._time(i, long=False) for i in t.index])
            t.index.name = name
        return t

    def _years_table(self, every: int | None = None) -> Table:
        path, n = self.path, self.path.shape[1]
        if n > MANY:
            mark = self.people.marked
            path = path[[*([mark] if mark in path else []), *[i for i in path if i != mark]][:6]]
        t = (np.log(path) if self.form == "log" else path).map(digits)
        for name, line in self.beside.items():
            t[capital(name)] = (np.log(line) if self.form == "log" else line).reindex(t.index).map(digits)
        return Table(self.title, self._timed(t), self.text, every=every, note=self._note(f"{n} countries. This table shows {path.shape[1]} of them, and .data has all. " if n > MANY else ""))

    def _countries_table(self) -> Table:
        rows = {}
        kind = f"{self.path.index.name}" if self.by != "decade" else "decade"
        for i in self.path:
            s = self.path[i].dropna()
            rows[i] = {f"first {kind}": self._time(s.index[0], False), "first": digits(s.iloc[0]), f"last {kind}": self._time(s.index[-1], False), "last": digits(s.iloc[-1]), "average": digits(s.mean()), "smallest": digits(s.min()), "largest": digits(s.max())}
        t = pd.DataFrame(rows).T
        for c in ("first", "last", "average", "smallest", "largest"):
            t[c] = t[c].astype(float)
        return Table(self.title, t, note=f"{capital(self.unit)}. Data: {self.source}")

    def _bars_table(self) -> Table:
        t = (np.log(self.path) if self.form == "log" else self.path).map(digits)
        return Table(self.title, t, self.text, note=self._note())

    def _beside(self, other: Facts) -> Table:
        a, b = self._names_of_two(other)
        if bool(self.years) != bool(other.years):
            raise ValueError("One of the two shows chosen years, and the other one a period. Give both year=, or both since= and until=.")
        if self.years:
            t = pd.concat([f.path.map(digits).add_suffix(f" ({n})") for n, f in ((a, self), (b, other))], axis=1)
        else:
            t = pd.DataFrame({f"{k} ({n})": getattr(f.path, how)().map(digits) for n, f in ((a, self), (b, other)) for k, how in (("average", "mean"), ("smallest", "min"), ("largest", "max"))})
        when_ = {n: f"{f._time(f.start)} to {f._time(f.end)}" if f.start != f.end else f._time(f.start) for n, f in ((a, self), (b, other))}
        units = f"{capital(self.unit)}" if self.unit == other.unit else f"{a}: {self.unit}. {b}: {other.unit}"
        return Table(f"{capital(self.topic if self.topic and len(self.whats) > 1 else self.what.name)}: {a}, and {b}", t, note=f"{'; '.join(f'{n}: {v}' for n, v in when_.items())}. {units}. Data: {'; '.join(dict.fromkeys([self.source, other.source]))}")

    # The graph -----------------------------------------------------------------------------------------

    @property
    def _span(self) -> int:
        return (self.end.year - self.start.year) if self.dated else int(self.end) - int(self.start)

    def _x(self, index: pd.Index) -> list:
        return [f"{i:%Y-%m-%d}" for i in index] if self.dated else [int(i) for i in index]

    def _at(self, s: pd.Series) -> list:
        return numbers(np.log2(s), 5) if self.form == "log" else numbers(s)

    @property
    def _axis_name(self) -> str:
        name = {"growth": "Growth", "change": "Change"}.get(self.form) or capital(self.what.name.removeprefix("the ") if len(self.whats) == 1 else "")
        unit = short_unit(self.unit) + (", ratio scale" if self.form == "log" else "")
        whole = f"{name} ({unit}{self.hint})"
        return whole if name and len(whole) <= LONGEST else capital(unit) + self.hint  # the title of the graph has the name too

    def _short_axis(self, names: list[str]) -> str:
        """Long names below the bars leave less room beside the vertical axis."""
        text = self._axis_name
        if names and len(text) > 30 and (len(names) > 14 or slope(names)):
            text = capital(short_unit(self.unit))
        if len(text) > 34 and names and " " in text:
            half = min((abs(k - len(text) / 2), k) for k, c in enumerate(text) if c == " ")[1]
            text = f"{text[:half]}<br>{text[half + 1 :]}"
        return text

    def _y_axis(self, d, seen: pd.DataFrame, zero: bool = True) -> None:
        low, high = float(seen.min().min()), float(seen.max().max())
        if self.form == "log":
            a, b = math.log2(low), math.log2(high)
            room = 0.05 * (b - a) + 0.02
            places, texts = ratio_ticks(2 ** (a - room), 2 ** (b + room), self.what.money)
            d.layout["yaxis"] = axis(self._axis_name, range=[clean(round(a - room, 4)), clean(round(b + room, 4))], tickvals=places, ticktext=texts, zeroline=False)
            return
        room = 0.06 * (high - low) or 1.0
        if zero or low < 0 < high:
            low, high = min(0.0, 1.08 * low), max(0.0, 1.06 * high)
        else:
            low, high = low - room, high + room
        d.layout["yaxis"] = axis(self._axis_name, range=[digits(low), digits(high)], tickprefix="$" if self.what.money and self.form == "level" else "", tickformat=",", zerolinewidth=1.6)

    def _x_axis(self, d) -> None:
        x = self.path.index
        if self.dated:
            room = pd.Timedelta(days=max(8, round(0.015 * (x[-1] - x[0]).days)))
            d.layout["xaxis"] = axis("Year", range=[f"{x[0] - room:%Y-%m-%d}", f"{x[-1] + room:%Y-%m-%d}"], zeroline=False, type="date")
        else:
            room = max(1, round(0.02 * (x[-1] - x[0])))
            d.layout["xaxis"] = axis("Decade" if self.by == "decade" else "Year", range=[int(x[0]) - room, int(x[-1]) + room], zeroline=False)
            if self.by == "decade":
                every = math.ceil(len(x) / 7)  # a phone has room for seven names
                shown = x[::-every][::-1]
                d.layout["xaxis"] |= {"tickvals": [int(i) for i in shown], "ticktext": [f"{i}s" for i in shown]}

    def _hover(self, name: str) -> str:
        front = "$" if self.form in ("level", "log") and (self.what.money or self._size and self._size[1]) else ""
        x = {2: "%{x|%B %Y}", 4: "%{x|%Y Q%q}", 12: "%{x|%B %Y}", 52: "%{x|%B %d, %Y}"}.get(self.step if self.dated else 1, "%{x}s" if self.by == "decade" else "%{x}")
        return f"<b>{name}</b>, {x}<br>{front}%{{customdata:,.4~g}}{self._back}<extra></extra>"

    def _recessions(self, d) -> None:
        shapes = []
        for a, b in RECESSIONS:
            a, b = pd.Timestamp(a), pd.Timestamp(b) + pd.offsets.MonthEnd(0)
            if self.dated:
                x0, x1 = max(a, self.start), min(b, self.end)
                ends = (f"{x0:%Y-%m-%d}", f"{x1:%Y-%m-%d}") if x0 < x1 else None
            else:
                x0, x1 = (round(k.year + (k.day_of_year - 183) / 365, 2) for k in (a, b))  # a yearly number stands in the middle of its year
                ends = (max(x0, int(self.start)), min(x1, int(self.end))) if x0 < int(self.end) and x1 > int(self.start) else None
            if ends:
                shapes.append({"type": "rect", "xref": "x", "yref": "paper", "x0": ends[0], "x1": ends[1], "y0": 0, "y1": 1, "fillcolor": "rgba(120,120,120,0.16)", "line": {"width": 0}, "layer": "below"})
        if shapes:
            d.layout["shapes"] = shapes
            d.legend.append({"mark": "square", "text": "recession", "color": "#d3d3d3", "show": True})

    def _draw(self, country: str | None = None) -> Graph:
        return self._crowded(country) if self._crowd else self._few()

    def _few(self) -> Graph:
        names = list(self.path)
        d, _ = paper("one", ["one"])
        x = self._x(self.path.index)
        d.legend = []
        for n, i in enumerate(names):
            s, color = self.path[i], COLORS[n % len(COLORS)]
            wide = 3.4 if i == self.people.marked and len(names) > 1 else 2.4
            points = self.by == "decade" or s.notna().sum() < 25
            own = s.loc[s.first_valid_index() : s.last_valid_index()]
            thin = own.notna().sum() < 0.6 * len(own)  # one number a year between months
            d.data.append({"type": "scatter", "mode": "lines+markers" if points else "lines", "x": x, "y": self._at(s), "customdata": numbers(s), "line": {"color": color, "width": wide}, "marker": {"size": 7, "color": color}, "connectgaps": self.by is None and (not self.dated or bool(thin)), "hovertemplate": self._hover(i)})
            if len(names) > 1 or self.beside:
                d.legend.append({"mark": "line", "text": i, "color": color, "traces": [n]})
        if self.projected:
            begin = self.projected[0]
            for n, i in enumerate(names):
                s, solid = self.path[i], d.data[n]
                past, later = s.where(self.path.index < begin), s.where(self.path.index >= begin - 1)
                solid |= {"y": self._at(past), "customdata": numbers(past)}
                d.data.append(solid | {"y": self._at(later), "customdata": numbers(later), "mode": "lines", "line": solid["line"] | {"dash": "dash"}, "hovertemplate": self._hover(f"{i} (projection)")})
                for one in d.legend:
                    if one.get("traces") == [n]:
                        one["traces"] = [n, len(d.data) - 1]
        seen = self.path
        for name, line in self.beside.items():
            line = line.reindex(self.path.index)
            d.data.append({"type": "scatter", "mode": "lines", "x": x, "y": self._at(line), "customdata": numbers(line), "line": {"color": INK, "width": 1.8, "dash": "dash"}, "connectgaps": True, "hovertemplate": self._hover(capital(name))})
            d.legend.append({"mark": "dash", "text": name, "color": INK, "traces": [len(d.data) - 1]})
            seen = seen.assign(**{name: line})
        if self.shade and self._span <= 110:
            self._recessions(d)
        self._y_axis(d, seen, zero=float(seen.min().min()) < 0.4 * float(seen.max().max()))
        self._x_axis(d)
        d.layout["margin"] |= {"r": 24}
        d.source = f"{self._below} Data: {self.source}"
        return d.finish(self.title, d.story([], [], self.story, [], self._front), [], [], self._form_said(), height=440)

    def _form_said(self) -> str:
        return {"log": "on a ratio scale, a straight line is constant growth", "relative": "the United States is 100 in each year"}.get(self.form, "")

    def _me(self, country: str | None, names: list[str]) -> str:
        if country is None:
            return self.people.marked if self.people.marked in names else first_of(names)
        from pymacro101.facts._countries import find

        return country if country in names else find(country, world(), names)

    def _crowded(self, country: str | None) -> Graph:
        names = list(self.path)
        d, places = paper(self._me(country, names), names)
        me = d.now("me")
        years = self._x(self.path.index)
        x, y = [], []
        for i in names:
            x += [*years, None]
            y += [*self._at(self.path[i]), None]
        d.data.append({"type": "scattergl" if len(x) > 20000 else "scatter", "mode": "lines", "x": x, "y": y, "line": {"color": PALE, "width": 1}, "hoverinfo": "skip"})
        full = self.path.dropna(axis=1, thresh=math.ceil(COVER * len(self.path)))
        d.legend = [{"mark": "line", "text": f"each of {len(names)} countries", "color": PALE, "traces": [0]}]
        if full.shape[1] >= FEWEST:
            middle = full.median(axis=1)
            d.data.append({"type": "scatter", "mode": "lines", "x": years, "y": self._at(middle), "customdata": numbers(middle), "line": {"color": INK, "width": 2.6, "dash": "dash"}, "hovertemplate": self._hover(f"Median of {full.shape[1]} countries")})
            d.legend.append({"mark": "dash", "text": f"median of the {full.shape[1]} countries with almost all {self.rows}", "color": INK, "traces": [1]})
        ys = pick(me, d.table("path", [self._at(self.path[i]) for i in names]))
        d.data.append({"type": "scatter", "mode": "lines", "x": years, "y": ys, "customdata": pick(me, d.table("value", [numbers(self.path[i]) for i in names])), "line": {"color": BLUE, "width": 3.2}, "hovertemplate": words("<b>", NAME, "</b>", self._hover("").replace("<b></b>", "")), "connectgaps": True})
        d.legend.append({"mark": "line", "text": words(NAME), "color": BLUE, "traces": [len(d.data) - 1]})
        all_ = self.path.stack()
        seen = self.path
        cut = False
        if self.form in ("growth", "change") or self.what.kind == "rate" and self.form == "level":  # a few extreme years would hide all other countries
            low, high = all_.quantile(0.01), all_.quantile(0.98)
            mine = self.path[self.people.marked].dropna() if self.people.marked in self.path else all_[:0]
            low, high = min([low, *mine]), max([high, *mine])
            cut = bool((all_ < low).any() or (all_ > high).any())
            seen = self.path.clip(low, high)
        self._y_axis(d, seen, zero=self.what.kind == "rate" or float(seen.min().min()) < 0.4 * float(seen.max().max()))
        self._x_axis(d)
        d.layout["margin"] |= {"r": 24}
        d.source = f"{capital(self._countries_said())}, {self.start} to {self.end}.{' A few extreme numbers lie outside the picture.' if cut else ''} Data: {self.source}"
        told = pick(me, d.table("said", [self._line_said(i) for i in names]))
        return d.finish(self.title, d.story([], [], self.story, [], words(told)), [], [], self._form_said(), places=places, height=460)

    def _draw_dots(self, country: str | None = None) -> Graph:
        """Points in the place of bars: for a ratio scale, where a bar has no zero to stand on, and for several numbers of many countries."""
        t = self.path
        names, crowd = [str(i) for i in t.index], self._crowd
        d, places = paper(self._me(country, names), names) if crowd else paper("one", ["one"])
        d.legend = []
        k = t.shape[1]
        shades = [BLUE] if k == 1 else ["#9b9b9b", BLUE] if k == 2 else ["#b5b5b5", "#8fb0dc", BLUE] if k == 3 else list(COLORS)
        when_ = self.years_said if self.lines_of == "both" else ""
        for n, c in enumerate(t):
            s, color = t[c], shades[n % len(shades)]
            each = [ALONG if i == self.people.marked else color for i in names] if k == 1 and not crowd and self.people.marked in names else color
            label = f"{when_}: {small_start(str(c))}" if when_ else str(c)
            d.data.append({"type": "scatter", "mode": "markers", "x": names, "y": self._at(s), "customdata": numbers(s), "name": str(c), "marker": {"color": each, "size": 5 if crowd else 11}, "hovertemplate": self._hover("%{x}").replace(", %{x}<br>", f", {label}<br>")})
            if k > 1:
                d.legend.append({"mark": "point", "text": str(c), "color": color, "traces": [n]})
        more = {}
        first: object = self._front
        if crowd:
            me = d.now("me")
            here, value = d.table("at", [self._at(t.loc[i]) for i in t.index]), d.table("mine", [numbers(t.loc[i]) for i in t.index])
            name = pick(me, d.table("name", [[i] * k for i in names]))
            d.data.append({"type": "scatter", "mode": "lines+markers" if k > 1 else "markers", "x": name, "y": pick(me, here), "customdata": pick(me, value), "line": {"color": INK, "width": 1.4}, "marker": {"color": shades[:k] if k <= len(shades) else BLUE, "size": 13, "line": {"color": INK, "width": 2}}, "hovertemplate": self._hover("%{x}").replace(", %{x}<br>", "<br>")})
            d.legend.append({"mark": "ring", "text": words(NAME), "color": INK, "traces": [k]})
            if k == 1:
                rank = t.iloc[:, 0].rank(ascending=False, method="min")
                told = [f"{capital(the(i))}: {self._number(t.loc[i].iloc[0])} {small_start(self._in_years(str(t.columns[0])))}, number {rank[i]:.0f} of {len(t)} countries." for i in names]
            elif when_:
                told = [f"{capital(the(i))}, {when_}: {listed([f'{small_start(str(c))} {self._number(v)}' for c, v in t.loc[i].dropna().items()])}." for i in names]
            else:
                told = [f"{capital(the(i))}: {listed([f'{self._number(v)} in {c}' for c, v in t.loc[i].dropna().items()])}." for i in names]
            first, more = words(pick(me, d.table("said", told))), {"places": places}
        if self.form == "log":
            self._y_axis(d, t)
        else:
            low, high = min(0.0, float(t.min().min())), max(0.0, float(t.max().max()))
            d.layout["yaxis"] = axis(self._axis_name, range=[digits(1.08 * low), digits(1.08 * high)], tickprefix="$" if self.what.money and self.form == "level" else "", tickformat=",", zerolinewidth=1.6)
        self._x_of_bars(d, names, crowd)
        when_ = when_ or listed(list(t.columns))
        d.source = f"{' '.join([f'{capital(self._countries_said())}, {when_}.', *self._groups_said()])} Data: {self.source}"
        return d.finish(f"{self.title}, {when_}", d.story([], [], self.story, [], first), [], [], self._form_said() if self.form == "relative" else "", height=460, **more)

    def _x_of_bars(self, d, names: list[str], crowd: bool) -> None:
        order = "from the largest number to the smallest" if self.path.shape[1] == 1 else f"in the order of {small_start(str(self.path.columns[0 if self.lines_of == 'both' else -1]))}"
        name = f"{len(names)} countries, {order}" if crowd else "Type" if self.lines_of == "variables" else "Group" if self.by else "Country"
        more = {"showgrid": False} if crowd else {"tickmode": "linear", "dtick": 1}  # every name, also on a phone
        d.layout["xaxis"] = axis(name, zeroline=False, type="category", categoryorder="array", categoryarray=names, showticklabels=not crowd, tickangle=-90 if len(names) > 14 else slope(names), **more)
        d.layout["margin"] |= {"r": 24}

    def _draw_bars(self, country: str | None = None) -> Graph:
        if self.form == "log" or self._crowd and self.path.shape[1] > 1:
            return self._draw_dots(country)
        t = self.path
        names, crowd = [str(i) for i in t.index], self._crowd
        d, places = paper(self._me(country, names), names) if crowd else paper("one", ["one"])
        d.legend = []
        shades = [BLUE] if t.shape[1] == 1 else [PALE, "#8fb0dc", BLUE][-t.shape[1] :] if t.shape[1] <= 3 else [PALE, "#a9c1e2", "#6d99d3", BLUE, "#123c73", INK][: t.shape[1]] if t.shape[1] <= 6 else [COLORS[n % len(COLORS)] for n in range(t.shape[1])]
        for n, year in enumerate(t):
            s = t[year]
            color = PALE if crowd else shades[n]
            each = color if crowd or self.people.marked not in names or t.shape[1] > 1 else [ALONG if i == self.people.marked else color for i in names]
            d.data.append({"type": "bar", "x": names, "y": numbers(s), "customdata": numbers(s), "name": year, "marker": {"color": each}, "hovertemplate": self._hover("%{x}").replace(", %{x}<br>", f", {f'{self.years_said}: {small_start(year)}' if self.lines_of == 'both' else year}<br>")})
            if t.shape[1] > 1 and not crowd:
                d.legend.append({"mark": "bar", "text": year, "color": color, "traces": [n]})
        s = t.iloc[:, -1]
        if crowd:
            me = d.now("me")
            d.data.append({"type": "bar", "x": [pick(me, d.table("name", names))], "y": [pick(me, d.table("mine", numbers(s)))], "marker": {"color": BLUE}, "customdata": [pick(me, d.table("mine", numbers(s)))], "hovertemplate": self._hover("%{x}").replace(", %{x}<br>", f", {t.columns[-1]}<br>")})
            d.legend = [{"mark": "bar", "text": words(NAME), "color": BLUE, "traces": [1]}]
        low, high = min(0.0, float(t.min().min())), max(0.0, float(t.max().max()))
        d.layout["yaxis"] = axis(self._short_axis(names if not crowd else []), range=[digits(1.08 * low), digits(1.08 * high)], tickprefix="$" if self.what.money and self.form == "level" else "", tickformat=",", zerolinewidth=1.6)
        self._x_of_bars(d, names, crowd)
        d.layout["barmode"] = "overlay" if crowd else "group"
        when_ = self.years_said if self.lines_of == "both" else listed(list(t.columns))
        d.source = f"{' '.join([f'{capital(self._countries_said())}, {when_}.', *self._groups_said()])} Data: {self.source}"
        more = {"places": places} if crowd else {}
        first = self._front
        if crowd:
            rank = s.rank(ascending=False, method="min")
            when_said = self._in_years(str(t.columns[-1]))
            first = words(pick(me, d.table("said", [f"{capital(the(i))}: {self._number(s[i])} {small_start(when_said)}, number {rank[i]:.0f} of {len(s)} countries." for i in names])))
        return d.finish(f"{self.title}, {when_}", d.story([], [], self.story, [], first), [], [], "", height=460, **more)


__all__ = ["AVERAGE", "COLORS", "Beside", "Lines"]
