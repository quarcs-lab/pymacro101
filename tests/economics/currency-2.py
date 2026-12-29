# level 1 | Chapter 15 | pm.currency(country=...) | plot("prices") and plot("value")
import sys; None
from economics_harness import *
def plain(x): return re.sub(r"\s+", " ", re.sub("<.*?>", "", str(x)))
def test_no_number_for_a_year_without_data():
    prices = pm.currency(country="Russia").plot("prices")
    assert "In 1971, the prices of all output in Russia were" not in plain(text(prices, {}, 1))
    assert "In 1970, a dollar cost" not in plain(pm.currency(country="Russia", since=1970).plot().text)
    assert "the numbers begin in 1990" in plain(text(prices, {}, 1))
    assert not any(t.get("mode") == "markers+text" for t in drawn(prices, {}, 1)[0]) and any(t.get("mode") == "markers+text" for t in drawn(prices, {}, 20)[0])
