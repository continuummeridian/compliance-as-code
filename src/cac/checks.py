"""Gap analysis: coverage, ownership, freshness and integrity checks."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from enum import Enum

from .model import Catalog, Coverage


class Level(str, Enum):
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


@dataclass(frozen=True)
class Finding:
    level: Level
    code: str
    subject: str
    message: str

    def __str__(self) -> str:
        return f"{self.level.value.upper():<7} {self.code} [{self.subject}] {self.message}"


@dataclass
class Result:
    as_of: date
    findings: list[Finding] = field(default_factory=list)
    obligations_in_scope: int = 0
    obligations_fully_covered: int = 0
    obligations_partially_covered: int = 0
    controls: int = 0
    evidence_items: int = 0

    @property
    def coverage(self) -> float:
        if self.obligations_in_scope == 0:
            return 100.0
        return round(100 * self.obligations_fully_covered / self.obligations_in_scope, 1)

    @property
    def errors(self) -> list[Finding]:
        return [f for f in self.findings if f.level is Level.ERROR]

    @property
    def warnings(self) -> list[Finding]:
        return [f for f in self.findings if f.level is Level.WARNING]

    @property
    def passed(self) -> bool:
        return not self.errors


def run_checks(cat: Catalog, as_of: date, duplicates: list[str] | None = None) -> Result:
    r = Result(as_of=as_of, controls=len(cat.controls), evidence_items=len(cat.evidence))
    add = r.findings.append

    # Integrity
    for msg in duplicates or []:
        add(Finding(Level.ERROR, "CAC101", "catalogue", msg))
    for m in cat.mappings:
        if m.control not in cat.controls:
            add(Finding(Level.ERROR, "CAC102", m.control, f"unknown control in mapping (→ {m.obligation})"))
        if m.obligation not in cat.obligations:
            add(
                Finding(Level.ERROR, "CAC103", m.obligation, f"unknown obligation in mapping (← {m.control})")
            )
    for e in cat.evidence:
        if e.control not in cat.controls:
            add(Finding(Level.ERROR, "CAC104", e.control, "evidence recorded against unknown control"))
        if e.collected > as_of:
            add(Finding(Level.WARNING, "CAC105", e.control, f"evidence dated in the future ({e.collected})"))

    # Coverage
    for ob in sorted(cat.obligations.values(), key=lambda o: o.id):
        if not ob.in_scope:
            continue
        r.obligations_in_scope += 1
        maps = cat.controls_for(ob.id)
        if not maps:
            add(Finding(Level.ERROR, "CAC201", ob.id, "obligation has no mapped control"))
        elif any(m.coverage is Coverage.FULL for m in maps):
            r.obligations_fully_covered += 1
        else:
            r.obligations_partially_covered += 1
            by = ", ".join(m.control for m in maps)
            add(Finding(Level.WARNING, "CAC202", ob.id, f"only partially covered by {by}"))

    # Ownership and orphans
    for c in sorted(cat.controls.values(), key=lambda c: c.id):
        if not c.owner:
            add(Finding(Level.ERROR, "CAC203", c.id, "control has no owner"))
        if not cat.obligations_for(c.id):
            add(Finding(Level.INFO, "CAC204", c.id, "control is not mapped to any obligation"))

    # Freshness
    for c in sorted(cat.controls.values(), key=lambda c: c.id):
        limit = c.frequency.max_age
        if limit is None:
            continue
        latest = cat.latest_evidence(c.id, as_of)
        if latest is None:
            add(Finding(Level.WARNING, "CAC300", c.id, "no evidence recorded"))
        elif as_of - latest.collected > limit:
            add(
                Finding(
                    Level.WARNING,
                    "CAC301",
                    c.id,
                    f"latest evidence {latest.collected} is older than {c.frequency.value} frequency allows",
                )
            )
    return r
