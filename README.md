# pymacro101

[![Tests](https://github.com/quarcs-lab/pymacro101/actions/workflows/tests.yml/badge.svg)](https://github.com/quarcs-lab/pymacro101/actions/workflows/tests.yml)
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/try-the-production-model.ipynb)

Macroeconomic models for a first course, in Python. Every graph has a slider for each number of the model, so students move an economy and watch what happens.

```python
import pymacro101 as pm

pm.production(A=2, k=8).plot()
```

Every model comes in two forms that give the same numbers and the same graphs:

- **Learn:** write the numbers and the equations in normal mathematics, and see each step.
- **Simulate:** get the results in one line.

This is an early version. It holds the first model, the production model, and names can still change.

## Install

```bash
pip install git+https://github.com/quarcs-lab/pymacro101
```

In Google Colab, put `%pip install -q` in the place of `pip install`.

## What a graph shows

- **Several sliders at once**, or a box to type a number.
- **The start stays visible.** An orange arrow is a move along the curve. A green arrow is a move of the whole curve.
- **The equation with its numbers**, such as y = A k^(1/3) = 2 × 64^(1/3) = 8.
- **A sentence in plain words**, such as "With 8 times the tools per person, Islandia has twice the income per person."

The browser calculates the model, so the sliders also work in a saved web page and in a notebook that is not running. The graph needs the internet once, to load the drawing library. `.figure` gives the same graph as a normal Plotly figure, without sliders.

## Learn: write the model yourself

```python
islandia = pm.learn.production("""
    A = 2                 # productivity
    k = 8                 # tools per person
    y = A k^(1/3)         # income per person
""")

islandia.equations()  # the equations, as in a book
islandia.steps()  # y = A k^(1/3) = 2 × 8^(1/3) = 4
islandia.plot()  # the graph of your equation, with its sliders
islandia.predict("k = 64", "y = 32")  # say what you expect, and then see the answer
islandia.change("k = 64")  # an experiment: the start and now, side by side
islandia.change("y = A k^(1/2)").check()  # compare your own equation with the library
islandia.python()  # the same calculation in Python
```

`pm.learn.model` does the same for a model of your own, with any letters. It gets its sliders from the numbers that you type:

```python
economy = pm.learn.model("""
    A = 2                 # productivity
    s = 0.2               # saving rate
    d = 0.1               # share of tools that wear out
    k = 1                 # tools per person
    y = A k^(1/3)         # income per person
    Δk = s y - d k        # new tools minus worn tools
""")

economy.plot(x="k", y=["s y", "d k"])
economy.simulate(years=50).plot("y")
```

## Simulate: one line

```python
islandia = pm.production(A=2, k=8)
mainland = pm.production(A=6, k=64, name="Mainland")

islandia.y  # 4.0
islandia.predict(k=64, y=32)
islandia.change(k=64).plot()
islandia.simulate(k=[1, 8, 27])  # many experiments at once
mainland.compare(islandia).plot()  # how large is the gap, and why?

island = pm.production(A=2, K=800, L=100)  # a whole economy
island.plot("extra")  # what does one more tool add?
island.plot("markets")  # the rent of a tool and the wage of a person
island.plot("shares")  # who earns the output?
```

Real countries work in the same way:

```python
usa = pm.production(country="United States")
usa.compare("Poland", "Brazil", "India").plot()
usa.plot("world")
```

## How to write an equation

- **Multiply** with a space or with ×: `A k`, `1/3 × Y / K`. The name `AK` is one letter, and `A K` is a product.
- **Powers** use ^ with parentheses: `k^(1/3)`. The sign ⅓ works too.
- **Greek letters** can be written in words: `pi` becomes π.
- **Names** can have several words: `potential Y = 100`.
- **Time:** `Δk` is the change of k until the next year, and `past π` is the inflation of last year.
- **Unknown letters:** `P = ?` asks the library to find P from the other lines, for example from `M V = P Y`. When two answers are possible, `x = ? near 5` says where to look.
- **Several in one row:** `A = 2, k = 8` is the same as two lines.
- **Meaning:** the words after # explain a letter.

When a line can mean two things, such as `k^1/3`, the library stops and asks. It reads a fixed grammar and never runs the text as a program.

## Data

`pm.data()` lists the tables, and `pm.data("production")` loads income and capital per person for 148 countries. The source is the [Penn World Table 11.0](https://doi.org/10.34894/FABVLR) (Feenstra, Inklaar and Timmer 2015), with the license CC BY 4.0. The [notes on the data](src/pymacro101/datasets/README.md) list the changes.

## Save a graph

```python
pm.save(islandia.plot(), "islandia.html")  # a web page that keeps the sliders
pm.save(islandia.plot(), "figure.pdf")  # a picture for print
```

A picture also needs Google Chrome and two more packages:

```bash
pip install "pymacro101[print] @ git+https://github.com/quarcs-lab/pymacro101"
```

## Develop

```bash
uv sync
uv run pytest
uv run ruff check
uv run python tools/build_notebook.py     # after a change to the notebook
```

## License

The code has the [MIT license](LICENSE). The data keep their own license.
