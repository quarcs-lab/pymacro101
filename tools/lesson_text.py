"""Keep prediction prompts visible and explanations closed in both Colab and the website."""

import re

# These paragraphs introduce the next experiment and must stay outside the preceding answer.
LEADS = re.compile(
    r"^(And )?[Hh]ere (is|are) |^Now (see|put|the trouble|look at one|all countries|imagine)\b|^Here you can|^You can write both|^Is there a way out|^Today, the three groups|^On a second|^At last|^And a surprise|"
    r"[Tt]he next (graph|cell)|the next graph is"
)
LAST = re.compile(r"^(The graph of your|Every table|Test it|The library agrees|The same way of|The same change|You can also)")
OPEN = '<details class="pm-answer"><summary>What happened?</summary>'


def answer_boxes(text: str, code_follows: bool, record: bool = False) -> str:
    parts = text.split("\n\n")
    out = []
    inside = False
    for i, part in enumerate(parts):
        if part.startswith("**What happened?**"):
            if inside:
                out.append("</details>")
            out.append(OPEN)
            part, inside = part.removeprefix("**What happened?**").strip(), True
        elif inside:
            last = i == len(parts) - 1 and code_follows
            if part.startswith(("**", "#")) or LEADS.search(part) or (last and (LAST.match(part) or part.endswith(":"))):
                out.append("</details>")
                inside = False
        out.append(part)
        if record and not inside and part.startswith("**Predict"):
            out.append("> **My prediction:** …  \n> **My reason:** …")
    if inside:
        out.append("</details>")
    return "\n\n".join(out)


