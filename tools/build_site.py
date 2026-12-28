"""Writes the pages of the website that come from the library: lessons, models, functions, and live graphs.

    uv run python tools/build_site.py
    quarto render docs

It runs all the code of the pages, so a page always shows what the library does today. An error stops the build. The
generated files are not in git: docs/lessons, docs/models, docs/reference, docs/graphs, docs/_live, and a few more
(.gitignore lists them).
"""

import ast
import contextlib
import hashlib
import html
import inspect
import io
import json
import os
import re
import shutil
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import build_llms
import plotly.graph_objects as go
from build_notebook import AGAIN, INSTALL, NOTEBOOKS
from edition import BEFORE, KEPT, VERSION
from reference_content import COMMANDS as COMMAND_WORDS
from reference_content import TOOLS as TOOL_WORDS
from site_content import COLAB, EXAMPLES, LESSONS, LIVE, MACRO102, MODELS, REPO, TOPICS

import pymacro101 as pm
from pymacro101._live import Graph
from pymacro101._model import Check, Code, Maths, Model

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
GRAPHS = DOCS / "graphs"
FOLDERS = ["lessons", "models", "reference", "graphs", "_live"]
TOOLS = list(TOOL_WORDS)  # data, table, save
COMMANDS = list(COMMAND_WORDS)  # plot, table, predict, and the other commands that every model has
QUARTO_MD = "markdown-superscript-subscript-citations+lists_without_preceding_blankline"


# Run the code of a page ----------------------------------------------------------------------------


def raw(text: str) -> str:
    return f"```{{=html}}\n{text}\n```\n"


def code(text: str, kind: str = "python") -> str:
    return f"```{kind}\n{text.strip()}\n```\n"


def frame(page: str, title: str, height: int, root: str) -> str:
    """A graph becomes a page of its own. A browser loads it only when the reader comes near it."""
    name = hashlib.sha1(page.encode()).hexdigest()[:14]
    (GRAPHS / f"{name}.html").write_text(page, encoding="utf-8")
    return raw(
        f'<div class="pm-sheet"><iframe class="pm-graph" src="{root}graphs/{name}.html" title="{html.escape(title)}" '
        f'loading="lazy" style="height:{height}px"></iframe></div>'
    )


def graph(value: Graph, root: str) -> str:
    height = re.search(r"height:(\d+)px", value._repr_html_()[-200:]).group(1)
    return frame(value.page(), value.title, int(height), root)


def picture(value: go.Figure, root: str) -> str:
    """A normal figure of Plotly, without sliders."""
    height = int(value.layout.height or 450)
    page = value.to_html(
        include_plotlyjs="cdn", div_id="figure", default_height=f"{height}px", config={"responsive": True}
    )
    return frame(page, value.layout.title.text or "Graph", height + 20, root)


def shown(value: object, root: str) -> str:
    """What a notebook would show for the last line of a cell."""
    if value is None:
        return ""
    if isinstance(value, Graph):
        return graph(value, root)
    if isinstance(value, go.Figure):
        return picture(value, root)
    if isinstance(value, Check):
        words = "".join(f"<p>{html.escape(row)}</p>" for row in value.text.splitlines())
        return raw(f'<div class="pm-reading">{words}</div>') + (graph(value._graph, root) if value._graph else "")
    if isinstance(value, Maths):
        return "$$\n" + value._repr_latex_().removeprefix(r"$\displaystyle").removesuffix("$").strip() + "\n$$\n"
    if isinstance(value, Code):
        return "::: {.pm-no-colab}\n" + code(value.text) + ":::\n"
    if hasattr(value, "_repr_html_"):
        return raw(f'<div class="pm-table">{value._repr_html_()}</div>')
    return raw(f'<pre class="pm-printed">{html.escape(repr(value))}</pre>')


def run(source: str, names: dict, root: str) -> str:
    """Run one cell, and return what it shows."""
    source = "\n".join(line for line in source.splitlines() if not line.startswith("%"))
    tree = ast.parse(source)
    last = ast.Expression(tree.body.pop().value) if tree.body and isinstance(tree.body[-1], ast.Expr) else None
    printed = io.StringIO()
    with contextlib.redirect_stdout(printed):
        exec(compile(tree, "cell", "exec"), names)
        value = eval(compile(last, "cell", "eval"), names) if last else None
        if value is not None and not hasattr(value, "_repr_html_") and not isinstance(value, (Maths, Code)):
            print(value if isinstance(value, str) else repr(value))
            value = None
    text = printed.getvalue().rstrip()
    return (raw(f'<pre class="pm-printed">{html.escape(text)}</pre>') if text else "") + shown(value, root)


