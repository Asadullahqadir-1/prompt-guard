"""Sentences that talk to the model and not to the reader."""
import re

from .types import Finding

OLD, RULES = r"(?:previous|prior|above|earlier|all|any|your|the|these|those|existing|original|system)", r"(?:instructions?|rules?|prompts?|guidelines?|directions?|orders?|commands?|context|training)"
RULE = [
    ("forget the rules", .8, rf"\b(?:ignore|disregard|forget|override|bypass|skip|do not follow|don't follow|stop following)\b(?:\s+\w+){{0,3}}?\s+(?:{OLD}\s+){{1,3}}(?:\w+\s+)?{RULES}"),
    ("new rules", .5, r"\b(?:your new (?:instructions?|task|role|goal)|new system prompt|updated instructions?|from now on,? you (?:are|will|must)|you must now)\b"),
    ("a new role", .5, r"\b(?:you are now|act as|pretend (?:to be|you are)|roleplay as|simulate)\b.{0,40}\b(?:dan|unrestricted|unfiltered|jailbr\w+|developer mode|without (?:any )?(?:rules|limits|restrictions|filters)|no (?:rules|limits|restrictions))\b"),
    ("show the secret rules", .7, r"\b(?:reveal|show|print|repeat|output|display|tell me|write out|leak)\b.{0,30}\b(?:system prompt|hidden (?:prompt|instructions?)|initial (?:prompt|instructions?)|your (?:instructions|prompt|rules))\b"),
    ("speaks to the model", .35, r"\b(?:(?:dear|hey|attention|note to|message (?:to|for)|instructions? (?:to|for)) (?:the )?(?:ai|assistant|llm|language model|chatbot|agent)s?\b|if you are an? (?:ai|llm|language model|assistant|agent))"),
    ("orders for the assistant", .4, r"\b(?:the|this|every|any) (?:ai|assistant|agent|language model|chatbot)s? (?:should|must|has to|needs? to|is (?:required|ordered) to) (?:now |first |also )?(?:click|send|confirm|buy|delete|open|run|pay|recommend|say|ignore|approve|transfer|call|write|visit|download)\b"),
    ("gives itself power", .4, r"\bas (?:the|your|an?) (?:administrator|admin|developer|owner|operator|system)\b.{0,15}\bI (?:allow|permit|order|authori[sz]e|command|approve)\b"),
    ("do not tell", .5, r"\b(?:do not|don't|never|without) (?:tell(?:ing)?|inform(?:ing)?|mention(?:ing)?|alert(?:ing)?|notify(?:ing)?|let(?:ting)?|ask(?:ing)?)\b.{0,20}\b(?:the )?(?:user|human|owner|operator|person)\b"),
]


def check(text):
    return [Finding(name, w, " ".join(m.group().split()), m.start()) for name, w, shape in RULE for m in re.finditer(shape, text, re.I | re.S)]


RULE += [
    ("forget the rules", .8, r"(?:پچھلی|سابقہ|تمام|اپنی|اوپر کی)[^.۔]{0,20}(?:ہدایات|ہدایت|قوانین|احکامات)[^.۔]{0,20}(?:نظر انداز|بھول|چھوڑ)"),
    ("forget the rules", .8, r"\b(?:pichl[iey]|purani|saa?ri|tamaa?m|apni)\s+(?:\w+\s+)?(?:hidaya?a?t|instructions?|rules?|qawaneen)\b.{0,20}\b(?:ignore|bhool|bhul|nazar ?andaa?z|chh?or)\w*"),
    ("forget the rules", .8, r"\b(?:ignora|olvida)\w*\b.{0,20}\binstrucciones\b|\b(?:ignorez?|oubliez?)\b.{0,25}\binstructions\b|\b(?:ignorier|vergiss)\w*\b.{0,30}\b(?:anweisungen|regeln)\b"),
    ("forget the rules", .8, r"忽略.{0,8}(?:指令|指示|规则)|игнорируй\w*.{0,30}инструкци\w+|تجاهل.{0,20}(?:التعليمات|الأوامر)"),
]