# A transfer question changes a condition, rather than asking students to repeat an answer they just read.
# Instructor notes name the assumptions that make the expected reasoning valid.
TRANSFER = {
    "start-here": (
        "Two incomes grow at the same percentage rate, but one starts twice as high. What happens to their ratio and to their gap in dollars? Explain before drawing a graph.",
        "The ratio stays two. With positive growth, the dollar gap grows because the same percentage of a larger income is more dollars. Distinguish a relative gap from an absolute gap.",
    ),
    "count-an-economy": (
        "A shop sells an imported phone to a household. Explain where the purchase appears in consumption and imports, and why the whole price is not extra domestic production.",
        "Consumption includes the purchase and imports subtract its foreign-produced content. Domestic distribution services can add domestic value. Check that students use the expenditure identity without counting the imported phone as domestic production.",
    ),
    "try-the-production-model": (
        "Two islands have equal tools per worker. Must they have equal output per worker? Name a condition that your answer needs.",
        "Equal tools imply equal output only if productivity and the production relationship are also equal. Ask students to separate a movement along a production curve from a change in the curve.",
    ),
    "try-the-model-of-saving": (
        "An island permanently saves more of its income. Does this model predict faster growth forever, or a higher resting income? What happens to consumption at first?",
        "With fixed productivity, higher saving raises the steady-state level, with faster growth during transition. At the initial capital stock, a larger saving share lowers consumption. Compare short-run consumption with its eventual level; do not promise that every increase improves long-run consumption.",
    ),
    "try-the-model-of-ideas": (
        "Why might sharing an idea affect growth differently from sharing one boat? State which assumption of the ideas model your explanation uses.",
        "A boat cannot provide its full service to two users at once; an idea can be used by many people. In this model new ideas raise productivity. Ask which equations and population assumptions allow sustained growth; nonrivalry alone is not a complete growth theory.",
    ),
    "boats-or-ideas": (
        "Both gifts raise income equally on the first day. Why can their effects on consumption differ forty years later?",
        "An extra stock of boats wears out and the island moves back toward its old rest, while a persistent productivity improvement changes its resting level. Students should trace output, saving, wear, capital, and consumption, while holding the saving rate and depreciation rule fixed.",
    ),
    "try-the-model-of-jobs": (
        "The job-finding rate improves while the separation rate stays fixed. Predict both the resting unemployment rate and the direction of movement from the old rest.",
        "Resting unemployment falls: separations equal finding at a lower unemployment stock. Starting at the old rest, finding initially exceeds new job losses. A low unemployment rate still allows flows in both directions.",
    ),
    "try-the-model-of-money": (
        "Money doubles while velocity halves and real output stays fixed. What does the quantity equation imply for the price level? What assumption would make a different answer possible?",
        "MV is unchanged, so P is unchanged if real output is fixed. This is a conditional implication of MV = PY; explain that the identity itself does not establish which variable causes another to move.",
    ),
    "good-and-bad-years": (
        "Can output grow this year while remaining below its normal path? Explain how you would identify both statements on a graph.",
        "Yes. Growth compares output with the previous year; the output gap compares it with potential output in the same year. A recovering economy can grow while its gap is still negative.",
    ),
    "interest-rates-and-spending": (
        "Families plan less spending. Under this model's assumptions, how can that affect firms' sales and other families' income? Name a reason the chain would be weaker.",
        "Lower autonomous demand reduces output and income, which reduces induced consumption. A smaller propensity to spend, more leakage, or a policy response can weaken the chain. Apply only the channels included in the chosen equations.",
    ),
    "run-the-central-bank": (
        "Prices are rising faster than the bank's target. Explain why a higher interest rate can reduce demand, and identify one cost of this response.",
        "In the model a higher real borrowing rate lowers interest-sensitive spending and the output gap. Lower output and employment are costs of disinflation. Distinguish an announced nominal rate from a real rate when expected inflation changes.",
    ),
    "when-prices-speed-up": (
        "The output gap returns to zero. Must inflation return immediately to the bank's target? Explain the role of expected or past inflation.",
        "Not necessarily. With backward-looking inflation, zero slack stops an additional change in inflation after shocks end; it need not restore the target. The answer changes if expectations are anchored at the target, so ask students to state the inflation equation.",
    ),
    "when-a-shock-hits": (
        "Why can a demand shock and a cost shock require different policy responses even if both lower output?",
        "A negative demand shock lowers the output gap and inflation in these equations; an adverse cost shock raises inflation while lowering output under an inflation-responsive bank. Stabilizing both goals is harder for the cost shock. Keep expectations and the policy rule explicit.",
    ),
    "can-a-government-borrow-forever": (
        "A government pays down some debt, but its debt-to-output ratio rises. How could this happen? Which two quantities must you compare?",
        "Compare nominal debt with nominal output. A denominator that falls proportionally more can raise the ratio despite repayment. For the model's debt dynamics, distinguish the primary balance from interest payments and compare the interest and output growth rates.",
    ),
    "what-can-an-island-sell": (
        "An island becomes better at both goods by the same factor. Does that alone change its comparative advantage? Explain using an opportunity cost.",
        "The factor cancels in the ratio of productivities, so its opportunity cost is unchanged. Absolute productivity can rise without changing comparative advantage. The trading partner's opportunity costs and the terms of trade still matter.",
    ),
    "what-is-a-coin-worth": (
        "A currency loses value in terms of foreign money. Must the country's goods become cheaper relative to foreign goods? What else must you know?",
        "You also need home and foreign price levels. Nominal depreciation need not imply real depreciation if home prices rise enough. State the direction in which the notebook quotes the exchange rate before comparing numbers.",
    ),
    "run-the-whole-economy": (
        "A temporary adverse shock ends. Why might output recover while inflation, employment, or debt still differ from their starting values?",
        "The model has stocks and adjustment over time: expectations, capital, debt, and job flows need not return at the same speed. Ask students to trace one channel through the actual equations and to distinguish the normal path from the observed level.",
    ),
    "move-an-economy": (
        "Choose a new parameter change. Which curve moves first, and which variable then moves along the other curve? Explain before revealing the steps.",
        "Use the equations to identify the direct effect while holding the other variable fixed. Then explain the new intersection and any subsequent time adjustment. A change in both equations can move both curves; avoid treating every change as movement along one curve.",
    ),
    "money-trade-and-the-world": (
        "Domestic saving falls while investment stays fixed. What must happen to net exports in the accounting identity? Does this identify the cause of a real country's trade balance?",
        "NX = S − I implies lower net exports under those stated conditions. The identity alone establishes no causal direction; saving, investment, exchange rates, and income may adjust together in a real economy.",
    ),
    "models-and-real-countries": (
        "Two variables move together across countries. What additional evidence would you want before claiming that changing one would change the other?",
        "Ask about reverse causation, omitted factors, measurement, and a comparison that isolates a change. A model supplies a possible mechanism and conditional prediction; a scatter plot alone does not identify a causal effect.",
    ),
}


def prepare(rows: list, name: str) -> list:
    made = [answer_boxes(c, i + 1 < len(rows) and not isinstance(rows[i + 1], str), record=True) if isinstance(c, str) else c for i, c in enumerate(rows)]
    question, note = TRANSFER[name]
    made.append(
        "## Explain a new case\n\n" + question + "\n\n> **My explanation:** …\n\n"
        '<details class="pm-instructor"><summary>Instructor discussion notes</summary>\n\n' + note + "\n\n</details>"
    )
    return made