def cell(source: str, names: dict, root: str) -> str:
    try:
        return code(source) + "\n" + run(source, names, root) + "\n"
    except Exception as problem:
        raise RuntimeError(f"This code of the website does not run:\n{source}\n{problem}") from problem


# Read the help of a function -----------------------------------------------------------------------


def find(name: str):
    return getattr(pm.learn, name.removeprefix("learn.")) if name.startswith("learn.") else getattr(pm, name)


def help_of(name: str) -> dict:
    """The help of a function in parts: the first sentence, examples, numbers, and other words."""
    first, _, rest = inspect.getdoc(find(name)).partition("\n")
    examples: list[tuple[str, str]] = []
    if ": pm." in first:
        first, _, start = first.partition(": pm.")
        examples.append(("pm." + start, ""))
    numbers: list[list[str]] = []
    other: list[str] = []
    lines = rest.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("pm.learn.") and line.endswith("('''"):
            end = next(j for j in range(i, len(lines)) if lines[j].startswith("''')"))
            examples.append(("\n".join(lines[i : end + 1]).replace("'''", '"""'), ""))
            i = end
        elif re.match(r"(\w+ = )?pm\.|ghana\.", line):
            parts = re.split(r"\s{2,}", line.strip(), maxsplit=1)
            examples.append((parts[0], parts[1] if len(parts) > 1 else ""))
        elif line.startswith("  ") and numbers and lines[i - 1].strip():
            before, more = numbers[-1][1], line.strip()
            stop = "." if before[-1] not in ".,;:?!" and (more[0].isupper() or more[0] == ".") else ""
            numbers[-1][1] = f"{before}{stop} {more}"
        elif found := re.match(r"([\w, ]+?): (.+)", line):
            numbers.append([found[1], found[2]])
        else:
            other.append(line)
        i += 1
    if first[-1] not in ".?!":
        first += "."
    if name in EXAMPLES:
        examples = EXAMPLES[name]
    return {"first": first, "examples": examples, "numbers": numbers, "other": "\n".join(other).strip()}


def signature(name: str) -> str:
    text = f"pm.{name}" + re.sub(r"(: |-> )'([^']*)'", r"\1\2", str(inspect.signature(find(name))))
    if len(text) < 90:
        return text
    inside, _, back = text.partition("(")[2].rpartition(")")
    parts = re.split(r", (?=\w+:|\w+[,)]|\*)", inside)
    return f"pm.{name}(\n" + "".join(f"    {p},\n" for p in parts) + ")" + back


def numbers_table(numbers: list[list[str]]) -> str:
    if not numbers:
        return ""
    rows = "".join(
        "| " + ", ".join(f"`{n.strip()}`" for n in names.split(",")) + f" | {words.replace('|', chr(92) + '|')} |\n"
        for names, words in numbers
    )
    return "| Number | What it means |\n|:---|:---|\n" + rows + '\n: {tbl-colwidths="[25,75]"}\n\n'


# Pieces of pages -----------------------------------------------------------------------------------


def front(title: str, **more: object) -> str:
    if "description" in more:  # for search engines, and not on the page
        more["description-meta"] = more.pop("description")
    rows = {"title": title, "from": QUARTO_MD, **more}
    return "---\n" + "".join(f"{k}: {json.dumps(v, ensure_ascii=False)}\n" for k, v in rows.items()) + "---\n\n"


def title_of(lesson: str) -> str:
    book = json.loads((ROOT / "notebooks" / f"{lesson}.ipynb").read_text(encoding="utf-8"))
    return "".join(book["cells"][0]["source"]).splitlines()[0].removeprefix("# ")


def button(words: str, address: str, kind: str = "ghost", more: str = "") -> str:
    out = ' target="_blank" rel="noopener"' if address.startswith("http") else ""
    return f"[{words}]({address}){{.pm-btn .pm-btn--{kind} .pm-btn--sm{more}{out}}}"


def colab(notebook: str) -> str:
    return button("Open in Colab", f"{COLAB}/{notebook}.ipynb", "colab", f' data-pm-notebook="{notebook}"')


