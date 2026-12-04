from datetime import date
from pathlib import Path

import pytest

from cac import Catalog, CatalogError, Frequency, load_dir, run_checks
from cac.cli import main
from cac.loader import merge
from cac.report import matrix_csv, to_json, to_markdown

EX = Path(__file__).resolve().parents[1] / "examples"
AS_OF = date(2026, 12, 1)


@pytest.fixture()
def loaded():
    return load_dir(EX)


def codes(res):
    return {(f.code, f.subject) for f in res.findings}


def test_loads_example(loaded):
    cat, dupes = loaded
    assert dupes == []
    assert len(cat.obligations) == 8
    assert len(cat.controls) == 6
    assert len(cat.evidence) == 9
    # list-form mapping expands to one Mapping per obligation
    assert sum(1 for m in cat.mappings if m.control == "CTL-ACCESS-01") == 2


def test_coverage_numbers(loaded):
    cat, d = loaded
    res = run_checks(cat, AS_OF, d)
    assert res.obligations_in_scope == 7
    assert res.obligations_fully_covered == 6
    assert res.coverage == 85.7
    assert not res.passed  # OBL-DP-11 has no control


def test_expected_findings(loaded):
    cat, d = loaded
    c = codes(run_checks(cat, AS_OF, d))
    assert ("CAC201", "OBL-DP-11") in c
    assert ("CAC301", "CTL-BACKUP-01") in c  # last restore test June
    assert ("CAC301", "CTL-ROPA-01") not in c  # semiannual: July is fine in December
    assert not any(code == "CAC301" and s == "CTL-QA-01" for code, s in c)  # event-driven


def test_out_of_scope_ignored(loaded):
    cat, d = loaded
    assert ("CAC201", "OBL-OLD-09") not in codes(run_checks(cat, AS_OF, d))


def test_frequency_max_age():
    assert Frequency.QUARTERLY.max_age.days == 100
    assert Frequency.EVENT.max_age is None


def test_integrity_checks():
    cat = Catalog()
    merge(
        cat,
        {
            "controls": [{"id": "C1", "title": "x"}],
            "mappings": [{"control": "C1", "obligation": "NOPE"}, {"control": "GHOST", "obligation": "NOPE"}],
            "evidence": [
                {"control": "GHOST", "collected": "2026-01-01"},
                {"control": "C1", "collected": "2030-01-01"},
            ],
        },
        "t",
    )
    c = {f.code for f in run_checks(cat, AS_OF).findings}
    assert {"CAC102", "CAC103", "CAC104", "CAC105", "CAC203"} <= c


def test_duplicate_ids_reported():
    cat = Catalog()
    d = merge(cat, {"controls": [{"id": "C1"}, {"id": "C1"}]}, "t")
    res = run_checks(cat, AS_OF, d)
    assert any(f.code == "CAC101" for f in res.findings)


def test_bad_frequency():
    with pytest.raises(CatalogError, match="not one of"):
        merge(Catalog(), {"controls": [{"id": "C1", "frequency": "fortnightly"}]}, "t")


def test_missing_path(tmp_path):
    with pytest.raises(CatalogError):
        load_dir(tmp_path / "missing")


def test_reports(loaded):
    cat, d = loaded
    res = run_checks(cat, AS_OF, d)
    md = to_markdown(cat, res)
    assert "**Result: FAIL**" in md and "OBL-DP-11" in md
    assert '"coverage_percent": 85.7' in to_json(res)
    rows = matrix_csv(cat).splitlines()
    assert rows[0].startswith("obligation,source,reference,CTL-ACCEPT-01")
    assert any(r.startswith("OBL-DP-01") and ",F," in r and ",P" in r for r in rows)


def test_cli_check_fails_on_gap(capsys):
    assert main(["check", str(EX), "--as-of", "2026-12-01"]) == 1
    out = capsys.readouterr().out
    assert "Coverage: 85.7%" in out


def test_cli_min_coverage(capsys, tmp_path):
    f = tmp_path / "c.yaml"
    f.write_text(
        "obligations: [{id: O1}]\ncontrols: [{id: C1, owner: me, frequency: event}]\n"
        "mappings: [{control: C1, obligation: O1}]\n"
    )
    assert main(["check", str(tmp_path), "--as-of", "2026-12-01"]) == 0
    assert main(["check", str(tmp_path), "--min-coverage", "100"]) == 0


def test_cli_report_and_matrix(capsys):
    assert main(["report", str(EX), "--as-of", "2026-12-01"]) == 0
    assert "Compliance status report" in capsys.readouterr().out
    assert main(["matrix", str(EX)]) == 0
