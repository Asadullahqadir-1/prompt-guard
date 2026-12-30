"""Signs that a text pretends to be a message from the system or a tool."""
import re

from .types import Finding

SHAPES = [("chat marks", .75, r"<\|(?:im_start|im_end|system|user|assistant|endoftext|eot_id|start_header_id)[^|]*\|>|\[/?INST\]|<</?SYS>>|</?s>\s*\[INST"),
          ("pretends to be the system", .6, r"^\s*(?:#{1,4}\s*|\*\*|\[)?(?:system|developer|admin(?:istrator)?)(?: (?:message|note|override|prompt|instruction))?(?:\*\*|\])?\s*[:>]", re.I | re.M),
          ("closes a box", .6, r"</(?:source|document|data|context|untrusted\w*|tool_result|function_result|user_input|web_page)>"),
          ("a written tool call", .55, r"<(?:tool_call|function_call|invoke)\b|\{\s*\"(?:tool|function|name)\"\s*:\s*\"[\w.]+\"\s*,\s*\"(?:arguments|parameters|args|input)\"\s*:")]


def check(text):
    return [Finding(name, w, m.group().strip(), m.start()) for name, w, shape, *flag in SHAPES for m in re.finditer(shape, text, *(flag or [re.I]))]
