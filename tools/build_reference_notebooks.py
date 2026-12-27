"""Writes one small notebook for each function, for the button "Open in Colab" on the website.

    uv run python tools/build_reference_notebooks.py            write them
    uv run python tools/build_reference_notebooks.py --check    fail when one of them is old
    uv run python tools/build_reference_notebooks.py --run      also run each one, as a student does

The examples come from the help of the function. The notebooks have no output, so they stay small.
"""

import os
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import nbformat
from nbclient import NotebookClient

sys.path.insert(0, str(Path(__file__).resolve().parent))

import edition
from build_notebook import FOLDER, INSTALL, badge, build
from build_site import functions, help_of, slug
from site_content import MODELS, SITE

HERE = FOLDER / "reference"


def rows(name: str) -> list:
    told = help_of(name)
    plain = name.removeprefix("learn.")
    pages = [f"[the reference]({SITE}/reference/{slug(name)}.html)"]
    if plain in MODELS:
        pages.insert(0, f"[the page of the model]({SITE}/models/{plain}.html)")
    out = [
        f"# pm.{name}\n\n{badge('reference/' + slug(name))}\n\n{told['first']}\n\n"
        "Press the ▶ button at the left of each gray cell, from top to bottom. Then change a number, and run the cell "
        f"again. You find more on {' and in '.join(pages)}.",
        ("python", INSTALL),
    ]
    for i, (source, words) in enumerate(told["examples"]):
        text = f"{words[0].upper()}{words[1:]}" if words else ("An example:" if i == 0 else "Another example:")
        out += [text if text[-1] in ".?!:" else text + ":", ("python", source)]
    if told["numbers"]:
        lines = "\n".join(f"- **{names}**: {text}" for names, text in told["numbers"])
        out.append(f"## What it takes\n\n{lines}")
    call = f"help(pm.{name})"
    out += ["The help of the library shows the same words:", ("python", call)]
    return out


def run(name: str) -> str:
    test = build(rows(name))
    for cell in test.cells:
        if cell.source == INSTALL:
            cell.source = "import pymacro101 as pm"  # test the code of this folder and not the published one
    with tempfile.TemporaryDirectory() as folder:
        NotebookClient(test, timeout=120, kernel_name="python3", resources={"metadata": {"path": folder}}).execute()
    return name


def main() -> None:
    if "--check" not in sys.argv:
        edition.check()
    HERE.mkdir(exist_ok=True)
    names = functions()
    files = {HERE / f"{slug(n)}.ipynb": nbformat.writes(build(rows(n))) + "\n" for n in names}
    if "--check" in sys.argv:
        old = [f.name for f, text in files.items() if not f.exists() or f.read_text(encoding="utf-8") != text]
        old += [f.name for f in HERE.glob("*.ipynb") if f not in files]
        if old:
            sys.exit(f"Run tools/build_reference_notebooks.py, because these notebooks are old: {', '.join(old)}")
    else:
        for file, text in files.items():
            file.write_text(text, encoding="utf-8")
    if "--run" in sys.argv:
        with ThreadPoolExecutor(max_workers=min(6, os.cpu_count() or 1)) as pool:
            print(len(list(pool.map(run, names))), "notebooks run without an error")
    print(len(files), "notebooks")


if __name__ == "__main__":
    main()
