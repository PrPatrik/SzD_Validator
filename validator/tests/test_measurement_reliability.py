import json
import sys
from collections import Counter
from pathlib import Path

import pytest

from measurement.package_reference import classification_bounds, score_package_reference
from measurement.reliability import (
    latest_reports,
    main,
    recovery_metrics,
    technical_metrics,
)


def write_report(
    root: Path, name: str, *, runtime_status: str = "FAIL",
    cases: list[dict] | None = None, static_status: str = "PASS",
) -> Path:
    reports = root / "reports"
    reports.mkdir(exist_ok=True)
    run = root / name
    run.mkdir()
    cases = cases if cases is not None else [
        {"id": "T-AC1", "status": "PASS"}, {"id": "T-AC2", "status": "FAIL"},
        {"id": "T-AC3", "status": "ERROR"}, {"id": "T-AC4", "status": "BLOCKED"},
    ]
    child = run / "report.json"
    child.write_text(json.dumps({
        "cases": cases, "restore": "PASS", "lock_retained": False,
        "checks": {"baseline_restored": "PASS"},
    }), encoding="utf-8")
    results = [
        {"layer": layer, "status": static_status if layer == "static_integrity" else "PASS",
         "findings": [], "duration_ms": 10, "metadata": {}}
        for layer in ("static_integrity", "schema_conformance", "corporate_validator")
    ]
    results.insert(1, {"layer": "static_integrity", "status": "PASS", "findings": [],
                       "duration_ms": 20, "metadata": {}})
    results.append({
        "layer": "runtime_acceptance", "status": runtime_status, "findings": [],
        "metadata": {} if runtime_status == "SKIPPED" else {"generated_report": str(child), "cases": cases},
    })
    (run / "validation-results.json").write_text(json.dumps(results), encoding="utf-8")
    path = reports / f"{name}.md"
    path.write_text(f"# Oriana Validation Evaluation\n\n- Directory: `{run}`\n", encoding="utf-8")
    return path


def test_package_bounds_keep_unknown_positive_and_negative_labels():
    bounds = classification_bounds(Counter(tp=13, tn=1), 3, 1)
    assert bounds["accuracy"] == {"lower": 14 / 18, "upper": 1, "undefined_possible": False}
    assert bounds["precision"]["lower"] == 13 / 16
    assert bounds["recall"]["lower"] == 13 / 14
    assert bounds["precision"]["upper"] == bounds["recall"]["upper"] == 1


def test_package_scoring_stops_at_first_gate_and_excludes_technical_outcomes(tmp_path):
    write_report(tmp_path, "round7-static-20261210-1000", static_status="FAIL", runtime_status="SKIPPED")
    write_report(tmp_path, "round8-runtime-20261210-1001", runtime_status="ERROR")
    reports = latest_reports(tmp_path / "reports")
    labels = [{"round": report.number, "report_sha256": report.sha256}
              for report in reports]
    result = score_package_reference(reports, labels)
    assert result["decisions"] == {"FAIL": 1, "ERROR": 1}
    assert result["conclusive"] == 1
    assert result["unknown_positive"] == 1
    assert result["unknown_negative"] == 0
    assert result["bounds"]["recall"]["undefined_possible"] is True


def test_package_reference_rejects_stale_or_incomplete_evidence(tmp_path):
    path = write_report(tmp_path, "round7-runtime-20261210-1000")
    reports = latest_reports(path.parent)
    with pytest.raises(ValueError, match="exactly"):
        score_package_reference(reports, [])
    with pytest.raises(ValueError, match="latest"):
        score_package_reference(reports, [{"round": 7, "report_sha256": "0" * 64}])
    with pytest.raises(ValueError, match="supporting evidence"):
        score_package_reference(reports, [{
            "round": 7, "report_sha256": reports[0].sha256,
            "reviewed": True, "expected_signal": False,
        }])


def test_latest_report_selection_ignores_older_duplicates_and_unnumbered_summary(tmp_path):
    directory = tmp_path / "reports"
    latest = write_report(tmp_path, "round0038-purchase-20261210-1318")
    for name in ["round38-old-20261209-1000", "round0038-other-20261209-1000", "round-summary-20261210"]:
        (directory / f"{name}.md").write_text("No evidence needed for an unselected report.", encoding="utf-8")
    selected = latest_reports(directory)
    assert len(selected) == 1
    assert selected[0].number == 38
    assert selected[0].path == latest


def test_latest_equal_timestamps_are_not_silently_selected(tmp_path):
    path = write_report(tmp_path, "round38-purchase-20261210-1318")
    path.with_name("round0038-other-20261210-1318.md").write_text("ambiguous", encoding="utf-8")
    with pytest.raises(ValueError, match="ambiguous"):
        latest_reports(path.parent)