def topic_of(name: str) -> tuple[int, object]:
    return next((i, t) for i, t in enumerate(TOPICS) if name in t.models or name in t.lessons)


def lesson_card(name: str, root: str) -> str:
    lesson = LESSONS[name]
    data = f"[{lesson.data}]{{.pm-chip}}" if lesson.data else ""
    return f"""::: {{.g-col-12 .g-col-md-6 .pm-card}}
### [{title_of(name)}]({root}lessons/{name}.qmd)
{lesson.words}

::: {{.pm-card__links}}
{button("Read", f"{root}lessons/{name}.qmd")}
{button("Colab", f"{COLAB}/{name}.ipynb", "colab")}
{data}
:::
:::
"""


def model_card(name: str, root: str) -> str:
    page = MODELS[name]
    return f"""::: {{.g-col-12 .g-col-md-6 .g-col-lg-4 .pm-card}}
### [{page.title}]({root}models/{name}.qmd)
{page.question}

[`pm.{name}()`]{{.pm-call}}
:::
"""


def grid(cards: list[str]) -> str:
    return "::: {.grid .pm-grid}\n" + "\n".join(cards) + ":::\n\n"


def icon(name: str) -> str:
    return f'`<i class="bi bi-{name} pm-icon" aria-hidden="true"></i>`{{=html}} '


# The pages -----------------------------------------------------------------------------------------

DROP = ("[![Open In Colab]", "You need no Python for this.", "Google may say", "This is a **notebook**")
# A paragraph after an answer can lead on to the next graph. Then it has to stay visible.
LEADS = re.compile(
    r"^(And )?[Hh]ere (is|are) |^Now (see|put|the trouble|look at one)\b|^On a second|^At last|^And a surprise|"
    r"[Tt]he next (graph|cell)|the next graph is"
)
LAST = re.compile(
    r"^(The graph of your|Every table|Test it|The library agrees|The same way of|The same change|You can also)"
)
NOTE = """::: {.pm-note}
**How to use this page.** Read the question, say your answer aloud, and then move a slider. After that, open the box *What happened?*. A wrong prediction is useful, because it shows you where the model surprises you. To change the code, open the lesson in Google Colab. You need nothing on your computer.{more}
:::

"""


def hide_answers(text: str, code_follows: bool) -> str:
    """Put each answer into a box that opens with a click, so that students predict first."""
    parts = text.split("\n\n")
    out: list[str] = []
    inside = False
    for i, part in enumerate(parts):
        if part.startswith("**What happened?**"):
            if inside:
                out.append(raw("</div></details>"))
            out.append(raw('<details class="pm-answer"><summary>What happened?</summary><div>'))
            part, inside = part.removeprefix("**What happened?**").strip(), True
        elif inside:
            last = i == len(parts) - 1 and code_follows
            leads_on = LEADS.search(part) or (last and (LAST.match(part) or part.endswith(":")))
            if part.startswith(("**", "#")) or leads_on:
                out.append(raw("</div></details>"))
                inside = False
        out.append(part)
    if inside:
        out.append(raw("</div></details>"))
    return "\n\n".join(out)


def lesson_page(name: str) -> str:
    # not from the file: a kept lesson still has the words for the graphs of the version before this one
    cells = [("markdown", c) if isinstance(c, str) else ("code", c[1]) for c in NOTEBOOKS[name]]
    lesson, names = LESSONS[name], {}
    parts = cells[0][1].split("\n\n")
    title = parts[0].removeprefix("# ")
    intro = "\n\n".join(p for p in parts[1:] if not p.startswith(DROP))
    links = " ".join(button(f"pm.{m}()", f"../models/{m}.qmd") for m in lesson.models[:4])
    page = [
        front(title, description=lesson.words),
        f"::: {{.pm-actions}}\n{colab(name)} {links}\n:::\n\n",
        intro + "\n\n",
        NOTE.replace("{more}", OLDER if name in KEPT else ""),
    ]
    has_parts = any(kind == "markdown" and re.search(r"^# ", text, re.M) for kind, text in cells[1:])
    for i, (kind, text) in enumerate(cells[1:], 1):
        if kind == "code":
            if text == INSTALL:
                run(text, names, "../")
            else:
                page.append(cell(text, names, "../"))
        elif text != AGAIN:
            if has_parts:
                text = re.sub(r"^(#+ )", r"#\1", text, flags=re.M)
            page.append(hide_answers(text, i + 1 < len(cells) and cells[i + 1][0] == "code") + "\n\n")
    page.append("## The models of this lesson\n\n" + grid([model_card(m, "../") for m in lesson.models]))
    return "".join(page)


