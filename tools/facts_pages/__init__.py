"""The pages of the functions of `pm.facts`, in the order of the documentation.

A new function needs an entry in the file of its topic here. Then it has a page, a notebook, and a place in every list. The words of its
arguments come from the help of the function.
"""

from facts_pages import banks, currencies, government, growth, output, prices, trade, work
from facts_pages.shape import Page

import pymacro101 as pm

_found: dict[str, Page] = {}
for _part in (growth, output, work, prices, banks, government, trade, currencies):
    _found |= _part.PAGES
FACTS: dict[str, Page] = {name: _found[name] for name in pm.facts.__all__}
TOPIC = {name: topic for topic, names in pm.facts.TOPICS.items() for name in names}
assert set(_found) == set(FACTS), f"no such function: {set(_found) - set(FACTS)}"
