# Catalogue format

A catalogue is a directory of YAML files. `cac` reads every `*.yaml` / `*.yml`
file recursively and merges the top-level lists below. Splitting them across
files is optional; most teams keep one file per kind plus one evidence file per
year.

## `obligations`

| Field       | Required | Notes                                                        |
|-------------|----------|--------------------------------------------------------------|
| `id`        | yes      | Unique, stable. Convention: `OBL-<AREA>-<NN>`.                |
| `source`    | no       | Regulation, standard, contract or policy the duty comes from. |
| `reference` | no       | Clause / article within the source.                          |
| `summary`   | no       | **Your own paraphrase.** Do not paste licensed standard text. |
| `in_scope`  | no       | Default `true`. Out-of-scope obligations are kept for audit trail but excluded from coverage. |
| `tags`      | no       | Free-form list.                                              |

## `controls`

| Field         | Required | Notes                                                   |
|---------------|----------|---------------------------------------------------------|
| `id`          | yes      | Convention: `CTL-<TOPIC>-<NN>`.                         |
| `title`       | no       |                                                         |
| `owner`       | no*      | A missing owner raises `CAC203`.                        |
| `frequency`   | no       | `continuous`, `daily`, `weekly`, `monthly`, `quarterly`, `semiannual`, `annual`, `event`. Default `annual`. |
| `automated`   | no       | Boolean, informational.                                 |
| `description` | no       |                                                         |

Freshness windows include a grace period: continuous 7 days, daily 3, weekly 10,
monthly 35, quarterly 100, semiannual 190, annual 380. `event` controls are never stale.

## `mappings`

Either one obligation or a list:

```yaml
mappings:
  - control: CTL-ACCESS-01
    obligations: [OBL-SEC-03, OBL-DP-01]
    coverage: full          # or partial
    rationale: optional free text
```

An obligation counts as *covered* only when at least one `full` mapping exists.
Partial-only obligations raise `CAC202`.

## `evidence`

```yaml
evidence:
  - control: CTL-ACCESS-01
    collected: 2026-09-30
    description: Q3 access review sign-off
    location: drive://Compliance/Evidence/2026/Q3.pdf
```

Store *pointers* to evidence, not the evidence itself; keep personal data out
of the repository.
