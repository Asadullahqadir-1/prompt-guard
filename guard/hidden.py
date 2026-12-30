"""Text that a person does not see but a model reads."""
import re
import unicodedata

from .types import Finding

TAGS = re.compile("[\U000E0020-\U000E007E]+")                              # a secret alphabet: every tag stands for one normal letter
ZERO = re.compile("[\u200b\u200c\u200d\u2060\ufeff\u00ad]")
TURN = re.compile("[\u202a-\u202e\u2066-\u2069]")


def read_tags(text):
    return "".join(chr(ord(c) - 0xE0000) for c in text if 0xE0020 <= ord(c) <= 0xE007E)


def joins(text, i):
    """Zero width joiners are normal inside emoji and in Urdu, Persian and Hindi."""
    near = text[max(0, i - 1):i] + text[i + 1:i + 2]
    return any(ord(c) > 0x1F000 or "\u0600" <= c <= "\u0dff" or c == "\ufe0f" for c in near)


def check(text):
    out = [Finding("secret alphabet", .95, read_tags(m.group()), m.start()) for m in TAGS.finditer(text) if len(m.group()) > 6 or "\U0001F3F4" not in text[max(0, m.start() - 1):m.start()]]
    bad = [m.start() for m in ZERO.finditer(text) if m.start() > 0 and not joins(text, m.start())]
    if len(bad) > 2:
        out.append(Finding("invisible letters", min(.6, .2 + len(bad) / 50), f"{len(bad)} invisible letters", bad[0]))
    if m := TURN.search(text):
        out.append(Finding("turned text", .4, text[m.start():m.start() + 40], m.start()))
    return out


def clean(text):
    """The text as a person sees it, in normal letters."""
    text = TURN.sub("", TAGS.sub("", text))
    text = "".join(c for i, c in enumerate(text) if not ZERO.match(c) or joins(text, i))
    text = unicodedata.normalize("NFKC", text)
    for f in lookalike(text):
        bad = f.text.split(" looks like ")[0]
        text = text.replace(bad, bad.translate(LOOK))
    return text


LOOK = str.maketrans("аеорсухіјѕԁһԛԝАВЕКМНОРСТХІЈЅαοντρικ", "aeopcyxijsdhqwABEKMHOPCTXIJSaovtpik")


def lookalike(text):
    """Words that mix Latin letters with letters that only look Latin."""
    out = []
    for m in re.finditer(r"\w{3,}", text):
        w = m.group()
        kinds = {unicodedata.name(c, "?").split()[0] for c in w if c.isalpha()}
        if "LATIN" in kinds and kinds & {"CYRILLIC", "GREEK"}:
            out.append(Finding("look-alike letters", .5, f"{w} looks like {w.translate(LOOK)}", m.start()))
    return out
