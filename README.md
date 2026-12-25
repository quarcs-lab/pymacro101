# pymacro101

[![Tests](https://github.com/quarcs-lab/pymacro101/actions/workflows/tests.yml/badge.svg)](https://github.com/quarcs-lab/pymacro101/actions/workflows/tests.yml)
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/try-the-production-model.ipynb)

Macroeconomic models for a first course, in Python. Every model comes in two forms that give the same numbers and the same graphs:

- **Learn:** write the numbers and the equations in normal mathematics, and see each step.
- **Simulate:** get the results in one line.

This is an early version. It holds the first model, the production model, and names can still change.

## Install

```bash
pip install git+https://github.com/quarcs-lab/pymacro101
```

In Google Colab, put `%pip install -q` in the place of `pip install`.

## Learn: write the model yourself

```python
import pymacro101 as pm

islandia = pm.learn.production("""
    A = 2                 # productivity
    k = 8                 # tools per person
    y = A k^(1/3)         # income per person
""")

islandia.equations()  # the equations, as in a book
islandia.steps()  # y = A k^(1/3) = 2 × 8^(1/3) = 4
islandia.plot(x="k", y="y")  # an interactive graph of your equation
islandia.check()  # do you agree with the library?
islandia.python()  # the same calculation in Python
```

`pm.learn.model` does the same for a model of your own, with any letters:

```python
economy = pm.learn.model("""
    A = 2
    s = 0.2               # saving rate
    d = 0.1               # share of tools that wear out
    k = 1                 # tools per person
    y = A k^(1/3)         # income per person
    Δk = s y - d k        # new tools minus worn tools
""")

economy.simulate(years=50).plot("y")
```

## Simulate: one line

```python
islandia = pm.production(A=2, k=8)
mainland = pm.production(A=6, k=64, name="Mainland")

islandia.y  # 4.0
islandia.plot()  # the main graph
islandia.plot(slider="A")  # move productivity with the mouse
islandia.change(k=64)  # an experiment
islandia.simulate(k=[1, 8, 27])  # many experiments at once
mainland.compare(islandia)  # how large is the gap, and why?
mainland.compare(islandia).plot()
```

Real countries work in the same way:

```python
usa = pm.production(country="United States")
usa.compare("Poland", "Brazil", "India").plot()
usa.plot("world")
```

## How to write an equation

- **Multiply** with a space or with ×: `A k`, `1/3 × Y / K`. The name `AK` is one letter, and `A K` is a product.
- **Powers** use ^ with parentheses: `k^(1/3)`.
- **Greek letters** can be written in words: `pi` becomes π.
- **Names** can have several words: `potential Y = 100`.
- **Time:** `Δk` is the change of k until the next year, and `past π` is the inflation of last year.
- **Unknown letters:** `P = ?` asks the library to find P from the other lines, for example from `M V = P Y`. When two answers are possible, `x = ? near 5` says where to look.
- **Meaning:** the words after # explain a letter.

When a line can mean two things, such as `k^1/3`, the library stops and asks. It reads a fixed grammar and never runs the text as a program.

## Data

`pm.data()` lists the tables, and `pm.data("production")` loads income and capital per person for 148 countries. The source is the [Penn World Table 11.0](https://doi.org/10.34894/FABVLR) (Feenstra, Inklaar and Timmer 2015), with the license CC BY 4.0. The [notes on the data](src/pymacro101/datasets/README.md) list the changes.

## Save a graph for print

```bash
pip install "pymacro101[print] @ git+https://github.com/quarcs-lab/pymacro101"
```

```python
pm.save(islandia.plot(), "figure.pdf")
```

This also needs Google Chrome.

## Develop

```bash
uv sync
uv run pytest
uv run ruff check
uv run python tools/build_notebook.py     # after a change to the notebook
```

## License

The code has the [MIT license](LICENSE). The data keep their own license.
