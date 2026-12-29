"""One door for all data functions: the same words, and the same help when a word is wrong."""

from __future__ import annotations

import inspect
from collections.abc import Callable
from functools import wraps

from pymacro101.facts._ask import plain_year
from pymacro101.facts._words import suggest

SAME = {"start": "since", "end": "until", "years": "year", "from": "since", "to": "until", "group": "countries", "names": "countries", "other": "countries", "variable": "measure", "table": "data"}
ALSO = {"start": "since", "end": "until"}  # the words of pymacro102 work too


def door(f: Callable) -> Callable:
    known, name = inspect.signature(f).parameters, f.__name__

    @wraps(f)
    def call(*args, **more):
        if len(args) > 1:
            if all(isinstance(i, str) for i in args):
                raise TypeError(f"Several countries need square brackets: pm.facts.{name}([{', '.join(repr(i) for i in args)}]).")
            raise TypeError(f"Only the countries stand without a name. Write the name of every other argument, such as pm.facts.{name}({args[0]!r}, since=1990).")
        more = {ALSO.get(i, i) if ALSO.get(i) in known else i: v for i, v in more.items()}
        if gone := next((i for i in more if i not in known), None):
            hint = f" Did you mean {SAME[gone]!r}?" if SAME.get(gone) in known else suggest(gone, known)
            raise TypeError(f"pm.facts.{name}() has no argument {gone!r}.{hint} It has: {', '.join(known)}.")
        typed = dict(zip(known, args, strict=False)) | more
        for i in ("since", "until", "year"):
            if i in typed:
                typed[i] = plain_year(typed[i])
        return f(**typed)

    call.__module__, call.__qualname__ = "pymacro101.facts", name
    return call
