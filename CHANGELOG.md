# Changes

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
