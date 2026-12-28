# pymacro101: teaching and software audit

**Implementation follow-up:** A01–A08 and T01 are addressed in version 0.25.1 and the regenerated lessons. See [fixes and final verification](#implementation-follow-up) for the changes, regression coverage, and Colab results. The original audit below preserves the evidence from before these changes.

**Date:** 28 December 2026

**Audience:** first-time undergraduates with no prior economics or Python knowledge

**Use:** a companion to instructor-led teaching, primarily in Google Colab

**Original deliverable:** findings and recommended fixes; implementation was authorized in the subsequent request

The library provides a substantial foundation for this use. Its lessons connect predictions, equations, experiments, and real countries, and the supplied notebooks run successfully. The most urgent defect is inconsistent input validation: students can obtain impossible economic results through commands that appear equivalent to validated commands. Python exports and keyboard access also need attention before treating every advertised workflow as dependable.

This audit identifies **eight technical findings and one teaching-design finding**. The findings below concern reproduced behavior or directly inspected interface limitations. Recommendations about classroom effectiveness are distinguished from software defects.

## Versions and scope

GitHub `main` was checked directly with `git ls-remote` and matched the clean local checkout:

| Item | Audited version |
| --- | --- |
| Latest GitHub `main` | [`53ec2fb3232056dd81b504f6b5f7d5510f0cdda8`](https://github.com/quarcs-lab/pymacro101/commit/53ec2fb3232056dd81b504f6b5f7d5510f0cdda8) |
| Library installed by the current Colab notebooks | [`937e85b4fb4bc487aab3302684615af1aca708c4`](https://github.com/quarcs-lab/pymacro101/commit/937e85b4fb4bc487aab3302684615af1aca708c4), version `0.25.0` |
| Source tree shared by both commits | `580b93fe7ec415eb5354acb2339c55797a432dca` |

The two commits have **identical `src/` trees**. Therefore, the implementation findings apply to both versions. The student workflow audited here uses the notebook files on current `main`, whose installation cells load the pinned library commit. This is the workflow linked from the README; it does not mean that historical notebook files at the pinned commit are identical to today's lessons.

Coverage included the 20 public models, equation reading and solving, simulations and comparisons, graph generation and browser controls, lesson explanations and exercises, data documentation, tests, build configuration, and distribution contents. The README and teacher guide supplied the intended curriculum. No additional textbook alignment was imposed.

## Verification results

| Check | Result |
| --- | --- |
| Existing full test suite | **3,205 passed, 1 skipped**, in 547.44 seconds, using the existing Python 3.14.4 environment |
| Ruff | Passed with `ruff check --no-cache` |
| Fresh distribution build | Wheel and source distribution built successfully |
| Optional exports, checked separately | Production and gifts graphs generated HTML, SVG, PNG, and PDF files; table HTML and LaTeX exports succeeded; visual inspection found the gifts legend cropping in A08 |
| Fresh wheel installation | Installed successfully into an isolated Python 3.12.12 environment |
| All current notebooks, executed locally | **73 passed: 20 lessons and 53 reference notebooks; 931 code cells; 627 HTML outputs** |
| Original installation command in actual Google Colab | `start-here.ipynb` completed all **13 code cells**; its final comparison showed `3.2430` for both the library and plain Python |
| Actual Colab interaction | Changing the second island's growth from 1 to 3 produced the stated `3.24` income ratio; reset restored the original graph |
| Declared dependency lower bounds | All 20 models produced a default Plotly figure and an HTML table with Python 3.11.11, NumPy 1.26.0, pandas 2.1.0, Plotly 5.24.0, and Great Tables 1.0.0 |
| Current dependency versions | Notebook execution used NumPy 2.5.5, pandas 3.1.2, Plotly 7.3.0, and Great Tables 1.3.0 |
| Documented graph variants | Generated 146 graph pages; seven additional combinations correctly refused graphs requiring a different production-model form |
| Browser and accessibility sampling | Examined eight exported views at desktop and 390-pixel widths; no horizontal body overflow in those samples; automated accessibility scan found the contrast issue in A07 |
| Published interface | Reproduced A04 and A06; followed the guided gifts story through its four graphs and 40-year conclusion |

For local notebook execution, installation magic was removed **only from in-memory copies** after installing the freshly built wheel. Other code cells ran in separate Jupyter kernels, with real public data downloads enabled. The original Git installation line was exercised separately in actual Colab. No notebook files were rewritten.

The eight browser samples were production, saving, saving with steps, the initial guided gifts question, the economy game, labor, inflation, and growth. This is a browser sample, not a claim that every possible interaction in all 146 generated pages received a visual inspection.

## Findings by priority

**High** means a student can receive a materially misleading economic result through a normal public workflow. **Medium** means an advertised workflow gives an incorrect result or creates a substantial learning/access barrier. **Low** means a narrower usability defect. These are audit priorities, not security severity scores.

| ID | Priority | Finding | Classification |
| --- | --- | --- | --- |
| A01 | High | Equivalent ways to change parameters enforce different economic constraints | Reproduced defect |
| A02 | Medium | Exported Python can choose the wrong equilibrium or accept a failed solve | Reproduced defect |
| A03 | Medium | Exported dynamic programs leave stocks and derived values at different dates | Reproduced interface/correctness defect |
| A04 | Medium | Advancing teaching steps discards keyboard focus | Reproduced accessibility defect |
| A05 | Medium | Hover-based graph-reading exercises lack an equivalent live values interface | Inspected accessibility limitation |
| A06 | Medium | Numeric boxes silently turn invalid percentages into a different experiment | Reproduced usability defect |
| A07 | Low | Editable conditional controls have insufficient text contrast | Measured accessibility defect |
| A08 | Low | Four-panel print exports crop out the first legend row | Reproduced export defect |
| T01 | Medium | Colab displays prediction answers before students perform the experiment | Confirmed teaching-design limitation |

### A01. Parameter changes bypass economic constraints

**Evidence.** Constructor validation includes checks for each model's `positive` parameters. Keyword changes call `Model._number()`, which does not generally check that declaration. Text changes reread the model without applying the same numeric validation. See [constructor validation](https://github.com/quarcs-lab/pymacro101/blob/53ec2fb3232056dd81b504f6b5f7d5510f0cdda8/src/pymacro101/models/_make.py#L11), [`Model._number()`](https://github.com/quarcs-lab/pymacro101/blob/53ec2fb3232056dd81b504f6b5f7d5510f0cdda8/src/pymacro101/_model.py#L289), and [`Model.change()`](https://github.com/quarcs-lab/pymacro101/blob/53ec2fb3232056dd81b504f6b5f7d5510f0cdda8/src/pymacro101/_model.py#L430).

These commands reproduce the discrepancy:

```python
import pymacro101 as pm

pm.jobs(f=-0.1)                 # correctly raises ValueError
pm.jobs().change(f=-0.1).table() # accepts it
pm.jobs().change("f = -0.1").plot()

pm.saving().change(s=20)        # correctly says to write 0.2
pm.saving().change("s = 20").table()  # accepts 2,000% saving

pm.jobs().change(u=150)         # correctly raises ValueError
pm.jobs().change("u = 150").table()  # accepts 150% unemployment
```

The negative job-finding probability produces `u* = -11.11` and `search = -10`. Its graph describes unemployment falling to `-11.1 percent` and the search duration falling to `-10 months`, without a domain warning. The textual saving change produces steady-state consumption of `-760`. A negative velocity is also accepted by `pm.money().change(V=-1)`, producing a negative price. A textual `fixed = 2` change can reach an `IndexError` when its result is displayed.

**Learning consequence.** Students are encouraged to experiment and are explicitly taught that `.change(k=64)` and `.change("k = 64")` are equivalent. The current behavior can turn a common percentage-entry mistake into an apparently valid economic lesson.

**Recommended fix.** Apply one model-specific validation path to every newly assigned numeric input, including text assignments and scheduled numeric changes. Respect declared positivity, shares, switches, and bounds. Keep the freedom to change behavioral equations and create unrestricted generic models; validate the declared inputs rather than imposing blanket restrictions on every computed quantity.

**Acceptance check.** Constructors, keyword changes, and text changes should either produce the same valid result or the same actionable error. Include the cases above and valid negative parameters such as a primary surplus, deflation, and a demand shock, so the fix preserves those experiments.

### A02. Python exports lose the selected equilibrium and solver checks

**Evidence.** The exporter initializes every simultaneous solve with `[1, ...]` and immediately uses `.x`. It does not preserve the user's `near` choice or check convergence. See [the generated solver call](https://github.com/quarcs-lab/pymacro101/blob/53ec2fb3232056dd81b504f6b5f7d5510f0cdda8/src/pymacro101/_equations.py#L803).

```python
model = pm.learn.model("""
    A = 2
    s = 0.2
    d = 0.1
    k = ? near 5
    s A k^(1/3) = d k
""")

print(model.k)  # 8
namespace = {}
exec(str(model.python()), namespace)
print(namespace["k"])  # 1.0 in the audit environment
```

The generated Solow steady-state program emitted a runtime warning and left `k = 1`, which does not satisfy the equation: investment is `0.4` and depreciation is `0.1`. A simpler branch-selection example, `x = ? near -5` with `x^2 = 25`, gives `-5` in the library and `+5` in exported Python. These reproductions used SciPy 1.18.1.

**Learning consequence.** A feature advertised as exposing the same calculation can contradict the model that the student just solved, including an economically important nonzero steady state.

**Recommended fix.** Preserve explicit starting guesses or the selected solved branch, check the solver's success and equation residuals, and provide a clear failure instead of returning an unconverged estimate. Explain the SciPy requirement when the exported program needs it.

**Acceptance check.** Execute exported code for the Solow example and both roots of a multiple-solution example. Compare the selected result and residuals with the library.

### A03. Exported programs finish with mixed time periods

**Evidence.** Dynamic exports calculate flows and outputs, then update stocks at the end of each loop iteration. They do not recompute the derived values after the final stock update. See [the generated time loop](https://github.com/quarcs-lab/pymacro101/blob/53ec2fb3232056dd81b504f6b5f7d5510f0cdda8/src/pymacro101/_equations.py#L827).

```python
model = pm.saving(k=1)
namespace = {}
exec(str(model.python(years=5)), namespace)

print(namespace["k"], namespace["y"])
print(model.simulate(years=5).data.iloc[-1])
```

| Value | Exported program | Simulation at year 5 |
| --- | ---: | ---: |
| `k` | 2.5194327413 | 2.5194327413 |
| `y` | 2.6088911119 | 2.7214326151 |

The exported `y` belongs to year 4 while `k` belongs to year 5. The existing [export-equivalence test](https://github.com/quarcs-lab/pymacro101/blob/53ec2fb3232056dd81b504f6b5f7d5510f0cdda8/tests/test_models.py#L136) compares `.python(years=6)` with `.simulate(years=5)` for derived values, so it does not establish equivalence for the same requested horizon.

**Learning consequence.** Students inspecting the final variables see an income that does not correspond to the capital stock beside it. This obscures the stock/flow timing that the lessons are trying to explain.

**Recommended fix.** Define a shared time convention for `.python()` and `.simulate()`. Export a dated path or recompute terminal-period derived values without advancing stocks again. If exposing both dates is intentional, label them explicitly. Increasing the loop length alone would move the stocks too far.

**Acceptance check.** At one identical horizon, compare both stocks and derived values for saving, money, jobs, inflation, and shocks, including year 1 and the end of a temporary shock.

### A04. Teaching-step navigation loses keyboard focus

**Evidence.** The `tell()` renderer removes all children of the navigation container and creates new buttons on every redraw. See [`tell()`](https://github.com/quarcs-lab/pymacro101/blob/53ec2fb3232056dd81b504f6b5f7d5510f0cdda8/src/pymacro101/web/live.js#L630).

Reproduction:

1. Open `pm.saving().change(s=0.3).plot(steps=True)`.
2. Focus **Next** with the keyboard and press Enter.
3. The display advances from `1 of 7` to `2 of 7`, and focus moves to `BODY`.
4. Pressing Enter again does not advance the lesson; the student has to find the button again.

This was reproduced in exported HTML and on the published teaching interface. The same redraw also recreates the step's live-region container, which should be checked with an actual screen reader when fixing the navigation.

**Learning consequence.** A central teaching feature becomes unnecessarily difficult for keyboard and switch users. The normal-looking button and an automated accessibility scan do not reveal this interaction failure.

**Recommended fix.** Keep navigation buttons and the live region stable while updating their contents, or restore focus to the corresponding control after a redraw. Preserve a sensible focus destination when the final **Next** becomes **Again**. This is relevant to [WCAG's focus-order guidance](https://www.w3.org/WAI/WCAG22/Understanding/focus-order.html).

**Acceptance check.** Complete and repeat a sequence with keyboard input alone, including Back, Next, Again, Whole graph, and a parameter change during the sequence.

### A05. Hover exercises need an accessible view of current values

**Evidence.** The entry lesson asks students to point at crossing lines to find the first year when Job A pays more. Other lessons ask them to inspect countries and bars with the pointer. In the inspected graph, the accessibility tree exposed axis labels, series names, controls, and narrative text, but no equivalent series table or keyboard-operated point inspection. The [graph template](https://github.com/quarcs-lab/pymacro101/blob/53ec2fb3232056dd81b504f6b5f7d5510f0cdda8/src/pymacro101/web/page.html#L88) provides no values view; the [Plotly rendering call](https://github.com/quarcs-lab/pymacro101/blob/53ec2fb3232056dd81b504f6b5f7d5510f0cdda8/src/pymacro101/web/live.js#L560) disables the mode bar.

The Python `.table()` feature is useful, but it is a separate calculation. It does not follow the current state of sliders changed inside a graph. The narrative and equations already provide some accessible information; they do not supply every number needed for the hover-based exercises.

**Learning consequence.** Students who cannot inspect plotted points with a pointer lack a comparable route to answering these exercises from the live graph.

**Recommended fix.** Add a keyboard-accessible **View values** control with a semantic HTML table linked to the graph's current parameters, country, year, and comparison. Provide a concise description of the relationship represented by each chart. For curve and scatter exercises, support keyboard selection of points or give the same relevant values in the table. W3C's [non-text-content guidance](https://www.w3.org/WAI/WCAG22/Understanding/non-text-content.html) describes the need for an equivalent purpose and information.

**Acceptance check.** Have a learner complete the crossing-year and country-comparison tasks using only a keyboard and screen reader, including after moving parameters. This audit did not perform a full screen-reader conformance assessment.

### A06. Numeric boxes silently change the intended experiment

**Evidence.** On the published saving graph, entering `20` in the saving-rate box and leaving the field changed it to `0.999`. The graph then explained an increase from `0.2` to `0.999`; it supplied no explanation of the input problem. There was no alert, status message, or invalid-field marker. By comparison, `pm.saving(s=20)` correctly tells the learner to write `0.2`.

The [input handler](https://github.com/quarcs-lab/pymacro101/blob/53ec2fb3232056dd81b504f6b5f7d5510f0cdda8/src/pymacro101/web/live.js#L744) clamps finite numbers and redraws. The [bounds for shares](https://github.com/quarcs-lab/pymacro101/blob/53ec2fb3232056dd81b504f6b5f7d5510f0cdda8/src/pymacro101/_draw.py#L467) set the upper end to `0.999`. Other invalid entries can simply revert without explaining why.

**Learning consequence.** A beginner attempting 20% saving is shown the economics of 99.9% saving. This is particularly relevant because the library uses both percentage inputs and fractional shares across different models.

**Recommended fix.** Reject invalid typed values with the same plain-language explanation used by Python validation, preserve the last valid model state, and identify the affected field. Label units next to the control, for example `share: 0.2 = 20%` versus `percent: 2 = 2%`. If a value is adjusted automatically, state the adjustment and its reason before treating it as the student's experiment. Announce displayed validation feedback accessibly, following [W3C's status-message guidance](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html).

**Acceptance check.** Try `20` for a share, zero for a strictly positive input, an invalid string, a decimal, and a valid negative shock. A student should always be able to tell which value the model accepted and why.

### A07. Conditional rows fade text on editable controls

**Evidence.** The default inflation graph fades `years of x` while the gap is zero. Its row remains editable. The [shared stylesheet](https://github.com/quarcs-lab/pymacro101/blob/53ec2fb3232056dd81b504f6b5f7d5510f0cdda8/src/pymacro101/web/page.html#L56) applies `opacity: 0.4` to the entire row. The browser accessibility scan measured contrast of approximately **2.52:1** for the variable/value text and **1.87:1** for its explanation, at a 15-pixel font size.

**Learning consequence.** The explanatory text is hard to read precisely when a student needs to understand why that control appears inactive. These are editable controls, not disabled controls with a clear disabled state.

**Recommended fix.** Keep text and editable values at normal contrast. Indicate the dependency with a readable explanation such as “Set x first,” rather than fading the whole row. If a control is deliberately disabled, expose that state and its reason. Compare the result with the [WCAG minimum-contrast guidance](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html).

**Acceptance check.** Recheck default and changed states of inflation, shocks, and economy, where controls depend on the presence of a shock. Verify both contrast and the explanation of the dependency.

### A08. Four-panel print exports crop the legend

**Evidence.** Both of these commands generate a file but lose the first legend row:

```python
graph = pm.saving().plot("gifts")
pm.save(graph, "gifts.png")
pm.save(graph, "gifts.svg")
```

Visual inspection of the PNG showed only the second row, containing “movement along a line” and “tools that wear out.” The boat/ideas keys, the baseline key, and “line shift” were missing. In the SVG, first-row annotation groups were positioned at a vertical translation of `-18` with 17-pixel backgrounds, entirely above the image's visible area.

The [print exporter](https://github.com/quarcs-lab/pymacro101/blob/53ec2fb3232056dd81b504f6b5f7d5510f0cdda8/src/pymacro101/_look.py#L68) fixes the four-panel top margin at 62 pixels, while the legend's first row is also shifted up 62 pixels from the top of the plotting area. Its bottom anchor puts the text outside the canvas. The exporter already calculates legend positions but uses them only for the other layout branch.

**Learning consequence.** A teacher following the documented handout workflow loses part of the explanation of the lines and arrows, especially the distinction between a shift and a movement along a line.

**Recommended fix.** Reserve space from the full legend extent for four-panel exports too. Check the resulting canvas at the default print size and at a custom height. Retain the intended omission of the overall figure title.

**Acceptance check.** Inspect rendered PNG/SVG output and require all visible legend entries to lie within the canvas. Include PDF, which is produced through the SVG export path.

### T01. Prediction answers are exposed in the primary teaching environment

**Evidence.** The 20 lessons contain 231 **What happened?** markers. Nineteen lessons contain no `<details>` disclosure at all. In the entry lesson, the question about growth, the slider instruction, and its numerical answer occur in one visible markdown cell. See [the lesson source](https://github.com/quarcs-lab/pymacro101/blob/53ec2fb3232056dd81b504f6b5f7d5510f0cdda8/tools/build_notebook.py#L56). The [teacher guide](https://github.com/quarcs-lab/pymacro101/blob/53ec2fb3232056dd81b504f6b5f7d5510f0cdda8/docs/teachers.qmd#L11) explicitly acknowledges that website answers are closed and Colab answers are open.

**Learning consequence.** This is an intentional design choice, not a broken feature. However, it weakens the stated predict–try–explain sequence in the environment selected for this course. Students can read the answer before committing to a prediction, and the instructor cannot infer understanding merely from successful notebook execution.

**Recommended improvement.** Put explanations behind a reveal control in Colab as well, and provide a short place to record a prediction before the experiment. Add one brief transfer question per lesson, such as predicting a different parameter change and explaining the mechanism. Keep answers and a small set of expected reasoning points available to instructors. Edit `tools/build_notebook.py` and regenerate notebooks, as the project's existing workflow requires.

The guided gifts story is a useful pattern already present in the library: the student chooses a prediction, sees linked mechanisms, and receives a conclusion that refers to their choice. This workflow was verified through year 40.

## Teaching and economic assessment

The library's strongest teaching feature is its connection between representations. A student can move a graph, see equations with values, inspect a table, and write a model in mathematical notation. Preserving the original economy in comparisons also makes a change easier to explain.

The curriculum contains the principal topics promised by the README:

| Area | Models | Teaching assessment |
| --- | --- | --- |
| Measurement | `accounts` | Distinguishes accounting identities from behavioral models, imports from domestic production, and nominal from real GDP; discusses base-year choices |
| Long-run growth | `production`, `growth`, `saving`, `ideas` | Covers diminishing returns, compounding, conditional convergence, consumption versus saving, and the level/growth distinction |
| Employment | `labor`, `jobs` | Separates wage adjustment from unemployment flows; explains why a low unemployment rate need not mean good work |
| Money and prices | `money`, `loan`, `budget` | Distinguishes nominal and real quantities; acknowledges velocity changes and the approximate Fisher equation |
| Fluctuations and stabilization | `cycle`, `spending`, `policy`, `inflation`, `shocks` | Connects output gaps, multipliers, rates, expectations, supply shocks, policy tradeoffs, and the lower bound; discusses uncertainty in estimated gaps |
| Government | `debt` | Explains interest versus growth, primary balances, feedback from lenders, and distribution across generations; discloses the simplified debt equation |
| International links | `trade`, `balance`, `currency` | Explains comparative advantage, winners and losers, saving/investment balances, exchange-rate conventions, and the trilemma |
| Integration | `economy` | Joins short-run shocks to the long-run path, compares policy choices, and ends with a six-part project |

Several choices deserve preservation during fixes:

- Lessons repeatedly separate a model's prediction from proof of causation in country data.
- The production decomposition is described as accounting rather than an identified causal explanation.
- The labor lesson qualifies the minimum-wage prediction with empirical limitations.
- The money and exchange-rate lessons distinguish short-run observations from long-run relationships.
- The debt lesson explains the approximation relative to exact discrete arithmetic.
- The final lesson asks what the model omits and distinguishes policy preferences from disagreement about mechanisms.
- Ratio scales, percentage points, shared symbols, and model-specific assumptions receive explanation in the lessons rather than appearing only in API documentation.

For beginners, the immediate priority is to make mistakes educational: consistent validation, visible units, and understandable feedback. Adding more models would contribute less to the stated goal than making the existing prediction and graph-reading activities dependable for all students.

A small instructor-led pilot would provide evidence that execution tests cannot: whether students can distinguish a movement along a curve from a shift, a level change from sustained growth, and an accounting identity from a causal mechanism. The repository's exercises support these objectives, but this audit did not measure learning gains with students.

## Code, tests, documentation, and packaging

The shared equation representation and the substantial Python/JavaScript comparison tests are valuable. They help keep sliders, printed figures, and simulations aligned. The distribution includes its JavaScript, HTML template, datasets, and data notes, and it worked when installed independently of the checkout. The lower-bound dependency check also passed.

The main verification gap is the difference between mathematical/browser-language tests and actual browser use. The existing suite exercises JavaScript recipes and a test DOM, but the reproduced focus loss still passes. Add a small real-browser check for a student completing steps, entering an invalid percentage, playing/resetting a graph, and choosing a country. Add the export and input-equivalence cases described in A01–A03, and inspect export geometry as well as file signatures for A08. These checks target failures observed in this audit rather than duplicating the implementation.

The documentation and generated lessons are largely consistent, and their version-pinning workflow is explicit. One reproducibility improvement remains: pinning the library commit does not pin its transitive dependencies, whose versions can change on a later Colab installation. Both tested dependency configurations passed; **no dependency-induced numerical regression was demonstrated**. If exact course editions are important, publish tested dependency constraints and retain a periodic fresh-Colab installation check.

The data notes document series, units, missing observations, rounding, transformations, and sources in useful detail. The public central-bank data were accessed during notebook execution rather than relying only on the synthetic data used by the test suite. A stronger future provenance record would retain machine-readable retrieval and transformation information for all snapshots, especially the World Bank values described as read page by page.

## Recommended order of work

1. **Correct the misleading-result paths:** unify numeric validation, preserve equilibrium selection in Python exports, and define consistent export timing.
2. **Improve the student interaction:** explain invalid numeric entries and units, retain keyboard focus, provide live accessible values, and restore readable conditional controls. Correct the cropped legend for teaching handouts.
3. **Strengthen the Colab teaching loop:** conceal answers until needed, capture predictions, and add a small number of transfer checks with instructor guidance.
4. **Protect these behaviors:** add focused regression coverage and periodic installation checks for the actual student workflow.

## Limits and reproducibility

The test commands used for the existing checkout were:

```bash
.venv/bin/python -m pytest -q -p no:cacheprovider \
  --basetemp=/private/tmp/pymacro101-audit-pytest
.venv/bin/ruff check --no-cache
```

Builds, temporary environments, notebook execution copies, reproduction scripts, browser-scan results, and exported graph samples were kept under `/private/tmp/pymacro101-audit`. The baseline suite's one skip concerned optional print export. After installing the print dependencies in the temporary environment, separate production and gifts graph exports generated files in all four advertised formats; PDF and PNG file signatures were also checked. Visual and SVG inspection then identified A08. Table HTML and LaTeX exports succeeded.

Only the entry lesson was run end to end in actual Colab; all 73 notebooks were run in local Jupyter kernels. Browser checks used Chrome. Mobile-width checks covered sampled standalone graphs, not every Colab page or mobile browser. Accessibility results combine source inspection, browser accessibility trees, keyboard interaction, and automated scanning; they are not a formal conformance certification. Country-data transformations and explanatory claims were reviewed, but every source observation was not re-downloaded and reconciled with its original database. A complete Quarto website rebuild and every possible country/parameter combination were outside the executed checks.

At the conclusion of the original audit, the repository's Python, JavaScript, notebooks, tests, dependencies, and configuration were unchanged. The implementation follow-up below records the subsequently authorized changes.

## Implementation follow-up

**Date:** 28 December 2026. **Initial validation:** all nine findings were addressed in the working tree based on `53ec2fb3232056dd81b504f6b5f7d5510f0cdda8`, before publication. The checks in this section describe that initial validation; publication details follow below.

### Changes and regression evidence

| Finding | Implemented change | Regression evidence |
| --- | --- | --- |
| A01 | Constructors, text assignments, keyword changes, sweeps, and scheduled values use the same numeric rules, including positivity and integer requirements. Government savings remain valid negative net debt. Equation-check trials respect integer horizons so that checks still detect incorrect equations. | [Input validation tests](tests/test_validation.py), existing debt/economics tests, and inflation equation checks. Invalid finding rates, shares, unemployment, money velocity, and switches are rejected consistently; legitimate negative shocks, primary surpluses, and net debt remain usable. |
| A02 | Exported simultaneous solvers start at the equilibrium selected by the model and check success, finite values, and equation residuals. The Levenberg–Marquardt method avoids false failure flags encountered with the previous solver on simple converged systems. | [Python export tests](tests/test_python_export.py): both roots of `x² = 25`, the nonzero Solow equilibrium `k = 8`, and failed, inaccurate, or nonfinite solver results. Selected-root behavior also passed in Colab. |
| A03 | Generated dynamic programs evaluate periods 0 through T and advance stocks only before T. Final stocks and outputs now match `simulate()` at the same date; monthly programs use their own clock. | Export/simulation comparisons for saving, money, jobs, inflation, and shocks at three horizons; explicit next-stock and monthly examples. Colab confirmed the saving example at year 5. |
| A04 | Step navigation keeps stable buttons and a live explanation region. Guided-story transitions restore focus to the relevant next control. | [Real-browser tests](tests/test_browser.py) cover repeated Enter presses, Again, Whole graph, and guided navigation. In actual Colab, consecutive Enter presses advanced the saving story from steps 1 to 2 to 3 while focus stayed on Next. |
| A05 | **View values** provides a semantic table of the graph's resolved visible points, with series selection and keyboard pagination. It follows parameter changes, country selection, comparisons, years, and teaching steps. Hidden panels and future game shocks remain hidden. Axis descriptions and original hover details accompany the values. | Browser tests cover growth curves and their before/after comparison, country selection, guided panels, year 40, and game secrecy. The live table was opened and updated in Colab. |
| A06 | Typed invalid values remain visible with an explanation, `aria-invalid`, and an associated live message. They preserve the last valid experiment. Valid corrections, sliders, and reset clear the error. Invalid game decisions cannot advance a year. | Browser tests cover shares entered as whole percentages, negative finding rates, zero velocity, fractional durations, and out-of-range game decisions. In Colab, `s = 20` was rejected without clamping, and correcting it to `0.4` cleared the error. |
| A07 | Editable conditional rows retain full contrast and explain which other input activates them. | Browser checks for inflation, shocks, and economy verify dependency messages, unchanged row opacity, and at least 4.5:1 contrast for explanatory and input text against the white background. The message clears when its triggering shock becomes nonzero. |
| A08 | Four-panel print margins include the highest legend row. | [Export tests](tests/test_export_layout.py) check the rendered bounding boxes of all six legend entries inside the SVG canvas at default and custom heights. PNG and PDF exports also succeeded; visual inspection confirmed both legend rows. |
| T01 | All 231 explanations are closed disclosures in the generated lessons. There are 224 prediction/reason spaces and 20 transfer questions with closed instructor discussion notes. Notebook and website generation share the answer-boundary logic. | [Lesson tests](tests/test_lessons.py) ensure questions remain outside closed answers and disclosures balance. All 20 generated notebooks match their source. Actual Colab rendered two closed answer boxes with the intervening prediction and reason spaces visible. |

The main implementation is in [model validation](src/pymacro101/_model.py), [Python generation](src/pymacro101/_equations.py), [browser controls](src/pymacro101/web/live.js), [page styles](src/pymacro101/web/page.html), and [lesson preparation](tools/lesson_text.py). Browser regression checks now have their own CI job and optional dependency group. The teacher guide, graph guide, README, and version 0.25.1 changelog describe the changes.

### Final verification

| Check | Result |
| --- | --- |
| Full Python/Node suite | **3,278 passed, 2 skipped** in 570.59 seconds on Python 3.14.4. The optional browser and print checks were exercised separately below. |
| Real browser workflows | The nine-case browser run passed. The conditional-control test was then expanded to inflation, shocks, and economy; all three expanded cases passed. Together these cover the current 11 browser cases. |
| Print regression tests | **5 passed**, including actual SVG rendering at default and custom heights. SVG, PNG, and PDF files were generated successfully. |
| Final wheel in fresh Jupyter kernels | **73 notebooks passed: 20 lessons and 53 reference notebooks, 931 code cells, 627 HTML outputs**, using Python 3.12.12. Installation magic was replaced only in execution copies after installing the final wheel. |
| Actual Google Colab runtime | **20 lessons passed, 364 code cells**, with the exact working-tree source updates. Python 3.13.18, NumPy 2.4.6, pandas 2.2.3, Plotly 5.24.1, Great Tables 1.3.0, and SciPy 1.16.3. |
| Actual Colab interactions | Closed lesson answers; keyboard steps with retained focus; invalid share input and correction; semantic live values; time playback; stop and reset. Equilibrium selection and terminal-year export assertions also passed. |
| Declared dependency minimums | All 20 default model graphs and tables passed with Python 3.11.11, NumPy 1.26.0, pandas 2.1.0, Plotly 5.24.0, and Great Tables 1.0.0. |
| Distribution build | Wheel and source distribution built. All 62 packaged source/data files matched the working tree byte for byte. The source distribution includes the new regression tests. |
| Documentation | Site generation and Quarto rendering passed. The site checker verified 460 files, 12,792 internal links, and 525 live graph embeds. Reference notebook generation checks passed for all 53 notebooks. |
| Static checks | Ruff and `git diff --check` passed. |

For the Colab run, the normal pinned Git installation was used first. Eight source files were then updated in a temporary runtime through a notebook code cell; SHA-256 checks verified both each original file and its replacement against the local source. This avoided the browser extension's unavailable file-upload permission. The verifier executed every lesson code cell, omitted the pinned reinstallation line, and generated each available HTML representation. Those code cells were compared programmatically with the updated local lessons and were identical. Representative interactive outputs and lesson disclosures were checked separately in Colab's actual interface. This is broader runtime execution, not a claim that every possible interaction in every lesson received a manual visual review.

Development logs, the local verification notebook, notebook results, and export samples are under `/private/tmp/pymacro101-fixes`; test logs are `/private/tmp/pymacro101-fix-*.log`. These are temporary evidence files, not added project dependencies.

### Published Colab version

All 73 notebooks now pin the published library commit [`b86158a282b7779b86a6d68193a1cadbc3b75bee`](https://github.com/quarcs-lab/pymacro101/commit/b86158a282b7779b86a6d68193a1cadbc3b75bee), version `0.25.1`. This replaces the previous `0.25.0` pin. The README and both installation guides name the same commit. The 20 lesson notebooks and 53 reference notebooks were regenerated through their source scripts and executed successfully; 287 edition, lesson, documentation, and reference checks passed. A fresh installation from this GitHub commit confirmed both the runtime version and package metadata as `0.25.1` and verified its recorded VCS commit.

This follows the existing [release and repinning process](README.md#move-the-notebooks-to-a-new-version): publish the library first, then update the notebooks to that immutable commit. The public notebook workflow was verified after publishing the pin update, as recorded below.

### Published release verification

**Date:** 28 December 2026. [GitHub release v0.25.1](https://github.com/quarcs-lab/pymacro101/releases/tag/v0.25.1) is published. Its annotated tag points to the complete notebook update, [`cd8b1635b80131d61a443d362d1c37dfa18f747a`](https://github.com/quarcs-lab/pymacro101/commit/cd8b1635b80131d61a443d362d1c37dfa18f747a). The notebooks install the preceding library commit `b86158a282b7779b86a6d68193a1cadbc3b75bee`; both commits have identical library source and version 0.25.1.

| Published check | Result |
| --- | --- |
| Original entry notebook installation | The public [Start here notebook](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/start-here.ipynb) completed its original 13 code cells in an actual Colab CPU runtime. Both final income ratios were **3.2430**. Runtime and distribution metadata reported 0.25.1; installation metadata recorded the exact pinned Git commit. |
| All public notebooks in Colab | **73 passed: 20 lessons and 53 reference notebooks, 931 code cells, 634 generated HTML representations, no failures.** Notebook files were fetched at the published notebook commit above and every installation pin was checked. |
| Published interactive workflows | The entry graph responded to the growth input and reset. The public [Boats or ideas notebook](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/boats-or-ideas.ipynb) completed all four original code cells. Keyboard choices advanced through its four graphs with focus retained. At year 40, consumption was 3.5 with boats and 8.9 with ideas. Live values followed the parameters and year. An invalid saving rate of 20 remained visible and was rejected; correction to 0.3 cleared `aria-invalid`. Reset restored year 0. Lesson answers began closed and could be opened with the keyboard. |
| Export assertions in Colab | Exported Python preserved each selected equilibrium, −5 and 5. The saving export matched the simulation at year 5. |
| GitHub checks on the notebook commit | [Tests](https://github.com/quarcs-lab/pymacro101/actions/runs/52234180959) passed on Python 3.11, 3.12, and 3.13, and all 11 real-browser cases passed. [Website](https://github.com/quarcs-lab/pymacro101/actions/runs/52234181037) passed, including reference-notebook execution and site generation. |
| Release assets | Wheel and source distribution passed `twine check`; all 62 packaged source/data files matched the release checkout. GitHub's uploaded-asset SHA-256 digests matched the local distributions and the verification summary. The release includes [checksums](https://github.com/quarcs-lab/pymacro101/releases/download/v0.25.1/SHA256SUMS) and a [Colab verification summary](https://github.com/quarcs-lab/pymacro101/releases/download/v0.25.1/published-colab-verification.json). |

The published Colab run used Python 3.13.18, NumPy 2.4.6, pandas 2.2.3, Plotly 5.24.1, Great Tables 1.3.0, and SciPy 1.16.3. After the entry notebook's original installation cell ran, the verifier executed each notebook's code cells in its own namespace in that runtime. It checked each identical installation pin before omitting the repeated `%pip` line, then generated each available HTML representation. The entry and guided gifts notebooks were also run through their normal Colab interface. Temporary verification cells were removed afterward. No source replacement was needed for this published-version check.

The first library-commit [CI run](https://github.com/quarcs-lab/pymacro101/actions/runs/52233755131) encountered one Python 3.13 trace-visibility comparison failure in `test_the_browser_draws_the_same_picture`. The later complete matrix above passed with identical library source. The cause of this transient difference was not established; retain the failed run as evidence if it recurs.

These results establish execution and sampled interactive behavior in Colab. They do not constitute a manual review of every interaction or evidence of student learning gains. Release tags build GitHub artifacts; PyPI publication remains a separate manual workflow action.
