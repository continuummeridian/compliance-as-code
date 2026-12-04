"""Load a catalogue from a directory of YAML files.

Any ``*.yaml`` / ``*.yml`` file under the directory may contain any of the
top-level keys ``obligations``, ``controls``, ``mappings`` and ``evidence``;
files are merged. This lets teams split a large programme across files.
"""

from __future__ import annotations

from datetime import date, datetime
from pathlib import Path
from typing import Any

import yaml

from .model import Catalog, Control, Coverage, Evidence, Frequency, Mapping, Obligation


class CatalogError(ValueError):
    """The catalogue could not be loaded."""


def _date(v: Any, where: str) -> date:
    if isinstance(v, datetime):
        return v.date()
    if isinstance(v, date):
        return v
    try:
        return date.fromisoformat(str(v))
    except ValueError as exc:
        raise CatalogError(f"{where}: invalid date {v!r}") from exc


def _enum(cls, v, where):
    try:
        return cls(str(v).lower())
    except ValueError as exc:
        raise CatalogError(f"{where}: {v!r} not one of {[m.value for m in cls]}") from exc


def merge(cat: Catalog, data: dict[str, Any], origin: str) -> list[str]:
    """Merge one parsed document into ``cat``. Returns duplicate-id messages."""
    dupes: list[str] = []
    for i, o in enumerate(data.get("obligations", []) or []):
        w = f"{origin}:obligations[{i}]"
        if "id" not in o:
            raise CatalogError(f"{w}: missing id")
        if o["id"] in cat.obligations:
            dupes.append(f"obligation {o['id']} defined more than once ({w})")
        cat.obligations[o["id"]] = Obligation(
            id=o["id"],
            source=str(o.get("source", "")),
            reference=str(o.get("reference", "")),
            summary=str(o.get("summary", "")),
            in_scope=bool(o.get("in_scope", True)),
            tags=tuple(o.get("tags", []) or []),
        )
    for i, c in enumerate(data.get("controls", []) or []):
        w = f"{origin}:controls[{i}]"
        if "id" not in c:
            raise CatalogError(f"{w}: missing id")
        if c["id"] in cat.controls:
            dupes.append(f"control {c['id']} defined more than once ({w})")
        cat.controls[c["id"]] = Control(
            id=c["id"],
            title=str(c.get("title", c["id"])),
            owner=str(c.get("owner", "") or ""),
            frequency=_enum(Frequency, c.get("frequency", "annual"), w),
            description=str(c.get("description", "")),
            automated=bool(c.get("automated", False)),
            tags=tuple(c.get("tags", []) or []),
        )
    for i, m in enumerate(data.get("mappings", []) or []):
        w = f"{origin}:mappings[{i}]"
        try:
            ctl, obls = m["control"], m.get("obligations") or [m["obligation"]]
        except KeyError as exc:
            raise CatalogError(f"{w}: needs 'control' and 'obligation(s)'") from exc
        cov = _enum(Coverage, m.get("coverage", "full"), w)
        for ob in obls:
            rationale = str(m.get("rationale", ""))
            cat.mappings.append(Mapping(control=ctl, obligation=ob, coverage=cov, rationale=rationale))
    for i, e in enumerate(data.get("evidence", []) or []):
        w = f"{origin}:evidence[{i}]"
        if "control" not in e or "collected" not in e:
            raise CatalogError(f"{w}: needs 'control' and 'collected'")
        cat.evidence.append(
            Evidence(
                control=e["control"],
                collected=_date(e["collected"], w),
                description=str(e.get("description", "")),
                location=str(e.get("location", "")),
                collected_by=str(e.get("collected_by", "")),
            )
        )
    return dupes


def load_dir(path: str | Path) -> tuple[Catalog, list[str]]:
    root = Path(path)
    if not root.exists():
        raise CatalogError(f"path not found: {root}")
    files = [root] if root.is_file() else sorted(p for p in root.rglob("*") if p.suffix in (".yaml", ".yml"))
    if not files:
        raise CatalogError(f"no YAML files under {root}")
    cat = Catalog()
    dupes: list[str] = []
    for f in files:
        try:
            data = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
        except yaml.YAMLError as exc:
            raise CatalogError(f"{f}: {exc}") from exc
        dupes += merge(cat, data, str(f.relative_to(root.parent if root.is_file() else root)))
    return cat, dupes