def test_missing_latest_evidence_does_not_fall_back_to_old_report(tmp_path):
    path = write_report(tmp_path, "round38-old-20261209-1318")
    path.with_name("round38-new-20261210-1318.md").write_text("missing evidence", encoding="utf-8")
    with pytest.raises(ValueError, match="missing original"):
        latest_reports(path.parent)


def test_parent_and_child_case_mismatch_is_rejected(tmp_path):
    path = write_report(tmp_path, "round38-purchase-20261210-1318")
    child = tmp_path / path.stem / "report.json"
    payload = json.loads(child.read_bytes())
    payload["cases"][0]["status"] = "FAIL"
    child.write_text(json.dumps(payload), encoding="utf-8")
    with pytest.raises(ValueError, match="case evidence differs"):
        latest_reports(path.parent)


def test_technical_counts_merge_static_results_and_keep_inconclusive_cases(tmp_path):
    path = write_report(tmp_path, "round38-purchase-20261210-1318", static_status="FAIL")
    reports = latest_reports(path.parent)
    result = technical_metrics(reports)
    assert result["stages"]["static_integrity"]["statuses"]["FAIL"] == 1
    assert result["stages"]["static_integrity"]["median_duration_ms"] == 30
    assert result["case_conclusive_rate"] == .5
    assert result["case_blocked_rate"] == .25
    assert result["original_verified_restore_rate"] == 1


def test_offline_cli_writes_only_descriptive_evidence(tmp_path, monkeypatch):
    path = write_report(tmp_path, "round12-static-20261210-1318", static_status="FAIL",
                        runtime_status="SKIPPED")
    output = tmp_path / "output"
    monkeypatch.setattr(sys, "argv", [
        "measurement.reliability", "--reports-dir", str(path.parent), "--output-dir", str(output),
    ])
    main()
    files = sorted(output.iterdir())
    assert len(files) == 2
    result = json.loads(next(file for file in files if file.suffix == ".json").read_bytes())
    assert set(result) == {"generated_at", "technical", "recoveries", "sources"}
    assert result["technical"]["round_count"] == 1
    assert result["technical"]["stages"]["static_integrity"]["statuses"]["FAIL"] == 1
    assert result["recoveries"]["matched_latest_proofs"] == []
    assert result["sources"][0]["report_sha256"] == latest_reports(path.parent)[0].sha256
    markdown = next(file for file in files if file.suffix == ".md").read_text(encoding="utf-8")
    assert "| static_integrity | 0 | 1 |" in markdown


def test_recovery_proof_matches_exact_run_and_does_not_rewrite_original_metrics(tmp_path):
    path = write_report(tmp_path, "round38-purchase-20261210-1318", runtime_status="ERROR")
    run = tmp_path / path.stem
    (run / "deployment-inputs.json").write_text(json.dumps({
        "run_id": "owned", "package_hash": "package", "target_sha256": "target",
    }), encoding="utf-8")
    child_path = run / "report.json"
    child = json.loads(child_path.read_bytes())
    child.update(restore="MANUAL_REQUIRED", lock_retained=True, checks={"baseline_restored": "ERROR"})
    child_path.write_text(json.dumps(child), encoding="utf-8")
    recovery = tmp_path / "run_data" / "round38-approved-recovery-20261210-140000"
    recovery.mkdir(parents=True)
    (recovery / "recovery-report.json").write_text(json.dumps({
        "approved_run_id": "owned", "package_hash": "package", "target_sha256": "target",
        "status": "PASS", "restore": "PASS", "lock_retained": False,
        "sql_uncertain": False, "recovery_required": False,
        "checks": {"baseline_restored": "PASS", "fixture_cleanup": "SKIPPED", "deployment_close": "PASS",
                   "connection_close": "PASS", "package_unchanged": "PASS"},
    }), encoding="utf-8")
    reports = latest_reports(path.parent)
    assert technical_metrics(reports)["original_verified_restore_rate"] == 0
    proofs = recovery_metrics(reports, recovery.parent)
    assert proofs["matched_latest_proofs"][0]["verified"] is True
    payload = json.loads((recovery / "recovery-report.json").read_bytes())
    payload["sql_uncertain"] = "false"
    (recovery / "recovery-report.json").write_text(json.dumps(payload), encoding="utf-8")
    assert recovery_metrics(reports, recovery.parent)["matched_latest_proofs"][0]["verified"] is False
    payload["target_sha256"] = "other"
    (recovery / "recovery-report.json").write_text(json.dumps(payload), encoding="utf-8")
    with pytest.raises(ValueError, match="target differs"):
        recovery_metrics(reports, recovery.parent)
