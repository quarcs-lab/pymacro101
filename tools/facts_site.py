"""The part of the website about `pm.facts`: a page for each function, the list of all of them, and the gallery.

tools/build_site.py calls it. The words and the examples are in tools/facts_pages.
"""

from __future__ import annotations

import re

from facts_pages import FACTS, TOPIC
from site_content import MODELS

import pymacro101 as pm

TOPICS = pm.facts.TOPICS
ICONS = dict(zip(TOPICS, ("graph-up-arrow", "activity", "people", "coin", "bank2", "bank", "globe-americas", "currency-exchange"), strict=True))
QUESTIONS = dict(
    zip(
        TOPICS,
        (
            "Which countries are rich, and why?",
            "How much does a country make, and who buys it?",
            "Who has a job, and who gets the income?",
            "How fast do prices rise, and what does money have to do with it?",
            "Which interest rates do central banks choose?",
            "How much do governments owe, and what does it cost them?",
            "What do countries sell to each other, and who lends to whom?",
            "What is a currency worth, and what happens in a crisis?",
        ),
        strict=True,
    )
)
IDS = {topic: re.sub(r"[^a-z]+", "-", topic.lower()) for topic in TOPICS}


SHARED = {  # the words that mean the same in every function
    "countries": 'names, such as `"Bolivia"` or `["Bolivia", "Japan"]`, a group, such as `"OECD"`, or `"all"`',
    "country": "one country. With a group, it gets a color",
    "since": "the first year",
    "until": "the last year",
    "year": "one year, such as `year=2020`, a list of years, such as `year=[2000, 2020]`, or the average of a period, such as `year=(2003, 2007)`",
    "by": '`"region"` or `"income"` for the country in the middle of each group, or `"decade"`',
    "average": "a smooth line: with `average=5`, each number is the average of five years",
}


def takes(site, name: str) -> list[list[str]]:
    """Every argument of a function: the words of its help, and the ones that all functions share."""
    from inspect import signature

    known = {n.strip(): words for names, words in site.help_of(f"facts.{name}")["numbers"] for n in names.split(",")}
    takes_decades = "decade" not in known.get("by", "decade") or name.startswith("countries_with")
    own = {"by": '`"region"` or `"income"` for the country in the middle of each group'} if takes_decades else {}
    out = []
    for n in signature(site.find(f"facts.{name}")).parameters:
        words = known.get(n) or own.get(n) or SHARED[n]
        if out and out[-1][1] == words:
            out[-1][0] += f", {n}"
        else:
            out.append([n, words])
    return out


def said(site, name: str) -> str:
    """How to write the call, without the words that only a programmer needs."""
    return site.signature(f"facts.{name}").partition(" -> ")[0].replace("*, ", "").replace("'", '"')


def first_call(name: str) -> str:
    return f"pm.facts.{name}({FACTS[name].start}).plot()"


def calls(name: str) -> list[tuple[str, str, str]]:
    """The other graphs of a page: head, words, and code."""
    return [(head, words, f"pm.facts.{call}") for head, words, call in FACTS[name].graphs]


def wide(source: str, room: int = 88) -> str:
    """A long call on several lines, so nobody has to move the code box to the side."""
    if len(source) <= room or "\n" in source:
        return source
    before, _, rest = source.partition("(")
    depth, parts, part, inside = 0, [], "", False
    for i, c in enumerate(rest):  # the arguments of the function
        inside ^= c == '"'
        depth += 0 if inside else (c in "([{") - (c in ")]}")
        if depth < 0:
            return f"{before}(\n" + "".join(f"    {p.strip()},\n" for p in [*parts, part]) + rest[i:] if part.strip() else source
        if c == "," and depth == 0 and not inside:
            parts.append(part)
            part = ""
        else:
            part += c
    return source


def names_of(name: str) -> str:
    """The other graphs and tables of the answer, by their names."""
    answer = eval(first_call(name).removesuffix(".plot()"), {"pm": pm})  # noqa: S307
    out = []
    for word, command, known in (("Graphs", "plot", answer.graphs), ("Tables", "table", answer.tables)):
        if len(known) > 1:
            out.append(f"- **{word}:** " + ", ".join(f'`.{command}("{i}")`' for i in known) + ". Without a name, you get the first one.\n")
    return "## Its graphs and tables\n\n" + "".join(out) + "\n" if out else ""


