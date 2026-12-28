# level 2 | Chapter 3 | pm.production(...).change("Y = ...") | plot("income"), plot("output"), plot("markets"), plot("shares")
from economics_harness import *
def test_the_new_equation_is_named():
    m = pm.production(A=2, K=800, L=100).change("Y = A K^(1/2) L^(1/2)")
    for graph, now, wrong in (("shares", {"K": 1600.0}, "With twice the number of tools, Islandia has twice the output"), ("markets", {"A": 3.0}, "With 1.5 times the productivity, Islandia has 2.12 times"), ("income", {"k": 16.0}, "With twice the tools per person, Islandia has twice")):
        t = text(m.plot(graph), now); assert wrong not in t, t
