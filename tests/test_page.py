"""The buttons of the page. "Back to the start" brings back the picture that the graph opened with."""

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest
from test_live import GRAPHS, page_of

import pymacro101 as pm

pytestmark = pytest.mark.skipif(shutil.which("node") is None, reason="needs Node, the browser's language")


def pressed(*jobs) -> list[list[dict]]:
    """Every job is a graph and the steps of a student. The answer is what stands on the page after each step."""
    text = json.dumps([{"page": page_of(graph), "steps": steps} for graph, steps in jobs])
    done = subprocess.run(["node", Path(__file__).with_name("page.js")], input=text, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def a_visit(page: dict) -> list[list]:
    """Move every slider, the year, the country, and the scale of one page, and then go back."""
    steps = []
    for c in page["sliders"]:
        steps.append([c["letter"], 1 if c.get("switch") else len(c["values"]) // 3])
    if page.get("places"):
        steps.append(["place", "1"])
    if page.get("clock"):
        steps.append(["year", page["clock"]["last"] // 2 + 1])
    if page.get("ratio"):
        steps.append(["ratio", None])
    return [*steps, ["back", None]]


def test_the_button_brings_back_the_first_picture_of_every_graph():
    names = [n for n, g in GRAPHS.items() if not page_of(g).get("game") and len(a_visit(page_of(g))) > 1]
    assert len(names) > 250
    for name, seen in zip(names, pressed(*((GRAPHS[n], a_visit(page_of(GRAPHS[n]))) for n in names)), strict=True):
        assert seen[0]["disabled"], f"{name}: the button sleeps, because nothing moved"
        assert any(step["picture"] != seen[0]["picture"] for step in seen[1:-1]), f"{name}: the visit changes something"
        assert seen[-1]["picture"] == seen[0]["picture"], f"{name}: the first picture is back"
        assert seen[-1]["equations"] == seen[0]["equations"], f"{name}: and its equations"
        assert seen[-1]["disabled"], f"{name}: and the button sleeps again"


def test_a_graph_that_opens_with_a_shock_does_not_become_flat():
    saving = pm.saving().change(s=0.8).plot("gifts")
    (first, moved, _, back), (opened, *_, again) = pressed(
        (saving, [["s", 2], ["year", 40], ["back", None]]),
        (pm.shocks(a=-3).plot("path"), [["a", 0], ["back", None]]),
    )
    assert moved["picture"] != first["picture"] == back["picture"] and not moved["disabled"]
    lines = [t["y"] for t in again["picture"]["data"] if len(t.get("y") or []) > 5]
    assert any(max(y) - min(y) > 1 for y in lines) and again["picture"] == opened["picture"]


@pytest.mark.parametrize("years", [3, 500])
def test_the_button_stops_the_years_that_play(years):
    steps = [["play", None], ["wait", years], ["back", None], ["wait", 5]]
    first, _, late, back, after = pressed((pm.saving().change(s=0.8).plot("gifts"), steps))[0]
    assert late["picture"] != first["picture"], "the years pass"
    assert back["picture"] == after["picture"] == first["picture"], "and no year passes after the button"


def test_the_game_begins_again_after_a_decision():
    game = next(g for g in GRAPHS.values() if page_of(g).get("game"))
    first, decided, again = pressed((game, [["decide", None], ["back", None]]))[0]
    assert first["disabled"] and not decided["disabled"] and decided["picture"] != first["picture"]
    assert again == first


def words_under(graph, *steps) -> list[str]:
    return [seen["picture"]["axes"].removesuffix("Open View values to read the points with a keyboard.").strip() for seen in pressed((graph, list(steps)))[0]]  # fmt: skip


def test_the_words_under_a_graph_never_name_an_axis_without_a_title():
    """An empty name, such as "horizontal value", says nothing to a person who listens to the page."""
    names = list(GRAPHS)
    for name, seen in zip(names, pressed(*((g, a_visit(page_of(g))) for g in GRAPHS.values())), strict=True):
        for step in seen:
            told = step["picture"]["axes"]
            assert "horizontal value" not in told and "vertical value" not in told, name
            assert "undefined" not in told and "<" not in told and ". . " not in told, name


@pytest.mark.parametrize(
    ("graph", "told"),
    [
        (pm.accounts(country="Ghana").plot(), "Percent of GDP on the vertical axis. From left to right: people, C; investment, I; government, G; exports; imports; GDP, Y."),  # fmt: skip
        (pm.cycle().plot("map"), "The parts of this picture: Interest rate, i; Real rate, R; Output gap, x; Unemployment rate, u; Inflation, π; the bank answers; demand shock, a; price shock, e."),  # fmt: skip
        (pm.accounts().plot("counts"), "Price in coins on the horizontal axis. From top to bottom: haircut; flour; bread;"),  # fmt: skip
        (pm.spending().plot("parts"), "Change from a calm year (percent) on the vertical axis. From left to right: families (60); new tools (20);"),  # fmt: skip
        (pm.saving().plot("gifts"), "1. Income, per person, in this year: tools per person, k on the horizontal axis. 2. New and worn tools, per person, in this year: boats; ideas (from left to right)."),  # fmt: skip
        (pm.saving().plot(), "Tools per person, k on the horizontal axis and"),
    ],
)
def test_the_words_under_a_graph_name_the_bars_and_the_boxes(graph, told):
    assert words_under(graph)[0].startswith(told)


def test_two_bars_never_have_the_same_name():
    """The coin is worth 100 notes in both bars until the student moves it, so each bar also says where it stands."""
    first, moved, back = words_under(pm.currency().plot("debt"), ["E", 5], ["back", None])
    both = "From left to right: left bar: a coin is worth 100 notes; right bar: a coin is worth 100 notes."
    assert first.endswith(both) and back == first
    assert "left bar" not in moved and "From left to right: a coin is worth 100 notes; a coin is worth " in moved
    for name, seen in zip(GRAPHS, pressed(*((g, a_visit(page_of(g))) for g in GRAPHS.values())), strict=True):
        for step in seen:
            for names in re.findall(r"rom (?:left to right|top to bottom): (.*?)\. (?=[A-Z])", step["picture"]["axes"]):
                assert len(set(names.split("; "))) == len(names.split("; ")), (name, names)