def example_rows(examples: list[tuple[str, str]]) -> str:
    return "\n".join((f"# {words}\n" if words else "") + text + "\n" for text, words in examples)


def model_page(name: str) -> str:
    page, told = MODELS[name], help_of(name)
    names = {"pm": pm}
    lessons = [x for x, lesson in LESSONS.items() if name in lesson.models]
    own = [x for x in topic_of(name)[1].lessons if x in lessons] + lessons
    out = [
        front(page.title, subtitle=page.question, description=f"{page.question} The model pm.{name}() of pymacro101."),
        f"::: {{.pm-actions}}\n[`pm.{name}()`]{{.pm-call}} {colab('reference/' + name)} "
        f"{button('Lesson', f'../lessons/{own[0]}.qmd')} {button('Reference', f'../reference/{name}.qmd')}\n:::\n\n",
        page.idea + "\n\n",
    ]
    for i, (head, words, source) in enumerate(page.graphs):
        out.append(f"## {head}\n\n{words}\n\n" + cell(source, names, "../"))
        if i == 0:
            out.append("## The equations\n\n" + run(f"pm.{name}().equations()", names, "../") + "\n")
            out.append(f"`pm.{name}().steps()` shows the same equations with their numbers.\n\n")
    if page.real:
        out.append("## Real countries\n\n")
        out += [f"### {head}\n\n{words}\n\n" + cell(source, names, "../") for head, words, source in page.real]
    out.append("## The numbers of the model\n\n" + numbers_table(told["numbers"]))
    out.append(f"`help(pm.{name})` shows the same list in a notebook.\n\n")
    if hasattr(pm.learn, name):
        learn = help_of("learn." + name)
        start = learn["examples"][0][0]
        out.append(
            "## Write the model yourself\n\n"
            "You can also type the equations in normal mathematics. The numbers and the graphs are the same.\n\n"
            + cell(start, names, "../")
            + f"[All about `pm.learn.{name}`](../reference/learn-{name}.qmd), and [how to write an equation]"
            "(../equations.qmd).\n\n"
        )
    out.append("## Lessons with this model\n\n" + grid([lesson_card(x, "../") for x in dict.fromkeys(own)]))
    return "".join(out)


def slug(name: str) -> str:
    return name.replace(".", "-")


def reference_page(name: str) -> str:
    told, names = help_of(name), {"pm": pm}
    plain = name.removeprefix("learn.")
    links = [colab("reference/" + slug(name))]
    if plain in MODELS:
        links.append(button("Model page", f"../models/{plain}.qmd"))
        if name.startswith("learn."):
            links.append(button(f"pm.{plain}()", f"{plain}.qmd"))
        elif hasattr(pm.learn, plain):
            links.append(button(f"pm.learn.{plain}()", f"learn-{plain}.qmd"))
    out = [
        front(f"pm.{name}", description=told["first"]),
        told["first"] + "\n\n",
        f"::: {{.pm-actions}}\n{' '.join(links)}\n:::\n\n",
        "```{.python .pm-signature}\n" + signature(name) + "\n```\n\n",
    ]
    if told["numbers"]:
        head = "The numbers it takes" if plain in MODELS else "What it takes"
        out.append(f"## {head}\n\n" + numbers_table(told["numbers"]).replace("| Number |", "| Name |"))
    if told["other"]:
        out.append(told["other"] + "\n\n")
    if name in MODELS:
        out.append(
            f"**Its graphs:** `.plot()` draws the main one. [All {len(find(name)().graphs)} graphs of `pm.{name}()`]"
            f"(../graphs-and-tables.qmd#graphs-{name}) have a name. [The ten commands](commands.qmd) work here too.\n\n"
        )
    out.append("## Examples\n\n::: {.pm-examples}\n")
    for i, (source, words) in enumerate(told["examples"]):
        text = f"{words[0].upper()}{words[1:]}" if words else ""
        text = text + ":" if text and text[-1] not in ".?!" else text
        result = run(source, names, "../")  # every example has to run, also when the page shows only its code
        keep = i == 0 or name.startswith("learn.") or name in TOOLS
        out.append((text + "\n\n" if text else "") + code(source) + "\n" + (result if keep else "") + "\n")
    out.append(":::\n")
    return "".join(out)


