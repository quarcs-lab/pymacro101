"""Tests the website after `quarto render docs`.

    uv run python tools/check_site.py

Is every model, function, named graph, and lesson there? Does every link lead somewhere? Does an answer stay closed?
"""

import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))

from build_notebook import NOTEBOOKS
from build_site import COMMANDS, TOOLS, functions, slug
from facts_pages import FACTS
from site_content import COLAB, LESSONS, MODELS, SITE, TOPICS

import pymacro101 as pm

ROOT = Path(__file__).resolve().parents[1]
DOCS, SITE_FOLDER = ROOT / "docs", ROOT / "docs" / "_site"


class Page(HTMLParser):
    def __init__(self, text: str):
        super().__init__()
        self.links: list[str] = []
        self.names: set[str] = set()
        self.answers = self.graphs = 0
        self.feed(text)

    def handle_starttag(self, tag: str, attrs: list) -> None:
        a = dict(attrs)
        if a.get("id"):
            self.names.add(a["id"])
        self.links += [a[k] for k in ("href", "src") if a.get(k)]
        self.answers += tag == "details" and "pm-answer" in (a.get("class") or "")
        self.graphs += tag == "iframe" and "pm-graph" in (a.get("class") or "")


def graph_names(model: object) -> list[str]:
    try:
        model.plot("no such graph")
    except ValueError as problem:
        return str(problem).split("You can draw: ")[1].rstrip(".").split(", ")
    raise AssertionError("A wrong name should give a list of the graphs.")


def everything_is_there() -> list[str]:
    bad = []
    listed = [m for t in TOPICS for m in t.models]
    if sorted(listed + TOOLS + ["learn", "facts"]) != sorted(pm.__all__) or sorted(listed) != sorted(MODELS):
        bad.append("The topics do not hold every function of the library exactly once.")
    if f"{len(FACTS)} data functions" not in (DOCS / "index.qmd").read_text(encoding="utf-8"):
        bad.append(f"index.qmd should say: {len(FACTS)} data functions")
    lessons = [x for t in TOPICS for x in t.lessons]
    files = [f.stem for f in (ROOT / "notebooks").glob("*.ipynb")]
    if sorted(lessons) != sorted(files) or sorted(lessons) != sorted(LESSONS):
        bad.append("The topics do not hold every lesson exactly once.")
    if f"{len(MODELS)} models, {len(LESSONS)} lessons" not in (DOCS / "index.qmd").read_text(encoding="utf-8"):
        bad.append(f"index.qmd should say: {len(MODELS)} models, {len(LESSONS)} lessons")
    for name, page in MODELS.items():
        code = "\n".join(source for _, _, source in page.graphs + page.real)
        made = [getattr(pm, name)()]
        if country := re.search(rf'pm\.{name}\(country="([^"]+)"', code):
            made.append(getattr(pm, name)(country=country[1]))
        for model in made:
            main, *others = graph_names(model)
            bad += [f'models/{name}: the graph "{g}" is missing' for g in others if f'plot("{g}"' not in code]
            if ".plot()" not in code and f'plot("{main}"' not in code:
                bad.append(f"models/{name}: the main graph is missing")
    return bad


def pages_are_good() -> list[str]:
    bad = []
    pages = {f: Page(f.read_text(encoding="utf-8")) for f in SITE_FOLDER.rglob("*.html") if "site_libs" not in f.parts}
    wanted = [f"lessons/{x}" for x in LESSONS] + [f"models/{x}" for x in MODELS]
    alone = [slug(x) for x in functions()] + [f"command-{x}" for x in COMMANDS]
    wanted += [f"reference/{x}" for x in alone]
    wanted += [f"facts/{x}" for x in FACTS] + ["facts/index", "facts/gallery", "choose-data"]
    wanted += ["index", "teachers", "data", "equations", "macro102", "use-with-llms", "changelog", "reference/commands"]
    bad += [f"The page {w} is missing." for w in wanted if SITE_FOLDER / f"{w}.html" not in pages]
    for name in alone:  # each function has a notebook of its own, on its page and in the list of all functions
        button = f"{COLAB}/reference/{name}.ipynb"
        for place in (f"reference/{name}", "reference/index"):
            page = pages.get(SITE_FOLDER / f"{place}.html")
            if page and button not in page.links:
                bad.append(f"{place} has no button for the notebook of {name}")
    for name in FACTS:
        button = f"{COLAB}/reference/facts-{name}.ipynb"
        for place in (f"facts/{name}", "reference/index"):
            page = pages.get(SITE_FOLDER / f"{place}.html")
            if page and button not in page.links:
                bad.append(f"{place} has no button for the notebook of facts-{name}")
    count = 0
    for file, page in pages.items():
        short = file.relative_to(SITE_FOLDER)
        text = file.read_text(encoding="utf-8")
        bad += [f"{short} holds {w}" for w in ("/Users/", "/home/runner", "http://localhost") if w in text]
        if short.parts[0] == "graphs":
            continue
        for link in page.links:
            if link.startswith(COLAB):
                if not (ROOT / "notebooks" / link.removeprefix(COLAB + "/")).exists():
                    bad.append(f"{short}: no notebook for {link}")
                continue
            if link.startswith(SITE):
                link = "/" + link.removeprefix(SITE).lstrip("/")
            parts = urlsplit(link)
            if parts.scheme or link.startswith("//"):
                continue
            count += 1
            path = unquote(parts.path)
            goal = SITE_FOLDER / path.lstrip("/") if path.startswith("/") else file.parent / path if path else file
            goal = goal.resolve()
            goal = goal / "index.html" if goal.is_dir() else goal
            if not goal.exists():
                bad.append(f"{short}: {link} leads nowhere")
            elif parts.fragment and goal in pages and unquote(parts.fragment) not in pages[goal].names:
                bad.append(f"{short}: {link} has no such place")
    for lesson in LESSONS:
        answers = sum(c.count('<details class="pm-answer">') for c in NOTEBOOKS[lesson] if isinstance(c, str))
        page = pages.get(SITE_FOLDER / "lessons" / f"{lesson}.html")
        if page and page.answers != answers:
            bad.append(f"lessons/{lesson} has {page.answers} closed answers and not {answers}")
    graphs = sum(p.graphs for p in pages.values())
    print(f"{len(pages)} files, {count} links inside the site, {graphs} live graphs")
    return bad


def words_are_plain() -> list[str]:
    files = [*DOCS.glob("*.qmd"), ROOT / "tools" / "site_content.py"]
    files = [f for f in files if f.name != "changelog.qmd"]
    return [f"{f.name} has an em dash" for f in files if "—" in f.read_text(encoding="utf-8")]


if __name__ == "__main__":
    problems = everything_is_there() + pages_are_good() + words_are_plain()
    print("\n".join(problems) or "The website is complete, and every link works.")
    sys.exit(bool(problems))
