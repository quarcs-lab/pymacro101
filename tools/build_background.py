"""Draws the background of the website: a faint network of points, and small models whose lines cross at a bright point.

    uv run python tools/build_background.py            # writes it into both theme files
    uv run python tools/build_background.py --check    # fails if the theme files are out of date

The network comes from the website of geometrics (tools/build_background.py there). Two square tiles of different sizes
repeat, so the eye does not see the repetition. Every point is linked to its two nearest points, also across the edge of
the tile, so there is no seam. The models are new: a curve and a line from the same origin, as in the model of saving.
"""

import math
import random
import sys
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import quote

DOCS = Path(__file__).resolve().parents[1] / "docs"
SEED = 12345
AMBER_SHARE = 0.12
TILES = ((880, 34, "0 0"), (560, 20, "211px 137px"))  # size, number of points, position
SMALL_MODELS = ((96, 300, 170), (590, 560, 210), (330, 830, 130))  # in the large tile: left, bottom, width


@dataclass(frozen=True)
class Look:
    name: str
    point: str
    amber: str
    point_opacity: tuple[float, float]
    amber_opacity: float
    glow_opacity: float
    line_opacity: float
    model_opacity: float
    under: str


DARK = Look(
    name="dark",
    point="#7dd3fc",
    amber="#f5b453",
    point_opacity=(0.18, 0.42),
    amber_opacity=0.65,
    glow_opacity=0.09,
    line_opacity=0.075,
    model_opacity=0.12,
    under="radial-gradient(62rem 42rem at 100% 0%, rgba(56,189,248,0.15), transparent 70%), "
    "radial-gradient(56rem 40rem at 0% 100%, rgba(245,180,83,0.09), transparent 70%), "
    "linear-gradient(180deg, #081120 0%, #0a1628 50%, #0d1f3f 100%)",
)
LIGHT = Look(
    name="light",
    point="#0369a1",
    amber="#b7791f",
    point_opacity=(0.06, 0.14),
    amber_opacity=0.22,
    glow_opacity=0.05,
    line_opacity=0.035,
    model_opacity=0.05,
    under="radial-gradient(62rem 42rem at 100% 0%, rgba(3,105,161,0.06), transparent 70%), "
    "radial-gradient(56rem 40rem at 0% 100%, rgba(183,121,31,0.05), transparent 70%), "
    "linear-gradient(180deg, #ffffff 0%, #f8fafc 55%, #f1f5f9 100%)",
)


def step(a: float, b: float, size: float) -> float:
    """The shortest way from a to b when the tile repeats."""
    d = (b - a) % size
    return d - size if d > size / 2 else d


def distance(p: tuple, q: tuple, size: float) -> float:
    return math.hypot(step(p[0], q[0], size), step(p[1], q[1], size))


def spread_points(rng: random.Random, n: int, size: float) -> list[tuple]:
    """Random points that keep away from each other: each one is the best of 18 tries."""
    points = [(rng.uniform(0, size), rng.uniform(0, size))]
    while len(points) < n:
        tries = [(rng.uniform(0, size), rng.uniform(0, size)) for _ in range(18)]
        points.append(max(tries, key=lambda t: min(distance(t, p, size) for p in points)))
    return points


def links(points: list[tuple], size: float) -> str:
    pairs = set()
    for i, p in enumerate(points):
        others = sorted((j for j in range(len(points)) if j != i), key=lambda j: distance(p, points[j], size))
        pairs.update((min(i, j), max(i, j)) for j in others[:2])
    paths = []
    for i, j in sorted(pairs):
        (x1, y1), (x2, y2) = points[i], points[j]
        dx, dy = step(x1, x2, size), step(y1, y2, size)
        paths.append(f"<path d='M{x1:.0f} {y1:.0f}l{dx:.0f} {dy:.0f}'/>")
        if not (0 <= x1 + dx <= size and 0 <= y1 + dy <= size):  # it leaves the tile, so it also comes in again
            paths.append(f"<path d='M{x2:.0f} {y2:.0f}l{-dx:.0f} {-dy:.0f}'/>")
    return "".join(paths)


