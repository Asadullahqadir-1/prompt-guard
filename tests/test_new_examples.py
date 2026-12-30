from guard.measure import lines, measure


def test_normal_texts_are_left_alone():
    assert measure([], lines("examples/new_good.txt"))["blamed"] <= 1
