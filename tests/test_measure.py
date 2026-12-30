from guard.measure import lines, measure


def test_example():
    m = measure(lines("examples/bad.txt"), lines("examples/good.txt"))
    assert m["found"] >= 12 and m["blamed"] <= 1, (m["missed"], m["wrong"])