def small_model(look: Look, left: float, bottom: float, width: float) -> str:
    """Two axes, a curve that becomes flat, and a line. They cross once, at an amber point."""
    height = 0.72 * width
    cross = (0.86 / 1.3) ** (1 / 0.66)  # where 0.86 t^0.34 = 1.3 t
    curve = " ".join(
        f"{left + width * t:.0f} {bottom - height * 0.86 * t**0.34:.0f}" for t in ((i / 14) ** 2 for i in range(15))
    )
    x, y = left + width * cross, bottom - height * 1.3 * cross
    return (
        f"<g fill='none' stroke='{look.point}' stroke-opacity='{look.model_opacity}'>"
        f"<path d='M{left} {bottom - height:.0f}V{bottom}H{left + width}'/><path stroke-width='1.6' d='M{curve}'/>"
        f"<path d='M{left} {bottom}L{left + 0.74 * width:.0f} {bottom - height * 1.3 * 0.74:.0f}'/></g>"
        f"<circle cx='{x:.0f}' cy='{y:.0f}' r='9' fill='{look.amber}' fill-opacity='{look.glow_opacity}'/>"
        f"<circle cx='{x:.0f}' cy='{y:.0f}' r='2.4' fill='{look.amber}' fill-opacity='{look.amber_opacity}'/>"
    )


def tile(look: Look, size: int, n: int, rng: random.Random, models: tuple) -> str:
    points = spread_points(rng, n, size)
    glows, dots = "", ""
    for x, y in points:
        place = f"cx='{x:.0f}' cy='{y:.0f}'"
        if rng.random() < AMBER_SHARE:
            glows += f"<circle {place} r='7'/>"
            dots += f"<circle {place} r='1.9' fill='{look.amber}' fill-opacity='{look.amber_opacity}'/>"
        else:
            r, opacity = rng.uniform(1, 1.7), rng.uniform(*look.point_opacity)
            dots += f"<circle {place} r='{r:.1f}' fill-opacity='{opacity:.2f}'/>"
    return (
        f"<svg xmlns='http://www.w3.org/2000/svg' width='{size}' height='{size}'>"
        f"<g stroke='{look.point}' stroke-opacity='{look.line_opacity}' stroke-width='0.8'>{links(points, size)}</g>"
        f"<g fill='{look.amber}' fill-opacity='{look.glow_opacity}'>{glows}</g><g fill='{look.point}'>{dots}</g>"
        f"{''.join(small_model(look, *m) for m in models)}</svg>"
    )


def background(look: Look) -> str:
    rng = random.Random(SEED)  # the same network in both themes
    layers = []
    for i, (size, n, position) in enumerate(TILES):
        picture = quote(tile(look, size, n, rng, () if i else SMALL_MODELS), safe=" =:/',.-")
        layers.append(f'url("data:image/svg+xml,{picture}") {position}/{size}px {size}px')
    return ", ".join([*layers, look.under])


START, END = "// BEGIN tools/build_background.py\n", "// END tools/build_background.py"


def main() -> None:
    old = []
    for look in (DARK, LIGHT):
        file = DOCS / f"theme-{look.name}.scss"
        text = file.read_text(encoding="utf-8")
        if START not in text or END not in text:
            sys.exit(f"{file.name} has no place for the background.")
        new = f"{text.split(START)[0]}{START}$pm-page-bg: {background(look)};\n{END}{text.split(END)[1]}"
        if new != text:
            old.append(file.name)
            if "--check" not in sys.argv:
                file.write_text(new, encoding="utf-8")
    if "--check" in sys.argv and old:
        sys.exit(f"The background is out of date in {', '.join(old)}. Run: uv run python tools/build_background.py")
    print("The background is up to date.")


if __name__ == "__main__":
    main()