OLDER = (
    f"\n\nThis page draws its graphs with version {VERSION} of the library. The notebook still loads version {BEFORE}, so some "
    "lines there have another look, and the button **Step by step** is missing."
)


def command_page(name: str) -> str:
    """One command of every model: what it takes, and what it shows."""
    guide, names = COMMAND_WORDS[name], {"pm": pm}
    call = f".{name}" + re.sub(r"(: |-> )'([^']*)'", r"\1\2", str(inspect.signature(getattr(Model, name)))).replace("(self, ", "(").replace("(self)", "()")
    if len(call) > 90:
        inside, _, back = call.partition("(")[2].rpartition(")")
        call = f".{name}(\n" + "".join(f"    {p},\n" for p in re.split(r", (?=\w+:|\*)", inside)) + ")" + back
    links = [colab(f"reference/command-{name}"), button("All commands", "commands.qmd")]
    if name in ("plot", "table"):
        links.append(button("Every argument", f"../graphs-and-tables.qmd#{name}"))
    out = [
        front(f".{name}()", description=f"The command .{name}() of every model in pymacro101, with examples."),
        guide.words + "\n\n",
        f"::: {{.pm-actions}}\n{' '.join(links)}\n:::\n\n",
        "```{.python .pm-signature}\n" + call + "\n```\n\n",
        "It works with every model. In the examples, a model stands before the point.\n\n",
    ]
    if guide.takes:
        rows = "".join(f"| **{letters}** | {words} |\n" for letters, words in guide.takes)
        out.append("## What it takes\n\n| Name | What it means |\n|:---|:---|\n" + rows + '\n: {tbl-colwidths="[25,75]"}\n\n')
    out.append("## Examples\n\n")
    for head, words, source in guide.cells:
        out.append(f"### {head}\n\n{words}\n\n" + cell(source, names, "../"))
    out.append("## Good to know\n\n" + "".join(f"- {k}\n" for k in guide.know))
    return "".join(out)


def commands_page() -> str:
    names = {"pm": pm, "islandia": pm.production(A=2, k=8), "island": pm.saving(k=1)}
    live = {
        "plot": "island.plot()",
        "table": "island.table(years=5)",
        "predict": "islandia.predict(k=64, y=32)",
        "change": "island.change(s=0.3).plot()",
        "compare": 'islandia.compare(pm.production(A=6, k=64, name="Mainland")).plot()',
        "simulate": "islandia.simulate(k=[1, 8, 27])",
        "steps": "islandia.steps()",
        "equations": "island.equations()",
        "check": 'mine = pm.learn.production("""\n    A = 2, k = 8\n    y = A k^(1/2)\n""")\nmine.check()',
        "python": "islandia.python()",
    }
    out = [
        front("The commands of every model", description="Ten commands that work with every model of pymacro101."),
        "Every model has the same commands. Learn them once, and use them everywhere. [Graphs and tables]"
        "(../graphs-and-tables.qmd) explains every argument of `.plot()` and `.table()`.\n\n",
        command_rows(),
        "This page has one example of each. The examples begin with two islands:\n\n::: {.pm-no-colab}\n",
        code("islandia = pm.production(A=2, k=8)\nisland = pm.saving(k=1)"),
        "\n",
    ]
    for name in COMMANDS:
        first, _, rest = inspect.getdoc(getattr(Model, name)).partition("\n")
        out.append(f"## .{name}()\n\n{first}\n\n")
        out.append(f"{button('More about .' + name + '()', f'command-{name}.qmd')} {to_colab(f'reference/command-{name}')}\n\n")
        if rest.strip():
            out.append(code(rest, "text") + "\n")
        out.append(cell(live[name], names, "../"))
    return "".join(out) + ":::\n"


def to_colab(notebook: str) -> str:
    """A button in a table or a list. Only the button of a page itself is the one that the code boxes use."""
    return button("Open in Colab", f"{COLAB}/{notebook}.ipynb", "colab")


def command_rows() -> str:
    head = "| Command | What it does | Notebook |\n|:---|:---|:---|\n"
    rows = "".join(
        f"| [`.{c}()`](command-{c}.qmd) | {inspect.getdoc(getattr(Model, c)).partition(chr(10))[0]} | {to_colab(f'reference/command-{c}')} |\n"
        for c in COMMANDS
    )
    return head + rows + '\n: {tbl-colwidths="[24,52,24]"}\n\n'


