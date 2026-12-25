"""Writes notebooks/try-the-production-model.ipynb and runs it.

    uv run python tools/build_notebook.py

Change this script and not the notebook. The saved notebook has no output, so that it stays small.
"""

from pathlib import Path

import nbformat
from nbclient import NotebookClient
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

FILE = Path(__file__).resolve().parents[1] / "notebooks" / "try-the-production-model.ipynb"
INSTALL = "%pip install -q git+https://github.com/quarcs-lab/pymacro101"
BADGE = (
    "[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)]"
    "(https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/try-the-production-model.ipynb)"
)

CELLS = [
    f"""# Try the production model

{BADGE}

This notebook tries every command of `pymacro101` for its first model. Each result appears three times:

1. **Learn:** you write the equations.
2. **Simulate:** you get the result in one line.
3. **Raw Python:** you build it without the library.

Run the cells from top to bottom, and change the numbers as you like.""",
    ("python", INSTALL),
    ("python", "import pymacro101 as pm\n\npm.__version__"),
    """## 1. Learn: write the model yourself

Write each number and each equation in normal mathematics. A space means "times", and ^ means "to the power of".""",
    (
        "python",
        'islandia = pm.learn.production("""\n    A = 2                 # productivity\n    k = 8                 # tools per person\n    y = A k^(1/3)         # income per person\n""")\n\nislandia.equations()',
    ),
    "The next command puts your numbers into the equation and calculates the result.",
    ("python", "islandia.steps()"),
    "Now draw your own equation. Move the mouse over the curve to read its values.",
    ("python", 'islandia.plot(x="k", y="y")'),
    "Do you agree with the library?",
    ("python", "islandia.check()"),
    "Change a number, or change an equation. The first Islandia stays as it is.",
    ("python", 'islandia.change("k = 64").steps()'),
    ("python", 'islandia.change("y = A k^(1/2)").check()'),
    "This is the Python code of your equation:",
    ("python", "islandia.python()"),
    """### A whole economy

With all tools K and all people L, the model has more equations. The last line is a test: wages and rents together have to equal output.""",
    (
        "python",
        'island = pm.learn.production("""\n    A = 2                       # productivity\n    K = 800                     # number of tools\n    L = 100                     # number of people\n    Y = A K^(1/3) L^(2/3)       # output\n    r = 1/3 × Y / K             # rent of a tool\n    w = 2/3 × Y / L             # wage of a person\n    w L + r K = Y\n""")\n\nisland.steps()',
    ),
    ("python", 'island.plot(x="K", y="Y")'),
    """### What happens with a mistake?

The library does not guess. Remove the # in the next cell and run it, and read the message.""",
    ("python", '# pm.learn.production("A = 2 \\n k = 8 \\n y = A k^1/3")'),
    "## 2. Simulate: the same results in one line",
    ("python", "islandia = pm.production(A=2, k=8)\nislandia"),
    ("python", "islandia.plot()"),
    "Move productivity with the slider below the graph.",
    ("python", 'islandia.plot(slider="A")'),
    "An experiment: Islandia receives 64 tools per person.",
    ("python", "islandia.change(k=64).y"),
    "Many experiments at once:",
    ("python", "islandia.simulate(k=[1, 8, 27, 64])"),
    ("python", 'islandia.simulate(k=range(1, 65)).plot("w")'),
    "Compare two economies. How large is the gap, and where does it come from?",
    ("python", 'mainland = pm.production(A=6, k=64, name="Mainland")\nmainland.compare(islandia)'),
    ("python", "mainland.compare(islandia).plot()"),
    "The one-line form also knows its equations and its steps.",
    ("python", "island = pm.production(A=2, K=800, L=100)\nisland.steps()"),
    ("python", 'island.plot("markets")'),
    ("python", 'island.plot("shares")'),
    ("python", 'pm.production(A=2, K=8, L=8).plot("extra")'),
    """### Real countries

Income and tools are shares of the United States in 2023. The data come from the Penn World Table 11.0 (Feenstra, Inklaar and Timmer 2015, CC BY 4.0).""",
    ("python", 'pm.data("production").head()'),
    ("python", 'usa = pm.production(country="United States")\nusa.compare("Poland", "Brazil", "India")'),
    ("python", 'usa.compare("Poland", "Brazil", "India", "Kenya").plot()'),
    ("python", 'usa.plot("world")'),
    """## 3. Raw Python: the same results without the library

First the model, and then the graph.""",
    ("python", "def income(k, A):\n    return A * k ** (1 / 3)\n\nround(income(8, 2), 2)"),
    (
        "python",
        'import numpy as np\nimport plotly.graph_objects as go\n\ntools = np.linspace(0, 30, 200)\n\nfig = go.Figure()\nfig.add_scatter(x=tools, y=income(tools, 2), mode="lines")\nfig.add_scatter(x=[8], y=[income(8, 2)], mode="markers")\nfig.update_layout(title="Income per person in Islandia", xaxis_title="Tools per person, k",\n                  yaxis_title="Income per person, y", showlegend=False, template="plotly_white")\nfig',
    ),
    "All three ways give the same income:",
    (
        "python",
        'learned = pm.learn.production("A = 2 \\n k = 8 \\n y = A k^(1/3)").y\nsimulated = pm.production(A=2, k=8).y\nraw = income(8, 2)\n\nprint(learned, simulated, round(raw, 10))',
    ),
]


def build() -> nbformat.NotebookNode:
    cells = [new_markdown_cell(c) if isinstance(c, str) else new_code_cell(c[1]) for c in CELLS]
    for i, cell in enumerate(cells):
        cell["id"] = f"cell-{i:02d}"
    book = new_notebook(cells=cells)
    book.metadata = {
        "kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
        "language_info": {"name": "python"},
    }
    return book


if __name__ == "__main__":
    test = build()
    for cell in test.cells:
        if cell.source == INSTALL:
            cell.source = "pass"  # test the code of this folder and not the published one
    NotebookClient(test, timeout=120, kernel_name="python3").execute()
    FILE.parent.mkdir(exist_ok=True)
    nbformat.write(build(), FILE)
    print(FILE, "runs without an error,", len(test.cells), "cells")
