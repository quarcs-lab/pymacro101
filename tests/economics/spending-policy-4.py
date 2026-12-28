# level 2 | Chapter 9 | pm.spending() | plot("projects")
import sys; None; from economics_harness import *; import pymacro101 as pm
def test_projects_agree_with_the_equation():
    for m in (pm.spending(b=4, R=4), pm.spending(R=6)):
        try: said = m.plot('projects').text
        except ValueError: continue
        tools = 20 - m['b'] / 2 * (m['R'] - m['r'])
        assert f'new tools are {tools:g} percent' in said, (tools, said)