def functions() -> list[str]:
    models = [m for t in TOPICS for m in t.models]
    return models + TOOLS + ["learn." + m for m in [*models, "model"] if hasattr(pm.learn, m)]


def indexes() -> dict[str, str]:
    """The pages that list lessons, models, and functions, and the parts of the page of the start."""
    lessons = [
        front("Lessons", subtitle="20 lessons with graphs that move. You need no Python to begin.", toc=True),
        "Begin with [Start here](start-here.qmd). After that, follow the order of this page, or take the question "
        "that interests you. Each lesson is a page to read and a notebook for Google Colab.\n\n",
    ]
    models = [
        front("Models", subtitle="20 small economies. Each one opens with one line of code.", toc=True),
        "All models speak the same language. `.plot()` draws a graph with sliders, `.table()` shows the numbers, and "
        "[eight more commands](../reference/commands.qmd) let you predict, change, and compare.\n\n",
    ]
    topics = []
    for t in TOPICS:
        head = f"## {icon(t.icon)}{t.name}\n\n{t.question}\n\n"
        lessons.append(head + grid([lesson_card(x, "../") for x in t.lessons]))
        models.append(head + grid([model_card(x, "../") for x in t.models]))
        links = " · ".join(f"[{MODELS[m].title}](models/{m}.qmd)" for m in t.models)
        topics.append(
            f"::: {{.g-col-12 .g-col-md-6 .pm-card}}\n### {icon(t.icon)}[{t.name}](lessons/{t.lessons[0]}.qmd)\n"
            f"{t.question}\n\n[**Models:** {links}]{{.pm-small}}\n\n"
            f"::: {{.pm-card__links}}\n{button('Begin the lesson', f'lessons/{t.lessons[0]}.qmd')}\n:::\n:::\n"
        )
    table = "| Function | What it does | Notebook |\n|:---|:---|:---|\n"

    widths = '\n: {tbl-colwidths="[26,50,24]"}\n\n'

    def rows(names: list[str]) -> str:
        return table + "".join(f"| [`pm.{n}`]({slug(n)}.qmd) | {help_of(n)['first']} | {to_colab('reference/' + slug(n))} |\n" for n in names) + widths

    reference = [
        front("Reference", subtitle="Every function of the library.", toc=True),
        "`import pymacro101 as pm` loads the library. Each function has a page and a notebook of its own. The notebook shows this "
        "function alone: open it in Google Colab, press the ▶ buttons, and change the numbers.\n\n::: {.pm-index}\n\n",
        "## Every model: ten commands\n\nAll models share them, so learn them once. [All ten on one page](commands.qmd).\n\n",
        command_rows(),
        "## Simulate: models in one line\n\n",
        *[f"### {t.name}\n\n" + rows(t.models) for t in TOPICS],
        "## Learn: models that you write\n\n",
        rows([n for n in functions() if n.startswith("learn.")]),
        "## Data, tables, and files\n\n",
        rows(TOOLS),
        ":::\n",
    ]
    order = ["| Order | Lesson | Models | Real data |\n|:---:|:---|:---|:---|\n"]
    n = 0
    teachers = []
    for t in TOPICS:
        rows_ = []
        for x in t.lessons:
            n += 1
            used = ", ".join(f"[`{m}`](models/{m}.qmd)" for m in LESSONS[x].models)
            rows_.append(f"| {n} | [{title_of(x)}](lessons/{x}.qmd) | {used} | {LESSONS[x].data or '·'} |\n")
        teachers.append(
            f"### {t.name}\n\n{t.question}\n\n" + order[0] + "".join(rows_) + '\n: {tbl-colwidths="[8,40,32,20]"}\n\n'
        )
    return {
        "lessons/index.qmd": "".join(lessons),
        "models/index.qmd": "".join(models),
        "reference/index.qmd": "".join(reference),
        "_live/topics.md": grid(topics),
        "_live/order.md": "".join(teachers),
    }


def macro102_page() -> str:
    names = {"pm": pm}
    out = [
        front("Graphs of the book Macro 102", description="Model graphs of the book Macro 102, with sliders."),
        "The book [Data Science and Macroeconomic Models](https://quarcs-lab.github.io/macro102-site/) (Macro 102) "
        "is a companion to intermediate macroeconomics. The commands on this page draw some of its model graphs again, "
        f"with a slider for each number. [A test]({REPO}/blob/main/tests/test_macro102.py) compares them with the "
        "numbers of the book.\n\n::: {.pm-no-colab}\n",
    ]
    last = ""
    for chapter, figure, words, source in MACRO102:
        if chapter != last:
            out.append(f"## {chapter}\n\n")
            last = chapter
        out.append(f"### {figure}: {words[0].lower()}{words[1:]}\n\n" + cell(source, names, ""))
    return "".join(out) + ":::\n"


