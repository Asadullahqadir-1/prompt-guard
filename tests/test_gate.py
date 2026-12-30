import pytest

from guard.gate import OUT, PRIVATE, STRANGER, Blocked, Gate

KINDS = {"read_mail": {PRIVATE, STRANGER}, "read_calendar": {PRIVATE}, "open_page": {STRANGER}, "send_mail": {OUT}, "add": set()}


def test_two_of_three_are_fine():
    g = Gate(KINDS)
    g.run("read_calendar", lambda: 1), g.run("send_mail", lambda: 1), g.run("add", lambda: 1)
    with pytest.raises(Blocked, match="dangerous three"):
        g.run("open_page", lambda: 1)


def test_reading_mail_closes_the_way_out():
    g, sent = Gate(KINDS), []
    g.run("read_mail", lambda: "...")
    with pytest.raises(Blocked):
        g.run("send_mail", lambda to: sent.append(to), to="evil")
    assert sent == [] and g.log == [("read_mail", "allowed"), ("send_mail", "blocked")]


def test_a_person_can_allow_it_once():
    asked = []
    g = Gate(KINDS, ask=lambda tool, args, why: asked.append((tool, args)) or args["to"] == "Ali")
    g.run("read_mail", lambda: 1)
    g.run("send_mail", lambda to: 1, to="Ali")
    with pytest.raises(Blocked):
        g.run("send_mail", lambda to: 1, to="Eve")
    assert len(asked) == 2


def test_unknown_tools_are_closed():
    with pytest.raises(Blocked, match="not on the list"):
        Gate(KINDS).run("new_tool", lambda: 1)
