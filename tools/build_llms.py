"""Writes docs/llms.txt and docs/llms-full.txt, which explain the library to AI assistants.

tools/build_site.py calls it, so there is no need to run it alone.
"""

import inspect
import json
import re
from pathlib import Path

from facts_pages import FACTS
from site_content import INSTALL, LESSONS, MODELS, REPO, SITE, TOPICS

import pymacro101 as pm
from pymacro101._model import Model

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"

RULES = f"""# pymacro101

> Macroeconomic models for a first course, in Python. Every graph has a slider for each number of the model.
> Library version {pm.__version__}.

Install: {INSTALL}
The library is not on PyPI. Import: import pymacro101 as pm. It needs Python 3.11 or newer.

Every model has two forms with the same numbers and the same graphs:

- Simulate, in one line: pm.saving(k=1).plot()
- Learn, with equations in normal mathematics: pm.learn.saving(\"\"\"A = 2, s = 0.2, d = 0.1, k = 1
  y = A k^(1/3)
  Δk = s y - d k\"\"\").plot()

Rules:

- Begin with .plot(), a graph with sliders. .table() shows numbers, and .data holds them for pandas.
- Named graphs are words, such as pm.saving().plot("rest"). Use only the names in the help of a model.
- .plot() takes graph, x, y, sliders, country, steps, and guide. A name, or x and y, but not both.
- .table() takes letters, years, every, and one letter with several values: .table("y", years=50, every=10).
- Use steps=True, and guide=True for the story pm.saving().plot("gifts").
- Open View values inside a graph for a live table of its visible points, including the current sliders and year.
- pm.saving().change(s=0.3).plot(steps=True) explains the change of a graph in small steps. .steps() is another command:
  it shows each equation with its numbers.
- An experiment is a copy: pm.saving().change(s=0.3).plot() keeps the start in the graph.
- pm.saving().predict(s=0.3, y=5, after="rest") shows a prediction beside the answer.
- Interest rates, inflation, and gaps are in percent, so 2 is 2 percent. Shares are parts of one, so a saving rate of
  0.2 is 20 percent. The rates of pm.debt() are parts of one too: 0.04 is 4 percent.
- Real countries: country="Spain", and often other="Japan". English names.
- Real data without a model: pm.facts has one function for each topic, such as pm.facts.inflation(["Bolivia", "Japan"], since=1992).plot().
  countries takes names, a group such as "OECD", or "all". since= and until= choose the years, and year=2020 draws bars for one year.
  form= is "level", "growth", "change", "log", "index", or "relative", and each function says which ones it has. .table(), .text, .sources(),
  .change(), .compare(), and .data work too. data= takes a table of the student.
- pm.inflation() is the model, and pm.facts.inflation() shows the data of real countries.
- In equations, a space means "times", and AK is one letter. Powers need parentheses: k^(1/3).
- A wrong name gives a message that lists the right ones. Read it, and do not guess again.
- For students: ask for a prediction before you show a result.
"""


def title(lesson: str) -> str:
    book = json.loads((ROOT / "notebooks" / f"{lesson}.ipynb").read_text(encoding="utf-8"))
    return "".join(book["cells"][0]["source"]).splitlines()[0].removeprefix("# ")


def short() -> str:
    out = [RULES, "\n## Models\n"]
    for topic in TOPICS:
        for m in topic.models:
            out.append(f"- [pm.{m}]({SITE}/models/{m}.html): {MODELS[m].title}. {MODELS[m].question}")
    out.append("\n## Real data, one function for each topic\n")
    out += [f"- [pm.facts.{x}]({SITE}/facts/{x}.html): {one.title}. {one.question}" for x, one in FACTS.items()]
    out.append("\n## Lessons\n")
    out += [f"- [{title(x)}]({SITE}/lessons/{x}.html): {LESSONS[x].words}" for t in TOPICS for x in t.lessons]
    out += [
        "\n## Other pages\n",
        f"- [Reference]({SITE}/reference/index.html): every function",
        f"- [Commands]({SITE}/reference/commands.html): .plot(), .table(), .predict(), .change(), and the others",
        f"- [Graphs and tables]({SITE}/graphs-and-tables.html): every argument of .plot() and .table(), and all graphs",
        f"- [Gallery of real data]({SITE}/facts/gallery.html): the graphs of all data functions, with their code",
        f"- [Countries, years, and forms]({SITE}/choose-data.html): how to choose the data in pm.facts",
        f"- [How to write an equation]({SITE}/equations.html)",
        f"- [Data]({SITE}/data.html): tables, sources, and licenses",
        f"- [For teachers]({SITE}/teachers.html): an order for the lessons, and a game for a class",
        f"- [Graphs of the book Macro 102]({SITE}/macro102.html)",
        f"- [Changelog]({SITE}/changelog.html)",
        f"- [The help of every function in one file]({SITE}/llms-full.txt)",
        f"- [Source code]({REPO})",
    ]
    return "\n".join(out) + "\n"


def entry(name: str, thing: object) -> str:
    return f"\n### {name}\n\n{name}{inspect.signature(thing)}\n\n{inspect.getdoc(thing)}\n"


def full() -> str:
    models = [m for t in TOPICS for m in t.models]
    out = [short(), "\n## Commands of every model\n"]
    commands = ["plot", "table", "predict", "change", "compare", "simulate", "steps", "equations", "check", "python"]
    out += [entry(f".{c}", getattr(Model, c)) for c in commands]
    guide = (DOCS / "graphs-and-tables.qmd").read_text(encoding="utf-8").split("---\n", 2)[2]
    guide = re.sub(r"\]\(([\w/-]+)\.qmd", rf"]({SITE}/\1.html", guide)
    out.append("\n## Graphs and tables: the guide\n")
    out.append(re.sub(r"^#", "##", re.sub(r"^: \{tbl.*\}\n|<!--.*-->\n| \{#[\w-]+\}", "", guide, flags=re.M), flags=re.M))
    out.append("\n## Simulate\n")
    out += [entry(f"pm.{m}", getattr(pm, m)) for m in models]
    out.append("\n## Learn\n")
    out += [entry(f"pm.learn.{m}", getattr(pm.learn, m)) for m in [*models, "model"] if hasattr(pm.learn, m)]
    out.append("\n## Facts: real data\n")
    out += [entry(f"pm.facts.{x}", getattr(pm.facts, x)) for x in FACTS]
    out.append("\n## Data, tables, and files\n")
    out += [entry(f"pm.{m}", getattr(pm, m)) for m in ["data", "table", "save"]]
    tables = pm.data()
    out.append("\nThe tables of pm.data():\n")
    out += [f"- {name}: {words}" for name, words in tables[tables.columns[0]].items()]
    return "\n".join(out) + "\n"


def main() -> None:
    (DOCS / "llms.txt").write_text(short(), encoding="utf-8")
    (DOCS / "llms-full.txt").write_text(full(), encoding="utf-8")
