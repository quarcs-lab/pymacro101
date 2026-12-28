"""Student workflows in a real browser, with Plotly bundled locally for repeatable tests.

Run: uv sync --group browser; uv run playwright install chromium; uv run pytest tests/test_browser.py
"""

import html
import os
import re

import pytest
from plotly.offline import get_plotlyjs

import pymacro101 as pm

pw = pytest.importorskip("playwright.sync_api", reason="install the browser dependency group to run browser tests")


@pytest.fixture(scope="module")
def browser():
    with pw.sync_playwright() as playwright:
        options = {"executable_path": os.environ["BROWSER_EXECUTABLE"]} if os.environ.get("BROWSER_EXECUTABLE") else {}
        browser = playwright.chromium.launch(**options)
        yield browser
        browser.close()


@pytest.fixture
def opened(browser):
    pages = []

    def load(graph, width=800):
        page = browser.new_page(viewport={"width": width, "height": 1100})
        page.set_default_timeout(7000)
        pages.append(page)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        content = graph.page().replace("<head>", "<head><script>" + get_plotlyjs() + "</script>", 1)
        page.set_content('<iframe title="Lesson graph" style="width:100%;height:1000px" srcdoc="' + html.escape(content, quote=True) + '"></iframe>')
        graph_frame = page.frame_locator('iframe[title="Lesson graph"]')
        if graph._picture.guide:
            pw.expect(graph_frame.locator("#cards button").first).to_be_visible()
        else:
            pw.expect(graph_frame.locator("#chart .main-svg").first).to_be_visible()
        return graph_frame, errors

    yield load
    for page in pages:
        page.close()


def test_keyboard_advances_every_step_without_losing_focus(opened):
    graph, errors = opened(pm.production().change(A=3).plot(steps=True))
    next_ = graph.locator('#tell button[data-focus="tell-next"]')
    next_.focus()
    for _ in range(12):
        pw.expect(next_).to_be_focused()
        if next_.inner_text() == "Again":
            break
        next_.press("Enter")
    else:
        pytest.fail("the story did not reach its last step")
    next_.press("Enter")
    pw.expect(next_).to_be_focused()
    pw.expect(graph.locator("#tell .nav span")).to_have_text("1 of " + str(len(pm.production().change(A=3).plot().steps)))
    graph.get_by_role("button", name="Whole graph", exact=True).press("Enter")
    pw.expect(graph.get_by_role("button", name="Step by step", exact=True)).to_be_focused()
    assert not errors


@pytest.mark.parametrize("make, letter, bad, good", [
    (pm.saving, "s", "20", "0.3"),
    (pm.jobs, "f", "-0.1", "0.2"),
    (pm.money, "V", "0", "5"),
    (pm.shocks, "years of a", "2.5", "3"),
])
def test_invalid_numbers_are_explained_and_do_not_change_the_experiment(opened, make, letter, bad, good):
    graph, errors = opened(make().plot())
    row = graph.locator(".row").filter(has=graph.locator('[id="s-' + letter + '"]'))
    box = row.locator('input[type="text"]')
    story = graph.locator("#story").inner_text()
    box.fill(bad)
    box.press("Tab")
    pw.expect(box).to_have_attribute("aria-invalid", "true")
    pw.expect(row.locator(".error")).to_be_visible()
    pw.expect(box).to_have_value(bad)
    pw.expect(graph.locator("#story")).to_have_text(story)
    box.fill(good)
    box.press("Tab")
    pw.expect(box).to_have_attribute("aria-invalid", "false")
    pw.expect(row.locator(".error")).to_be_hidden()
    graph.get_by_role("button", name="Back to the start", exact=True).click()
    pw.expect(graph.locator("#story")).to_have_text(story)
    assert not errors


def all_values(graph):
    rows = []
    previous = graph.get_by_role("button", name="Previous values", exact=True)
    while not previous.is_disabled():
        previous.click()
    while True:
        rows.extend(graph.locator("#values tbody tr").all_text_contents())
        button = graph.get_by_role("button", name="Next values", exact=True)
        if button.is_disabled():
            return rows
        button.click()


