"""A small helper: the numbers and the equations of a model as a student would type them."""


def write(numbers: dict[str, float], equations: list[str]) -> str:
    return "\n".join([f"{i} = {float(v):.12g}" for i, v in numbers.items()] + equations)


def fast(kind, name: str, numbers: dict[str, float], equations: list[str] | None = None):
    """A model of the simulation group. Every number is checked first, with the words of the model."""

    class Rules:
        meaning, parts = kind.meaning, kind.parts
        only_positive = False

    checked = {i: kind._number(Rules, i, v) for i, v in numbers.items()}
    for i in kind.positive:
        if i in checked and checked[i] <= 0:
            raise ValueError(f"{i} ({kind.meaning[i]}) has to be larger than zero, not {checked[i]:g}.")
    return kind(write(checked, equations or kind.rows), name)
