"""One entry for each function of `pm.facts`: the words and the examples of its page and of its notebook."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Page:
    title: str
    question: str
    idea: str
    graphs: list[tuple[str, str, str]]  # head, words, and what stands after pm.facts.
    care: tuple[str, ...]  # what the data cannot say
    yours: str
    own: dict[str, list] = field(default_factory=dict)  # an example of the table of a student
    own_words: str = ""
    start: str = ""  # what stands between the parentheses of the first graph
    model: str = ""  # the model of the library for the same topic

    def table(self, name: str) -> str:
        """The code box with the table of a student."""
        if not self.own:
            return ""
        rows = "\n".join(f'    "{k}": {str(v).replace(chr(39), chr(34))},' for k, v in self.own.items())
        country = "" if "country" in self.own else 'country="My country", '
        return f"my_table = {{\n{rows}\n}}\npm.facts.{name}({country}data=my_table).plot()"