def test_values_follow_sliders_and_reset(opened):
    graph, errors = opened(pm.growth(1, 3).plot(), width=390)
    graph.get_by_text("View values", exact=True).press("Enter")
    pw.expect(graph.locator("#values table")).to_be_visible()
    assert any("589.16" in r for r in all_values(graph))
    story = graph.locator("#story").inner_text()
    box = graph.locator('#s-second').locator('..').locator('input[type="text"]')
    box.fill("2")
    box.press("Tab")
    pw.expect(graph.locator("#story")).not_to_have_text(story)
    changed = all_values(graph)
    assert any("328.1" in r for r in changed)
    assert any("589.16" in r for r in changed)  # the graph keeps the comparison before the change
    graph.get_by_role("button", name="Back to the start", exact=True).click()
    assert any("589.16" in r for r in all_values(graph))
    assert not errors


def test_values_follow_country_and_year_and_guides_keep_hidden_panels_closed(opened):
    world, errors = opened(pm.growth().plot("world"))
    world.get_by_text("View values", exact=True).press("Enter")
    before = all_values(world)
    world.get_by_label("Find a country", exact=True).select_option(label="Japan")
    after = all_values(world)
    assert before != after and any("Japan" in r for r in after)
    assert not errors
    gifts, errors = opened(pm.saving().plot("gifts", guide=True))
    pw.expect(gifts.locator("#values")).to_be_hidden()
    gifts.locator("#cards button").first.click()
    pw.expect(gifts.get_by_role("button", name="Show graph 2", exact=True)).to_be_focused()
    gifts.get_by_text("View values", exact=True).press("Enter")
    initial = all_values(gifts)
    assert not any("Consumption" in r for r in initial)
    gifts.get_by_role("button", name="Show graph 2", exact=True).focus()
    for n in (2, 3, 4):
        button = gifts.get_by_role("button", name=f"Show graph {n}", exact=True)
        pw.expect(button).to_be_focused()
        button.press("Enter")
    clock = gifts.get_by_role("slider", name="year", exact=True)
    clock.press("End")
    pw.expect(gifts.locator("#values caption")).to_contain_text("year 40")
    assert all_values(gifts) != initial
    assert not errors


def test_game_rejects_invalid_decisions_and_values_do_not_reveal_future_shocks(opened):
    graph, errors = opened(pm.economy(surprises=7).plot("game"))
    box = graph.locator('.row.game input[type="text"]')
    before = graph.locator("#story").inner_text()
    box.fill("100")
    box.press("Enter")
    pw.expect(box).to_have_attribute("aria-invalid", "true")
    pw.expect(graph.locator("#story")).to_have_text(before)
    box.fill("2")
    box.press("Enter")
    pw.expect(graph.locator("#story")).to_contain_text("Year 1:")
    graph.get_by_text("View values", exact=True).press("Enter")
    assert not any("Year: 2" in r for r in all_values(graph) if "surprise alone" in r)
    graph.get_by_role("button", name="Play again", exact=True).click()
    pw.expect(graph.locator("#story")).to_have_text(before)
    assert not errors


@pytest.mark.parametrize("make, letter, needs", [
    (pm.inflation, "years of x", "x"),
    (pm.shocks, "years of a", "a"),
    (pm.economy, "years of a", "a"),
])
def test_conditional_controls_explain_the_dependency_without_fading(opened, make, letter, needs):
    graph, errors = opened(make().plot())
    row = graph.locator(".row").filter(has=graph.locator('[id="s-' + letter + '"]'))
    pw.expect(row.locator(".hint")).to_contain_text("Set " + needs + " first")
    assert row.evaluate("e => getComputedStyle(e).opacity") == "1"
    for color in row.evaluate("e => [getComputedStyle(e.querySelector('label span')).color, getComputedStyle(e.querySelector('input[type=text]')).color]"):
        rgb = [int(c) / 255 for c in re.findall(r"\d+", color)[:3]]
        linear = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in rgb]
        assert 1.05 / (sum(v * w for v, w in zip(linear, (0.2126, 0.7152, 0.0722), strict=True)) + 0.05) >= 4.5
    box = row.locator('input[type="text"]')
    box.fill("3")
    box.press("Tab")
    pw.expect(box).to_have_value("3")
    trigger = graph.locator('[id="s-' + needs + '"]').locator('..').locator('input[type="text"]')
    trigger.fill("-2")
    trigger.press("Tab")
    pw.expect(row.locator(".hint")).not_to_contain_text("Set " + needs + " first")
    assert row.evaluate("e => getComputedStyle(e).opacity") == "1"
    assert not errors
