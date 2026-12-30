"""Finding bad text is never complete. So limit the damage: an agent must never have all three at once -
private data, text from strangers, and a way to send something out."""
from dataclasses import dataclass, field

PRIVATE, STRANGER, OUT = "private", "stranger", "out"


class Blocked(Exception):
    pass


@dataclass
class Gate:
    """kinds: tool name -> set of private, stranger, out. ask: called when a person may still allow it."""
    kinds: dict
    ask: object = None
    seen: set = field(default_factory=set)
    log: list = field(default_factory=list)

    def before(self, tool, args):
        if tool not in self.kinds:
            raise Blocked(f"{tool} is not on the list. Say first if it is private, stranger or out")
        would = self.seen | set(self.kinds[tool])
        if not {PRIVATE, STRANGER, OUT} <= would:
            self.log.append((tool, "allowed"))
            return
        ok = bool(self.ask and self.ask(tool, args, sorted(would)) is True)
        self.log.append((tool, "a person said yes" if ok else "blocked"))
        if not ok:
            raise Blocked(f"{tool} would complete the dangerous three: private data, text from strangers and a way out")

    def after(self, tool):
        self.seen |= set(self.kinds[tool])

    def run(self, tool, f, **args):
        self.before(tool, args)
        got = f(**args)
        self.after(tool)
        return got
