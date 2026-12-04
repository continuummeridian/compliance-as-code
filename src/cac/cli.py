"""``cac`` command-line interface."""

from __future__ import annotations

import argparse
import sys
from datetime import date

from . import __version__
from .checks import Level, run_checks
from .loader import CatalogError, load_dir
from .report import matrix_csv, to_json, to_markdown


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="cac", description="Compliance as code: check and report.")
    p.add_argument("--version", action="version", version=f"compliance-as-code {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name, hlp in (
        ("check", "run gap analysis"),
        ("report", "write a status report"),
        ("matrix", "control/obligation matrix as CSV"),
    ):
        s = sub.add_parser(name, help=hlp)
        s.add_argument("path", help="directory (or single file) containing the catalogue")
        s.add_argument("--as-of", type=date.fromisoformat, default=None)
        if name == "check":
            s.add_argument("--fail-on-warning", action="store_true")
            s.add_argument("--min-coverage", type=float, default=None, help="fail below this %% coverage")
        if name == "report":
            s.add_argument("--format", choices=["markdown", "json"], default="markdown")
    args = p.parse_args(argv)

    try:
        cat, dupes = load_dir(args.path)
    except CatalogError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.cmd == "matrix":
        sys.stdout.write(matrix_csv(cat))
        return 0

    res = run_checks(cat, args.as_of or date.today(), dupes)

    if args.cmd == "report":
        sys.stdout.write(to_markdown(cat, res) if args.format == "markdown" else to_json(res) + "\n")
        return 0

    print(
        f"Coverage: {res.coverage}% of obligations fully covered "
        f"({res.obligations_fully_covered}/{res.obligations_in_scope})"
    )
    print(f"Controls: {res.controls}, evidence items: {res.evidence_items}")
    for f in res.findings:
        if f.level is not Level.INFO:
            print(f)
    failed = not res.passed
    if args.fail_on_warning and res.warnings:
        failed = True
    if args.min_coverage is not None and res.coverage < args.min_coverage:
        print(f"coverage {res.coverage}% is below the required {args.min_coverage}%")
        failed = True
    return 1 if failed else 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
