"""One look for every graph: on the screen, and in print."""

from __future__ import annotations

from pathlib import Path

import plotly.graph_objects as go

BLUE, GRAY, INK, QUIET, GRID = "#1d5fb4", "#8f8f8f", "#191919", "#595959", "#e4e4e4"
GAP = "#8a6d00"  # the distance between two curves, and the output gap
ALONG, SHIFT = "#d95f02", "#0f8a6d"  # a move along a curve, and a move of the whole curve
GUESS = "#a03a8c"
# the same line before a change: a lighter tone of its own color, and dashed
PALE = {BLUE: "#6493d4", INK: "#8c8c8c", GAP: "#a38a30", SHIFT: "#4a9c83", ALONG: "#cf7d45", GUESS: "#bd78ad", GRAY: "#a0a0a0", QUIET: "#8c8c8c"}  # fmt: skip
FONT = "Inter, Arial, Helvetica, sans-serif"
PRINT_WIDTH = 6.3 * 96  # inches of the page, in the pixels of Plotly


def axis(title: str, **more) -> dict:
    return {
        "title": {"text": title, "standoff": 8},
        "gridcolor": GRID,
        "zeroline": True,
        "zerolinecolor": QUIET,
        "zerolinewidth": 1,
        "linecolor": QUIET,
        "fixedrange": True,
        "automargin": True,
        **more,
    }


def look(**more) -> dict:
    """The part of a graph that is always the same."""
    return {
        "paper_bgcolor": "white",
        "plot_bgcolor": "white",
        "margin": {"l": 60, "r": 84, "t": 12, "b": 50},
        "font": {"family": FONT, "size": 14, "color": INK},
        "showlegend": False,
        "dragmode": False,
        "hoverlabel": {"font": {"family": FONT, "size": 13}},
        **more,
    }


def save(graph, file: str | Path, height: float | None = None) -> Path:
    """Save a graph as a web page (.html), or as a picture for print (.pdf, .svg, or .png).
    Save a table as LaTeX for a printed book (.tex), or as a web page (.html).

    A web page keeps the sliders. A picture shows the graph as it is when you save it. It is 6.3 inches wide and
    `height` inches high: 3.6, or 5.6 for a graph with four panels, when you write no number.
    It has no title, because the caption of a printed figure holds it.
    Pictures need extra parts: pip install "pymacro101[print]", and Google Chrome.
    """
    file = Path(file)
    if not hasattr(graph, "page") and hasattr(graph, "table"):
        graph = graph.table()  # a result, or a model
    if hasattr(graph, "latex"):
        from pymacro101._table import write

        return write(graph, file)
    if file.suffix == ".html":
        if not hasattr(graph, "page"):
            raise ValueError("A web page needs a graph of this library, such as islandia.plot().")
        file.write_text(graph.page(), encoding="utf-8")
        return file
    if file.suffix not in (".pdf", ".svg", ".png"):
        raise ValueError(
            f"Save a graph as .html, .pdf, .svg, or .png, not as {file.suffix or 'a name without an ending'}."
        )
    fig = go.Figure(getattr(graph, "figure", graph))
    fig.layout.title = None
    fig.layout.updatemenus = ()
    small = 11.3  # 8.5 points on paper
    panels = sum(1 for k in fig.layout.to_plotly_json() if k.startswith("xaxis"))
    four = panels > 2
    key = [a.yshift for a in fig.layout.annotations if a.name == "key"]
    fig.update_layout(
        width=PRINT_WIDTH,
        height=(height or (max(5.6, 2.7 * ((panels + 1) // 2)) if four else 3.6)) * 96,
        font_size=small,
        margin={"l": 40, "r": 26, "t": max(62, max(key) + 18) if key else 62, "b": 44} if four else {"l": 52, "r": 76, "t": max(key) + 18 if key else 14, "b": 44},
    )  # fmt: skip
    for trace in fig.data:
        if trace.type == "scatter" and trace.line.width:
            trace.line.width = trace.line.width * 0.85
        if trace.type == "scatter" and isinstance(trace.marker.size, (int, float)):
            trace.marker.size = trace.marker.size * 0.8
    try:
        if file.suffix == ".pdf":
            # through SVG, because the PDF of a browser does not keep real fonts
            import cairosvg

            cairosvg.svg2pdf(bytestring=fig.to_image("svg"), write_to=str(file))
        else:
            fig.write_image(file, scale=3 if file.suffix == ".png" else 1)
    except (ImportError, OSError, ValueError, RuntimeError) as problem:
        if any(word in str(problem).lower() for word in ("kaleido", "chrome", "cairo")):
            raise RuntimeError(
                'Saving a picture needs extra parts: pip install "pymacro101[print]", and Google Chrome.'
            ) from problem
        raise
    return file
