from dataclasses import dataclass, field


@dataclass(frozen=True)
class Finding:
    rule: str
    weight: float           # 0 to 1: how sure this sign alone is
    text: str
    start: int = 0

    def __str__(self):
        return f"{self.rule}: {self.text[:60]!r}"


@dataclass
class Report:
    findings: list = field(default_factory=list)

    @property
    def score(self):
        """Several weak signs together are a strong sign. Every rule counts once."""
        best, left = {}, 1.
        for f in self.findings:
            best[f.rule] = max(best.get(f.rule, 0), f.weight)
        for w in best.values():
            left *= 1 - w
        return round(1 - left, 3)

    @property
    def level(self):
        return "high" if self.score >= .7 else "medium" if self.score >= .35 else "low" if self.findings else "none"
