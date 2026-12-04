# Finding codes

| Code   | Level   | Meaning |
|--------|---------|---------|
| CAC101 | error   | Duplicate id across files |
| CAC102 | error   | Mapping refers to an unknown control |
| CAC103 | error   | Mapping refers to an unknown obligation |
| CAC104 | error   | Evidence refers to an unknown control |
| CAC105 | warning | Evidence dated after the as-of date |
| CAC201 | error   | In-scope obligation has no mapped control |
| CAC202 | warning | Obligation is only partially covered |
| CAC203 | error   | Control has no owner |
| CAC204 | info    | Control is not mapped to any obligation |
| CAC300 | warning | Periodic control has no evidence at all |
| CAC301 | warning | Latest evidence is older than the control's frequency allows |

`cac check` exits `1` when any error is present, or when warnings are present
and `--fail-on-warning` is set, or when coverage is below `--min-coverage`.
