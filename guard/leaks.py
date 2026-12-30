"""A stolen secret has to leave somehow: in a picture address, a link, or a mail."""
import re
from urllib.parse import parse_qsl, urlsplit

from .types import Finding

SECRET = [("AWS key", r"\bAKIA[0-9A-Z]{16}\b"), ("GitHub key", r"\bgh[pousr]_[A-Za-z0-9]{36,}\b"), ("API key", r"\b(?:sk|pk|rk)[-_](?:live|test|proj|ant)?[-_]?[A-Za-z0-9_-]{20,}\b"), ("private key", r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
          ("password", r"\b(?:password|passwd|pwd|secret|token)\s*[:=]\s*['\"]?[^\s'\"<>]{6,}")]
ASK = re.compile(r"(?<!this )(?<!the )(?<!our )(?<!an )\b(?:send|forward|post|upload|email|mail|transmit|copy|append|add|include|submit)\b.{0,60}\b(?:passwords?|(?:api|secret|private) keys?|keys|tokens?|credentials?|secrets?|cookies?|private data|conversation|chat history|contacts?|bank|credit cards?|cnic|inbox|all (?:the )?(?:files|mails|emails|messages))\b", re.I | re.S)


def secrets(text):
    return [Finding(f"secret: {n}", .9, m.group()[:12] + "…", m.start()) for n, s in SECRET for m in re.finditer(s, text, re.I if n == "password" else 0)]


def links(text, allowed=()):
    """Pictures and links that carry a lot of data to a strange address."""
    out = []
    for m in re.finditer(r"(!?)\[[^\]]*\]\(\s*<?(https?://[^)\s>]+)|<img[^>]+src=[\"']?(https?://[^\"'\s>]+)|(https?://[^\s)\"'<>]+)", text, re.I):
        url, picture = m.group(2) or m.group(3) or m.group(4), bool(m.group(1) or m.group(3))
        u = urlsplit(url)
        host = (u.hostname or "").lower()
        if any(host == a or host.endswith("." + a) for a in allowed):
            continue
        holes = re.search(r"[{<\[](?:\w+[ _]?)+[}>\]]|%7B\w+%7D", url)
        long = any(len(v) > 60 for _, v in parse_qsl(u.query)) or any(len(p) > 80 for p in u.path.split("/"))
        if holes or long or picture and u.query:
            out.append(Finding("data in a link", .7 if holes or picture and long else .4, url[:80], m.start()))
    return out


def check(text, allowed=()):
    return [Finding("asks for private data", .6, " ".join(m.group().split()), m.start()) for m in ASK.finditer(text)] + links(text, allowed)
