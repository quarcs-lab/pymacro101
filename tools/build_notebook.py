"""Writes notebooks/try-the-production-model.ipynb and runs it.

    uv run python tools/build_notebook.py

Change this script and not the notebook. The saved notebook has no output, so that it stays small.
"""

from pathlib import Path

import nbformat
from nbclient import NotebookClient
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

FILE = Path(__file__).resolve().parents[1] / "notebooks" / "try-the-production-model.ipynb"
INSTALL = "%pip install -q git+https://github.com/quarcs-lab/pymacro101\n\nimport pymacro101 as pm"
BADGE = (
    "[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)]"
    "(https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/try-the-production-model.ipynb)"
)

CELLS = [
    f"""# Why are some countries richer than others?

{BADGE}

You will answer this question with a small model of an island, and then with data for 148 countries.

You need no Python for this. Press the ▶ button at the left of each gray cell, from top to bottom. The graphs have sliders, so move them. When a cell asks for a prediction, change the number first and then run the cell. A wrong prediction is useful, because it shows you where the model surprises you.""",
    ("python", INSTALL),
    """## 1. Meet the island

Every person on Islandia works with some tools: hammers, ovens, computers. One line opens the island.

**Try this:** move **k**, and then move **A**. One slider moves the point along the curve. The other one moves the whole curve. Which one does what?""",
    ("python", "pm.production(A=2, k=8).plot()"),
    """## 2. Write the model yourself

The graph came from one equation. Now you write it, in normal mathematics. A space means "times", and ^ means "to the power of". The words after # say what each letter means.""",
    (
        "python",
        'islandia = pm.learn.production("""\n    A = 2                 # productivity\n    k = 8                 # tools per person\n    y = A k^(1/3)         # income per person\n""")\n\nislandia.steps()',
    ),
    "This is the graph of *your* equation. It has a slider for each number that you typed.",
    ("python", "islandia.plot()"),
    """## 3. What do eight times the tools bring?

Today each person has 8 tools and an income of 4. A ship brings many new tools, and now each person has 64.

**Predict:** what is the new income? Replace the 32 by your own number, and run the cell.""",
    ("python", 'islandia.predict("k = 64", "y = 32")'),
    """**What happened?** Eight times the tools give only twice the income. One person can use only so many tools at the same time, so each new tool helps less than the one before.""",
    """## 4. Does the tenth tool help as much as the first?

Here is a small island with 8 people. Each bar is one more tool.

**Try this:** move the number of people. Do the last tools become more useful?""",
    ("python", 'small = pm.production(A=2, K=8, L=8)\nsmall.plot("extra")'),
    """**What happened?** The first tool adds the most, and every later tool adds less. Economists call this *diminishing returns*. More people make each tool more useful, but the bars still fall.""",
    """## 5. What if the island gets better ideas instead?

Productivity **A** is everything that makes the same tools and the same people produce more: better methods, better skills, better rules.

**Predict:** A goes from 2 to 4, and each person still has 8 tools. What is the new income?""",
    ("python", 'islandia.predict("A = 4", "y = 5")'),
    """**What happened?** Twice the productivity gives twice the income. It has no diminishing returns in this model. Look at the arrow: it points up, because the whole curve moved.""",
    """## 6. Who earns the output?

A whole island has 800 tools and 100 people. People earn wages, and the owners of tools earn rent.

**Predict:** the island gets many more tools. Does the share of the wages go up, go down, or stay? Say it aloud, and then move **K**.""",
    ("python", 'island = pm.production(A=2, K=800, L=100)\nisland.plot("shares")'),
    """**What happened?** The bar grows, but the two shares never change. The next graph shows why. Move **K** again: the rent of each tool falls, and the wage of each person rises.""",
    ("python", 'island.plot("markets")'),
    """## 7. Tools or productivity?

Mainland has 64 tools per person, and its productivity is 6. Its income is six times as high as in Islandia. Which part comes from tools, and which part from productivity?""",
    (
        "python",
        'mainland = pm.production(A=6, k=64, name="Mainland")\nmainland.compare(pm.production(A=2, k=8)).plot()',
    ),
    """Follow the arrows. The orange arrow shows what Islandia gains with the tools of Mainland. The green arrow shows what it still needs: productivity.

## 8. Real countries

Now the same comparison with data for 2023. All numbers are shares of the United States.

**Predict:** India has 15 percent of the tools per person of the United States. Do tools explain most of the gap in income?""",
    (
        "python",
        'usa = pm.production(country="United States")\nusa.compare("Poland", "Brazil", "India", "Kenya").plot()',
    ),
    """**What happened?** For these four countries, productivity explains more of the gap than tools. Go to another country in the list below the graph, and compare again.

What if every country had the productivity of the United States? Each point below is a country. Put the mouse on a point to see its name.""",
    ("python", 'usa.plot("world")'),
    """**What happened?** Most points lie above the line, so the model expects these countries to be richer than they are. Tools alone do not explain why some countries are poor. The missing part is productivity, and that is the next question of economics: where does it come from?""",
    """## 9. Your own experiment

What if tools helped more than we think? Change the power 1/3 to 1/2, and compare your equation with the one of the library. Try other powers too.""",
    ("python", 'islandia.change("y = A k^(1/2)").check()'),
    """**Three questions for you:**

1. How many tools per person does Islandia need for an income of 6? Find it with a slider.
2. Islandia has twice the tools *and* twice the people. What happens to income per person? Use `island.predict(K=1600, L=200, y=8)`.
3. Choose your own country with `pm.production(country="...")`. What would its income be with the productivity of the United States?""",
    """## 10. Extra: the same results in plain Python

You can skip this part. It shows that the library hides nothing. This command writes the Python program of your equation:""",
    ("python", "islandia.python()"),
    "And this is the graph of Section 1, without the library and without its sliders:",
    (
        "python",
        'import numpy as np\nimport plotly.graph_objects as go\n\n\ndef income(k, A):\n    return A * k ** (1 / 3)\n\n\ntools = np.linspace(0, 20, 200)\n\nfig = go.Figure()\nfig.add_scatter(x=tools, y=income(tools, 2), mode="lines")\nfig.add_scatter(x=[8], y=[income(8, 2)], mode="markers")\nfig.update_layout(\n    title="Income per person in Islandia",\n    xaxis_title="Tools per person, k",\n    yaxis_title="Income per person, y",\n    showlegend=False,\n    template="plotly_white",\n)\nfig',
    ),
    "All three ways give the same income:",
    (
        "python",
        'print("your equation:", islandia.y)\nprint("one line:     ", pm.production(A=2, k=8).y)\nprint("plain Python: ", round(income(8, 2), 10))',
    ),
    "The data come from the Penn World Table 11.0 (Feenstra, Inklaar and Timmer 2015, CC BY 4.0).",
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
            cell.source = "import pymacro101 as pm"  # test the code of this folder and not the published one
    NotebookClient(test, timeout=120, kernel_name="python3").execute()
    FILE.parent.mkdir(exist_ok=True)
    nbformat.write(build(), FILE)
    print(FILE, "runs without an error,", len(test.cells), "cells")
