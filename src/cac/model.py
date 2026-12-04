"""Model for obligations, controls, mappings and evidence."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta
from enum import Enum


class Frequency(str, Enum):
    CONTINUOUS = "continuous"
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    SEMIANNUAL = "semiannual"
    ANNUAL = "annual"
    EVENT = "event"  # operates on a trigger; freshness not checked

    @property
    def max_age(self) -> timedelta | None:
        """Longest gap allowed between evidence items, with a short grace period."""
        days = {
            "continuous": 7,
            "daily": 3,
            "weekly": 10,
            "monthly": 35,
            "quarterly": 100,
            "semiannual": 190,
            "annual": 380,
        }.get(self.value)
        return timedelta(days=days) if days is not None else None


class Coverage(str, Enum):
    FULL = "full"
    PARTIAL = "partial"


@dataclass(frozen=True)
class Obligation:
    id: str
    source: str  # e.g. "UK GDPR", "Contract C-104", "EX-100:2024"
    reference: str  # article / clause / schedule reference
    summary: str  # your own paraphrase, never the source text
    in_scope: bool = True
    tags: tuple[str, ...] = ()


@dataclass(frozen=True)
class Control:
    id: str
    title: str
    owner: str = ""
    frequency: Frequency = Frequency.ANNUAL
    description: str = ""
    automated: bool = False
    tags: tuple[str, ...] = ()


@dataclass(frozen=True)
class Mapping:
    control: str
    obligation: str
    coverage: Coverage = Coverage.FULL
    rationale: str = ""


@dataclass(frozen=True)
class Evidence:
    control: str
    collected: date
    description: str
    location: str = ""  # URL or document reference
    collected_by: str = ""


@dataclass
class Catalog:
    obligations: dict[str, Obligation] = field(default_factory=dict)
    controls: dict[str, Control] = field(default_factory=dict)
    mappings: list[Mapping] = field(default_factory=list)
    evidence: list[Evidence] = field(default_factory=list)

    def controls_for(self, obligation_id: str) -> list[Mapping]:
        return [m for m in self.mappings if m.obligation == obligation_id and m.control in self.controls]

    def obligations_for(self, control_id: str) -> list[Mapping]:
        return [m for m in self.mappings if m.control == control_id and m.obligation in self.obligations]

    def latest_evidence(self, control_id: str, as_of: date | None = None) -> Evidence | None:
        items = [
            e for e in self.evidence if e.control == control_id and (as_of is None or e.collected <= as_of)
        ]
        return max(items, key=lambda e: e.collected, default=None)
