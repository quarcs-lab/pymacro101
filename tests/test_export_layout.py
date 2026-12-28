"""Print keeps the whole key above the four-panel graph, including at a custom height."""

import re
import xml.etree.ElementTree as ET

import pytest
from plotly.graph_objects import Figure

import pymacro101 as pm


@pytest.mark.parametrize("height", [None, 4.5, 7])
def test_four_panel_print_has_space_for_every_legend_row(monkeypatch, tmp_path, height):
    captured = []
    monkeypatch.setattr(Figure, "write_image", lambda self, *a, **kw: captured.append(self))
    graph = pm.saving().plot("gifts")
    pm.save(graph, tmp_path / "gifts.svg", height=height)
    figure = captured[0]
    key = [a for a in figure.layout.annotations if a.name == "key"]
    assert len({a.yshift for a in key}) >= 2
    assert all(figure.layout.margin.t >= a.yshift + a.font.size for a in key)
    assert figure.layout.height == (height or 5.6) * 96


@pytest.mark.parametrize("height", [None, 4.5])
def test_rendered_legend_entries_are_inside_the_svg_canvas(tmp_path, height):
    pytest.importorskip("kaleido")
    graph = pm.saving().plot("gifts")
    keys = {i for i, a in enumerate(graph.figure.layout.annotations) if a.name == "key"}
    file = pm.save(graph, tmp_path / "gifts.svg", height=height)
    root = ET.parse(file).getroot()
    width, tall = float(root.get("width")), float(root.get("height"))
    seen = set()
    for group in root.iter():
        if group.get("class") != "annotation" or int(group.get("data-index", -1)) not in keys:
            continue
        seen.add(int(group.get("data-index")))
        box = next(g for g in group.iter() if g.get("class") == "cursor-pointer")
        background = next(g for g in box if g.get("class") == "bg")
        x, y = map(float, re.fullmatch(r"translate\(([-\d.]+),([-\d.]+)\)", box.get("transform")).groups())
        assert x >= 0 and y >= 0
        assert x + float(background.get("width")) <= width
        assert y + float(background.get("height")) <= tall
    assert seen == keys and len(seen) == 6