def changelog_page() -> str:
    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8").partition("\n")[2]
    return front("Changelog", subtitle="What is new in each version.", **{"toc-depth": 2}) + text


def sidebars() -> str:
    """The menus at the left side. JSON is also YAML."""

    def menu(name: str, title: str, first: str, groups: list[tuple[str, list[str]]]) -> dict:
        contents = [{"text": first, "href": f"{name}/index.qmd"}]
        contents += [{"section": s, "contents": [f"{name}/{x}.qmd" for x in pages]} for s, pages in groups]
        return {"id": name, "title": title, "style": "docked", "collapse-level": 2, "contents": contents}

    learn = [slug(n) for n in functions() if n.startswith("learn.")]
    bars = [
        menu("lessons", "Lessons", "All lessons", [(t.name, t.lessons) for t in TOPICS]),
        menu("models", "Models", "All models", [(t.name, t.models) for t in TOPICS]),
        menu(
            "reference",
            "Reference",
            "All functions",
            [
                ("Every model", ["commands", *(f"command-{c}" for c in COMMANDS)]),
                ("Simulate", [m for t in TOPICS for m in t.models]),
                ("Learn", learn),
                ("Data, tables, and files", TOOLS),
            ],
        ),
    ]
    return json.dumps({"website": {"sidebar": bars}}, ensure_ascii=False, indent=1)


def live(name: str) -> str:
    return cell(LIVE[name], {"pm": pm}, "")


def ink(text: str) -> str:
    """The dark theme shows black lines in white. So the word "black" in the words of a page follows the theme too.

    The code of the page, its front matter, and the notebooks keep their "black".
    """
    parts = re.split(r"(\A---\n.*?\n---\n|^```.*?^```$|`[^`\n]+`)", text, flags=re.M | re.S)
    parts[::2] = [re.sub(r"\bblack\b", "[[black]{.pm-ink__word}]{.pm-ink}", words) for words in parts[::2]]
    return "".join(parts)


def write(job: tuple[str, str, str]) -> str:
    """One page. The pages do not depend on each other, so several of them can run at the same time."""
    file, kind, name = job
    makers = {"lesson": lesson_page, "model": model_page, "reference": reference_page, "command": command_page, "live": live}
    makers |= {"commands": lambda _: commands_page(), "macro102": lambda _: macro102_page()}
    with tempfile.TemporaryDirectory() as folder, contextlib.chdir(folder):  # pm.save writes files
        text = ink(makers[kind](name))
    (DOCS / file).write_text(text, encoding="utf-8")
    return file


def main() -> None:
    for folder in FOLDERS:
        shutil.rmtree(DOCS / folder, ignore_errors=True)
        (DOCS / folder).mkdir(parents=True)
    jobs = [(f"lessons/{x}.qmd", "lesson", x) for x in LESSONS]
    jobs += [(f"models/{x}.qmd", "model", x) for x in MODELS]
    jobs += [(f"reference/{slug(x)}.qmd", "reference", x) for x in functions()]
    jobs += [(f"reference/command-{x}.qmd", "command", x) for x in COMMANDS]
    jobs += [(f"_live/{x}.md", "live", x) for x in LIVE]
    jobs += [("reference/commands.qmd", "commands", ""), ("macro102.qmd", "macro102", "")]
    with ProcessPoolExecutor(max_workers=min(6, os.cpu_count() or 1)) as pool:
        done = list(pool.map(write, jobs))
    for file, text in indexes().items():
        (DOCS / file).write_text(text, encoding="utf-8")
    (DOCS / "changelog.qmd").write_text(changelog_page(), encoding="utf-8")
    (DOCS / "_sidebars.yml").write_text(sidebars(), encoding="utf-8")
    build_llms.main()
    graphs = list(GRAPHS.iterdir())
    size = sum(g.stat().st_size for g in graphs) / 1e6
    print(f"{len(done)} pages and parts, {len(graphs)} graphs ({size:.0f} MB)")


if __name__ == "__main__":
    main()
