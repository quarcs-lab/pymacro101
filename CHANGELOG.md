# Changes

## 0.3.0

- Ten new models: `growth`, `saving`, `ideas`, `jobs`, `labor`, `debt`, `spending`, `policy`, `inflation`, and `shocks`
- Eight of them also in the learning form, such as `pm.learn.saving`
- A Play button that lets the years pass, with the diagram and the path side by side
- A switch for a ratio scale
- `compare` draws the paths of two economies in one graph
- A saving rate of 20 gets a message that asks for 0.2
- The Python program of `python()` also puts a shock into the right years
- A second notebook with ten economies, and the commands for graphs of Macro 102


## 0.2.0

- Every graph has a slider for each number of the model. Several sliders move together, and the start stays visible.
- The browser calculates the model, so a graph also works in a saved web page: `pm.save(graph, "page.html")`
- `predict` shows your guess beside the answer
- `change` shows the start and now, with a sentence in plain words
- `check` separates a new idea from a mistake, and draws both equations
- `plot(slider=...)` is gone, because every graph has its sliders. `plot(sliders=["A"])` shows only some of them.
- A new notebook, built around eight questions
- `A = 2, k = 8` in one row, and the signs ½, ⅓, and ⅔

## 0.1.0

- The production model in two forms: `pm.learn.production` and `pm.production`
- `pm.learn.model` for a model of your own
- Equations in normal mathematics, shown as in a book and turned into Python
- Interactive graphs, with sliders
- Income and capital of 148 countries from the Penn World Table 11.0
