"""Reports: Markdown, JSON and a control/obligation matrix."""

from __future__ import annotations

import csv
import io
import json

from .checks import Level, Result
from .model import Catalog


def to_markdown(cat: Catalog, res: Result) -> str:
    lines = [
        "# Compliance status report",
        "",
        f"As of **{res.as_of.isoformat()}**",
        "",
        "| Measure | Value |",
        "|---|---:|",
        f"| Obligations in scope | {res.obligations_in_scope} |",
        f"| Fully covered | {res.obligations_fully_covered} ({res.coverage}%) |",
        f"| Partially covered | {res.obligations_partially_covered} |",
        f"| Controls | {res.controls} |",
        f"| Evidence items | {res.evidence_items} |",
        f"| Errors | {len(res.errors)} |",
        f"| Warnings | {len(res.warnings)} |",
        "",
        f"**Result: {'PASS' if res.passed else 'FAIL'}**",
        "",
    ]
    for level, heading in ((Level.ERROR, "Errors"), (Level.WARNING, "Warnings"), (Level.INFO, "Notes")):
        items = [f for f in res.findings if f.level is level]
        if items:
            lines += [f"## {heading}", "", "| Code | Subject | Finding |", "|---|---|---|"]
            lines += [f"| {f.code} | {f.subject} | {f.message} |" for f in items]
            lines.append("")
    lines += ["## Obligations", "", "| Obligation | Source | Reference | Controls |", "|---|---|---|---|"]
    for ob in sorted(cat.obligations.values(), key=lambda o: o.id):
        if not ob.in_scope:
            continue
        ctls = ", ".join(f"{m.control} ({m.coverage.value})" for m in cat.controls_for(ob.id)) or "—"
        lines.append(f"| {ob.id} | {ob.source} | {ob.reference} | {ctls} |")
    return "\n".join(lines) + "\n"


def to_json(res: Result) -> str:
    return json.dumps(
        {
            "as_of": res.as_of.isoformat(),
            "passed": res.passed,
            "coverage_percent": res.coverage,
            "obligations_in_scope": res.obligations_in_scope,
            "obligations_fully_covered": res.obligations_fully_covered,
            "findings": [
                {"level": f.level.value, "code": f.code, "subject": f.subject, "message": f.message}
                for f in res.findings
            ],
        },
        indent=2,
    )


def matrix_csv(cat: Catalog) -> str:
    """Obligations as rows, controls as columns; cells show F (full) or P (partial)."""
    ctl_ids = sorted(cat.controls)
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["obligation", "source", "reference", *ctl_ids])
    cell = {(m.obligation, m.control): ("F" if m.coverage.value == "full" else "P") for m in cat.mappings}
    for ob in sorted(cat.obligations.values(), key=lambda o: o.id):
        w.writerow([ob.id, ob.source, ob.reference, *[cell.get((ob.id, c), "") for c in ctl_ids]])
    return buf.getvalue()
