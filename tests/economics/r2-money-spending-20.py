# level 3 | Chapter 9 | pm.spending(first=-1, share=0.5) | plot("rounds"), notebook
def test_notebook_names_the_line_of_all_rounds():
    from economics_harness import REPO, pm, drawn
    lines = [t for t in drawn(pm.spending(first=-1, share=0.5).plot())[0] if (t.get("line") or {}).get("dash") == "dash"]
    from economics_harness import lesson
    said = "read the dashed line. Then move **share**" in lesson("interest-rates-and-spending").read_text(encoding="utf-8")
    assert lines or not said
