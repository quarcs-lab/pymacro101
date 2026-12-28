# level 2 | Chapter 7 | pm.budget() | CHANGELOG.md, Chapter 7
def test_changelog_says_when_coins_go_out_of_use():
    from economics_harness import REPO
    assert "when new coins are more than the spending" not in (REPO / "CHANGELOG.md").read_text(encoding="utf-8")
