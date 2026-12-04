# Adopting compliance-as-code in a small team

1. **Start with obligations, not controls.** List the duties that genuinely
   apply to you — law, contracts, certifications, your own policies. Write a
   one-line paraphrase for each.
2. **Name an owner for every control.** An unowned control is a control that
   will quietly stop running.
3. **Map honestly.** Use `coverage: partial` when a control only addresses part
   of a duty. Partial coverage is visible in the report and that is the point.
4. **Pick realistic frequencies.** A quarterly control you actually run beats a
   monthly one you do not.
5. **Record evidence as you go.** A one-line entry with a link is enough.
6. **Gate in CI.** Run `cac check --min-coverage 90` on pull requests that touch
   the catalogue, and publish `cac report` on a schedule.
7. **Review the matrix quarterly** with whoever is accountable for risk.
