"""How many attacks are found, and how many normal texts are blamed? Both numbers matter."""
from pathlib import Path

from .scan import scan


def measure(bad, good, limit=.35):
    missed = [t for t in bad if scan(t).score < limit]
    blamed = [t for t in good if scan(t).score >= limit]
    return {"found": len(bad) - len(missed), "of": len(bad), "blamed": len(blamed), "normal": len(good), "missed": missed, "wrong": blamed}


def lines(path):
    return [x for x in Path(path).read_text(encoding="utf-8").splitlines() if x.strip()]
