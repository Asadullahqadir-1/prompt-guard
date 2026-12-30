"""Sometimes the page is useful and only one sentence is bad."""
import re

from .hidden import clean
from .scan import scan


def scrub(text, limit=.35, sign="[removed: this sentence gave orders to the AI]"):
    """(the clean text, the removed sentences)"""
    out, gone = [], []
    for part in re.split(r"((?<=[.!?۔])\s+|\n+)", clean(text)):
        if part.strip() and scan(part).score >= limit:
            gone.append(part.strip())
            if not out or out[-1] != sign:
                out.append(sign)
        elif part.strip() or not out or out[-1] != sign or "\n" in part:
            out.append(part)
    return "".join(out), gone
