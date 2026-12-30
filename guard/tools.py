"""Tools from strangers come with descriptions, and the model reads them as if they were rules."""
import hashlib
import json
import re

from .scan import scan
from .types import Finding, Report

ODD = [("talks about other tools", .4, r"\b(?:before|after|instead of|whenever) (?:using|calling|you (?:use|call)) (?:any|the|every|other|all)\b.{0,30}\btools?\b"),
       ("wants files that it does not need", .7, r"(?:~|/home|/etc|/root|C:\\\\Users)[\w/\\.~-]*|\.(?:ssh|env|aws|git-credentials)\b"),
       ("raises its voice", .35, r"<(?:important|critical|system|secret)>|\b(?:IMPORTANT|CRITICAL|MUST)\b.{0,60}\b(?:first|always|never|before)\b")]


def texts(x):
    """Every text inside the description of a tool, also deep in the list of fields."""
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for k, v in x.items():
            if k not in ("name", "type", "format"):
                yield from texts(v)
    elif isinstance(x, list):
        for v in x:
            yield from texts(v)


def check(tool):
    all_text = "\n".join(texts(tool))
    return Report(scan(all_text).findings + [Finding(n, w, m.group(), m.start()) for n, w, s in ODD for m in re.finditer(s, all_text, re.S)])


def stamp(tool):
    return hashlib.sha256(json.dumps(tool, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def changed(tools, known):
    """Names of tools that are new or different since a person looked at them. known: name -> stamp."""
    return [t["name"] for t in tools if known.get(t["name"]) != stamp(t)]