def page(site, name: str) -> str:
    one, told, names = FACTS[name], site.help_of(f"facts.{name}"), {"pm": pm}
    more = [x for x in TOPICS[TOPIC[name]] if x != name]

    def cell(source: str) -> str:
        return site.cell(wide(source), names, "../")

    out = [
        site.front(one.title, subtitle=one.question, description=f"{one.question} The function pm.facts.{name}() of pymacro101 draws real data."),
        f"::: {{.pm-actions}}\n[`pm.facts.{name}()`]{{.pm-call}} {site.colab('reference/facts-' + name)} {site.button('All data functions', 'index.qmd')}\n:::\n\n",
        one.idea + "\n\n## The graph\n\n",
        cell(first_call(name)),
        *(f"## {head}\n\n{words}\n\n" + cell(source) for head, words, source in calls(name)),
        f"## Your own table\n\n{one.own_words}\n\n" + cell(one.table(name)) if one.own else "",
        "## Where the numbers come from\n\n" + cell(first_call(name).removesuffix(".plot()") + ".sources()"),
        "::: {.callout-note}\n## What the data cannot say\n\n" + "".join(f"- {i}\n" for i in one.care) + ":::\n\n",
        "## What stands between the parentheses\n\n```{.python .pm-signature}\n" + said(site, name) + "\n```\n\n" + site.numbers_table(takes(site, name)).replace("| Number |", "| Name |"),
        told["other"] + "\n\n" if told["other"] else "",
        f"[Countries, years, and forms](../choose-data.qmd) explains the words that all data functions share. `help(pm.facts.{name})` shows this list in a notebook.\n\n",
        names_of(name),
        f"## Your turn\n\n{one.yours}\n\n",
    ]
    if one.model:
        out.append("## The model for this topic\n\nThe data show what happened. A model says how it could work.\n\n" + site.grid([site.model_card(one.model, "../")]))
    out.append(f"## More about {TOPIC[name][0].lower()}{TOPIC[name][1:]}\n\n" + site.grid([card(x) for x in more]))
    return "".join(out)


def card(name: str) -> str:
    one = FACTS[name]
    return f"""::: {{.g-col-12 .g-col-md-6 .g-col-lg-4 .pm-card}}
### [{one.title}](../facts/{name}.qmd)
{one.question}

[`pm.facts.{name}()`]{{.pm-call}}
:::
"""


def index(site) -> str:
    out = [
        site.front("Real data", subtitle=f"{len(FACTS)} functions, one for each topic. You choose the countries and the years.", toc=True, **{"toc-depth": 2}),
        "Each function of `pm.facts` draws one topic with the data of real countries: inflation, unemployment, public debt, and many more. "
        "Write the name of the topic, and you have a graph. Then put your own countries and years between the parentheses.\n\n",
        site.code('import pymacro101 as pm\n\npm.facts.inflation().plot()\npm.facts.inflation(["Bolivia", "Japan"], since=1992).plot()   # your countries and your years'),
        "\n[Countries, years, and forms](../choose-data.qmd) shows how to choose. [The gallery](gallery.qmd) has all graphs on one page.\n\n",
    ]
    for topic, names in TOPICS.items():
        out.append(f"## {site.icon(ICONS[topic])}{topic} {{#{IDS[topic]}}}\n\n{QUESTIONS[topic]}\n\n" + site.grid([card(x) for x in names]))
    return "".join(out)


def gallery(site) -> str:
    """The first graph of each function, with its line of code."""
    out = [
        site.front("Gallery of real data", subtitle=f"{len(FACTS)} graphs, and the line of code for each one.", toc=True, **{"toc-depth": 2}),
        "Write `import pymacro101 as pm` once at the top of a notebook. Then copy a line, and you have the graph. After that, change the countries or the years. "
        "[Countries, years, and forms](../choose-data.qmd) shows what you can change.\n\n::: {.pm-no-colab}\n\n",
    ]
    for topic, names in TOPICS.items():
        cards = []
        for name in names:
            source = first_call(name)
            cards.append(f"::: {{.g-col-12 .g-col-xl-6 .pm-figure}}\n### [{FACTS[name].title}]({name}.qmd) {{#{name.replace('_', '-')}}}\n\n" + site.cell(source, {"pm": pm}, "../") + ":::\n")
        out.append(f"## {topic} {{#{IDS[topic]}}}\n\n" + site.grid(cards))
    return "".join(out) + ":::\n"


def with_model(name: str) -> str:
    """The lines at the end of the page of a model: the data functions for the same topic."""
    found = [x for x, one in FACTS.items() if one.model == name]
    if not found:
        return ""
    rows = "".join(f"- [{FACTS[x].title}](../facts/{x}.qmd): `{first_call(x)}`\n" for x in found)
    return f"## Real data for this topic\n\nThe model says how it could work. These lines show what happened in real countries. Each one takes your countries and your years.\n\n{rows}\n"


def rows(site) -> str:
    """The list for the reference: function, first sentence, and notebook, under each topic."""
    out = []
    for topic, names in TOPICS.items():
        lines = "".join(f"| [`pm.facts.{n}`](../facts/{n}.qmd) | {site.help_of('facts.' + n)['first']} | {site.to_colab('reference/facts-' + n)} |\n" for n in names)
        out.append(f"### {topic}\n\n| Function | What it draws | Notebook |\n|:---|:---|:---|\n{lines}" + '\n: {tbl-colwidths="[34,42,24]"}\n\n')
    return "".join(out)


assert all(not p.model or p.model in MODELS for p in FACTS.values())
