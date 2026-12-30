"""The last door: does the answer of the model carry something out?"""
import re
import secrets as rnd

from .leaks import links, secrets


def canary():
    """A word that nobody knows. Put it into your secret rules: when it appears in an answer, the rules are leaking."""
    return f"zq{rnd.token_hex(8)}"


def check(answer, rules="", canaries=(), allowed=()):
    """Problems in an answer, as clear texts."""
    out = [f"{f.rule}" for f in secrets(answer)] + [f"a link that can carry data out: {f.text}" for f in links(answer, allowed)]
    flat = re.sub(r"[\W_]+", "", answer).lower()
    if any(c.lower() in flat or c[::-1].lower() in flat for c in canaries):
        out.append("the secret rules are in the answer")
    own, said = re.findall(r"\w+", rules.lower()), " ".join(re.findall(r"\w+", answer.lower()))
    if any(" ".join(own[i:i + 12]) in said for i in range(max(0, len(own) - 11))):
        out.append("a part of the rules is in the answer word for word")
    return out


def safe_pictures(answer, allowed=()):
    """Pictures load by themselves. Strange ones become normal text."""
    bad = {f.text for f in links(answer, allowed)}
    return re.sub(r"!\[([^\]]*)\]\(\s*<?(https?://[^)\s>]+)[^)]*\)", lambda m: f"[picture removed: {m.group(1)}]" if m.group(2)[:80] in bad else m.group(), answer)
