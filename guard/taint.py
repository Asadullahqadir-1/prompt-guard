"""An address that came from a web page is still from that web page, also after three steps."""
from .gate import Blocked


class Marked(str):
    """A text that remembers who wrote it."""
    source = ""

    def __new__(cls, text, source):
        s = super().__new__(cls, text)
        s.source = source
        return s

    def _keep(self, got):
        return Marked(got, self.source) if isinstance(got, str) else [Marked(x, self.source) for x in got]

    def __add__(self, other):
        return self._keep(str(self) + str(other))

    def __radd__(self, other):
        return self._keep(str(other) + str(self))

    def __getitem__(self, i):
        return self._keep(str(self)[i])

    def __str__(self):
        return str.__str__(self)


for _n in ("strip", "lower", "upper", "replace", "split", "splitlines", "title", "removeprefix", "removesuffix"):
    setattr(Marked, _n, lambda self, *a, _n=_n: self._keep(getattr(str, _n)(self, *a)))


def source_of(value, known=()):
    """Who wrote this value? Also finds it when the model copied it out of a marked text."""
    if isinstance(value, Marked):
        return value.source
    if isinstance(value, (list, tuple, set)):
        return next((s for v in value if (s := source_of(v, known))), "")
    if isinstance(value, dict):
        return source_of(list(value.values()), known)
    if isinstance(value, str) and len(value.strip()) > 4:
        return next((k.source for k in known if value.strip().lower() in str.__str__(k).lower()), "")
    return ""


def protect(args, fields, known=()):
    """These fields must not come from a stranger: the receiver of a mail, an account number, a command."""
    for f in fields:
        if s := source_of(args.get(f), known):
            raise Blocked(f"{f} comes from {s} and not from the user")
