"""One look for every graph: on the screen, and in print."""

from __future__ import annotations

from pathlib import Path

import plotly.graph_objects as go

BLUE, GRAY, INK, QUIET, GRID = "#1d5fb4", "#8f8f8f", "#191919", "#595959", "#e4e4e4"
FONT = "Inter, Arial, Helvetica, sans-serif"
PRINT_WIDTH = 6.3 * 96  # inches of the page, in the pixels of Plotly


def figure(title: str, equation: str, x: str, y: str, **layout) -> go.Figure:
    """An empty graph in the look of the library. The equation behind the graph stands under its title."""
    fig = go.Figure()
    axis = dict(showgrid=True, gridcolor=GRID, zeroline=False, linecolor=QUIET, ticks="", rangemode="tozero")
    fig.update_layout(
        template="plotly_white",
        width=720,
        height=460,
        margin=dict(l=70, r=110, t=90, b=60),
        font=dict(family=FONT, size=14, color=INK),
        title=dict(
            text=title, subtitle=dict(text=equation, font=dict(size=14, color=QUIET)), x=0, xref="paper", y=0.95
        ),
        showlegend=False,
        hoverlabel=dict(font=dict(family=FONT, size=13)),
        xaxis=dict(title=x, **axis),
        yaxis=dict(title=y, **axis),
    )
    fig.update_layout(**layout)
    return fig


def line(
    fig: go.Figure,
    x,
    y,
    color: str = BLUE,
    name: str = "",
    hover: str = "",
    dash: str | None = None,
    points: bool = False,
):
    """Add a curve. The name stands at its right end, so the graph needs no legend."""
    fig.add_trace(
        go.Scatter(
            x=x,
            y=y,
            mode="lines+markers" if points else "lines",
            line=dict(color=color, width=2.6, dash=dash),
            name=name,
            hovertemplate=hover + "<extra></extra>" if hover else None,
            hoverinfo=None if hover else "skip",
        )
    )
    if name:
        fig.add_annotation(x=x[-1], y=y[-1], text=name, showarrow=False, xanchor="left", xshift=6, align="left")


def dot(
    fig: go.Figure, x: float, y: float, text: str, side: str = "top left", color: str = INK, hover: str = "", **more
):
    """Add one point with its label."""
    fig.add_trace(
        go.Scatter(
            x=[x],
            y=[y],
            mode="markers+text",
            text=[text],
            textposition=side,
            cliponaxis=False,
            marker=dict(color=color, size=10, line=dict(color="white", width=1.5)),
            hovertemplate=(hover or text) + "<extra></extra>",
            **more,
        )
    )


def slider_figure(draw, models: list, letter: str, labels: list[str], start: int) -> go.Figure:
    """One graph with a slider. Every position is drawn in advance, so it also works on a web page without Python."""
    figures = [draw(model) for model in models]
    # the axes stay fixed, so that the curve moves and not the picture
    top = {a: max(getattr(f.layout, a).range[1] for f in figures) for a in ("xaxis", "yaxis")}
    fig = go.Figure(layout=figures[start].layout)
    owner = [i for i, f in enumerate(figures) for _ in f.data]
    for i, f in enumerate(figures):
        for trace in f.data:
            fig.add_trace(trace.update(visible=i == start))
    steps = [
        dict(
            method="update",
            label=labels[i],
            args=[
                {"visible": [o == i for o in owner]},
                {
                    "title": f.layout.title.to_plotly_json(),
                    "annotations": [a.to_plotly_json() for a in f.layout.annotations],
                    "shapes": [s.to_plotly_json() for s in f.layout.shapes],
                },
            ],
        )
        for i, f in enumerate(figures)
    ]
    fig.update_layout(
        height=560,
        margin_b=130,
        xaxis_range=[0, top["xaxis"]],
        yaxis_range=[0, top["yaxis"]],
        sliders=[dict(active=start, steps=steps, pad=dict(t=60), currentvalue=dict(prefix=f"{letter} = "))],
    )
    return fig


def save(graph: go.Figure, file: str | Path, height: float = 3.6) -> Path:
    """Save a graph for a printed page, as .pdf, .svg, or .png.

    The picture is 6.3 inches wide and has no title, because the caption of a printed figure holds it.
    `height` is in inches. This command needs extra parts: pip install "pymacro101[print]", and Google Chrome.
    """
    file = Path(file)
    if file.suffix not in (".pdf", ".svg", ".png"):
        raise ValueError(f"Save a graph as .pdf, .svg, or .png, not as {file.suffix or 'a name without an ending'}.")
    fig = go.Figure(graph)
    fig.layout.title = None
    fig.layout.sliders = ()
    small = 11.3  # 8.5 points on paper
    fig.update_layout(
        width=PRINT_WIDTH, height=height * 96, font_size=small, margin={"l": 52, "r": 88, "t": 14, "b": 44}
    )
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
