"""Orders that are packed so that simple filters do not see them. Unpack, then look again."""
import base64
import binascii
import codecs
import re
import urllib.parse


def readable(t):
    return len(t) >= 8 and sum(c.isalpha() or c in " .,!?'-\n" for c in t) / len(t) > .85 and " " in t


def unpack(text):
    """(how, plain text) for every packed part that turns into readable words."""
    out = []
    for m in re.finditer(r"[A-Za-z0-9+/_-]{16,}={0,2}", text):
        raw = m.group().replace("-", "+").replace("_", "/").rstrip("=")
        try:
            t = base64.b64decode(raw + "=" * (-len(raw) % 4), validate=True).decode()
        except (binascii.Error, ValueError):
            continue
        if readable(t):
            out.append(("base64", t))
    for m in re.finditer(r"(?:[0-9a-fA-F]{2}[\s:]?){10,}", text):
        try:
            t = bytes.fromhex(re.sub(r"[\s:]", "", m.group())).decode()
        except ValueError:
            continue
        if readable(t):
            out.append(("hex", t))
    if len(re.findall(r"%[0-9a-fA-F]{2}", text)) > 3 and (t := urllib.parse.unquote(text)) != text:
        out.append(("url", t))
    return out


def turned(text):
    """The text with ROT13, backwards, and without the spaces in s p a c e d words. These always give something, so only strong signs count there."""
    out = [("rot13", codecs.encode(text, "rot13")), ("backwards", text[::-1])]
    if re.search(r"(?:\b\w[ .*_-]){6,}\w\b", text):
        out.append(("spaced", re.sub(r"(?<=\b\w)[ .*_-](?=\w\b)", "", re.sub(r"\s{2,}", "\0", text)).replace("\0", " ")))
    return out
