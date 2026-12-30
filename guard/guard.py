"""Everything in one place. Three calls: read(), use(), say()."""
from .answer import check, safe_pictures
from .box import box
from .gate import Gate
from .page import scan_page
from .scan import scan
from .scrub import scrub
from .taint import Marked, protect


class Guard:
    def __init__(self, kinds, protected=None, ask=None, rules="", canaries=(), allowed=()):
        """kinds: see gate.py. protected: tool name -> fields that must come from the user."""
        self.gate, self.protected, self.rules, self.canaries, self.allowed, self.known, self.warnings = Gate(kinds, ask), protected or {}, rules, canaries, allowed, [], []

    def read(self, text, source, html=False):
        """Text from outside, checked, cleaned and in a box, ready for the model."""
        report = (scan_page if html else scan)(text, self.allowed)
        if html:
            from .page import read
            text = read(text)[0]
        if report.level in ("medium", "high"):
            text, gone = scrub(text)
            self.warnings.append(f"{source}: {report.level} risk, {report.findings[0]}")
        self.known.append(Marked(text, source))
        self.gate.seen.add("stranger")
        return box(text, source)

    def use(self, tool, f, **args):
        protect(args, self.protected.get(tool, ()), self.known)
        return self.gate.run(tool, f, **args)

    def say(self, answer):
        problems = check(answer, self.rules, self.canaries, self.allowed)
        self.warnings += problems
        if any("link" not in p for p in problems):
            return "I cannot show this answer, because it contains private data."
        return safe_pictures(answer, self.allowed)
