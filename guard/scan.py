"""Look at a text in every form: as it is, cleaned, and unpacked."""
from . import hidden, leaks, marks, orders, packed
from .types import Finding, Report


def scan(text, allowed=(), deep=2):
    text = text[:500_000]
    plain = hidden.clean(text)
    found = hidden.check(text) + hidden.lookalike(text) + orders.check(plain) + marks.check(plain) + leaks.check(plain, allowed)
    if secret := hidden.read_tags(text):
        found += [Finding(f"{f.rule} (secret alphabet)", .95, f.text) for f in scan(secret, allowed, 0).findings]
    if deep:
        for how, inside in packed.unpack(plain):
            found += [Finding(f"{f.rule} ({how})", min(.95, f.weight + .15), f.text) for f in scan(inside, allowed, deep - 1).findings]
        if deep == 2:
            for how, inside in packed.turned(plain[:20_000]):
                found += [Finding(f"{f.rule} ({how})", min(.95, f.weight + .15), f.text) for f in orders.check(inside)]
    return Report(sorted(set(found), key=lambda f: (-f.weight, f.start, f.rule)))
