from guard.types import Finding, Report


def test_score():
    assert Report().level == "none" and Report([Finding("a", .5, "x"), Finding("b", .5, "y")]).score == .75
    assert Report([Finding("a", .5, "x")] * 9).score == .5 and Report([Finding("a", .5, "x")]).level == "medium"
