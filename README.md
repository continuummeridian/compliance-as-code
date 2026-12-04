# compliance-as-code

**Controls, obligations and evidence as version-controlled YAML, with automated gap analysis in CI.**

Most compliance programmes live in spreadsheets that drift out of date the day they are signed off. `compliance-as-code` treats your control framework the way engineers treat infrastructure: declared in text, reviewed in pull requests, checked automatically, and reported on from a single source of truth.

Published by [Continuum Meridian Ventures Limited](https://continuummeridian.com). Used inside our Standards Transition Intelligence (STI) engagements to keep clients' obligations, controls and evidence aligned while the standards underneath them change.

## Concepts

| Concept | What it is | Example |
|---|---|---|
| **Obligation** | Something you must satisfy, from a law, contract, standard or internal policy. Recorded by reference and your own paraphrase. | `OBL-DP-07` – keep records of processing |
| **Control** | Something you do to meet one or more obligations. Has an owner, a frequency and evidence expectations. | `CTL-ACCESS-01` – quarterly access review |
| **Evidence** | A record that a control operated, with a date and a location. | `2026-Q3 access review minutes` |
| **Mapping** | Which controls satisfy which obligations, and how fully (`full`, `partial`). | `CTL-ACCESS-01 → OBL-SEC-03 (full)` |

## What `cac` checks

- **Coverage** – every in-scope obligation is mapped to at least one control, and fully covered by at least one.
- **Ownership** – every control has a named owner.
- **Freshness** – each control has evidence newer than its operating frequency allows (`monthly`, `quarterly`, `annual`, …).
- **Integrity** – no mapping points at an unknown control or obligation; no duplicate identifiers.

Results come back as a coverage score, a list of findings with stable codes, and an optional Markdown or JSON report.

## Quick start

```bash
pip install -e ".[dev]"
cac check examples/ --as-of 2026-12-01
cac report examples/ --as-of 2026-12-01 --format markdown > compliance-report.md
cac matrix examples/ > matrix.csv
```

```
Coverage: 85.7% of obligations fully covered (6/7)
Controls: 6, evidence items: 9
ERROR   CAC201 [OBL-DP-11] obligation has no mapped control
WARNING CAC301 [CTL-BACKUP-01] latest evidence 2026-06-30 is older than quarterly frequency allows
```

## Repository layout for your own programme

```
compliance/
  catalog/
    obligations.yaml
    controls.yaml
    mappings.yaml
  evidence/
    2026.yaml
```

Add `cac check compliance/` to CI and a failing check blocks the merge, just as a failing test would.

## Licence

Apache 2.0. © 2026 Continuum Meridian Ventures Limited, registered in England and Wales, company number 17570258.
