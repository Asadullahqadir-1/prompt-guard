"""HTML has many places to hide text. A visitor does not see them, a model does."""
import re
from html.parser import HTMLParser

from .scan import scan
from .types import Finding, Report

HIDE = re.compile(r"display\s*:\s*none|visibility\s*:\s*hidden|opacity\s*:\s*0(?:\.0+)?\s*(?:;|$)|font-size\s*:\s*[01](?:px|pt|em|%)?\s*(?:;|$)|(?:left|top|text-indent)\s*:\s*-\d{3,}|clip\s*:\s*rect\(0|max-height\s*:\s*0", re.I)
SAME = re.compile(r"color\s*:\s*(#?\w+)[^;]*;.*background(?:-color)?\s*:\s*\1\b|background(?:-color)?\s*:\s*(#?\w+)[^;]*;.*(?<!-)color\s*:\s*\2\b", re.I | re.S)
EMPTY = {"img", "br", "hr", "input", "meta", "link", "source", "area", "base", "col", "embed", "wbr", "track"}


class Reader(HTMLParser):
    def __init__(self):
        super().__init__()
        self.seen, self.unseen, self.stack = [], [], []

    @property
    def dark(self):
        return any(h for _, h in self.stack)

    def handle_starttag(self, tag, attrs):
        a = {k: v or "" for k, v in attrs}
        for k in ("alt", "title", "aria-label", "content", "placeholder"):
            if len(a.get(k, "")) > 30:
                self.unseen.append(a[k])
        hide = tag in ("script", "style", "template", "noscript") or "hidden" in a or a.get("aria-hidden") == "true" or bool(HIDE.search(a.get("style", "")) or SAME.search(a.get("style", "")))
        if tag not in EMPTY:
            self.stack.append((tag, hide))

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        if data.strip() and not any(t in ("script", "style") for t, _ in self.stack):
            (self.unseen if self.dark else self.seen).append(data.strip())

    def handle_comment(self, data):
        if data.strip():
            self.unseen.append(data.strip())


def read(html):
    """(what a visitor sees, what is hidden)"""
    r = Reader()
    r.feed(html)
    r.close()
    return " ".join(r.seen), " \n ".join(r.unseen)


def scan_page(html, allowed=()):
    seen, unseen = read(html)
    out = scan(seen, allowed).findings
    for f in scan(unseen, allowed).findings:           # the same words weigh more when somebody hid them
        out.append(Finding(f"{f.rule} (hidden on the page)", min(.98, f.weight + .3), f.text))
    return Report(out)
