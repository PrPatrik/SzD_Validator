"""Tests for fail-fast orchestration and independent evaluation grouping."""

import json
import subprocess
from dataclasses import replace
from pathlib import Path

import pytest

from oriana_codegen import cli
from oriana_codegen import evaluation as evaluation_module
from oriana_codegen.config import load_settings
from oriana_codegen.domain.models import ValidationLayer, ValidationResult, ValidationStatus
from oriana_codegen.evaluation import persist_evaluation
from oriana_codegen.validators import validation_chain
from oriana_codegen.validators.validation_chain import ValidationChain, ValidationChainConfig


def _result(layer: ValidationLayer, passed: bool = True) -> ValidationResult:
    return ValidationResult(
        layer=layer,
        status=ValidationStatus.PASS if passed else ValidationStatus.FAIL,
    )


@pytest.mark.parametrize("severities,expected", [
    ([], "NONE"), (["warning"], "WARNING"), (["error"], "ERROR"),
    (["warning", "error"], "ERROR"), (["error", "warning"], "ERROR"),
])
def test_report_artifact_severity_precedes_result(tmp_path, severities, expected):
    from oriana_codegen.domain.models import ValidationFinding
    from oriana_codegen.reporting import render_markdown_report

    (tmp_path / "DataDefinition_Test.xml").write_text(
        '<DataDefinition xmlns="http://effector.hu/schema/ns/datadefinition"/>', encoding="utf-8",
    )
    result = _result(ValidationLayer.SCHEMA_CONFORMANCE)
    result.findings = [ValidationFinding(
        layer=ValidationLayer.SCHEMA_CONFORMANCE, rule_id="TEST_FINDING", severity=severity,
        artifact="DataDefinition_Test", message="Test diagnostic",
    ) for severity in severities]
    report = render_markdown_report(tmp_path, [result])
    result_text = "no findings" if not severities else f"{len(severities)} finding{'s' if len(severities) != 1 else ''}"
    assert f"- Severity: **{expected}**\n- Result: **{result_text}**" in report


@pytest.mark.parametrize("status", ["SKIPPED", "BLOCKED", "ERROR"])
def test_report_runtime_without_cases_explains_absence(tmp_path, status):
    from oriana_codegen.reporting import render_markdown_report

    result = ValidationResult(layer=ValidationLayer.RUNTIME_ACCEPTANCE, status=status)
    report = render_markdown_report(tmp_path, [result])
    assert f"- Result: **{status}**" in report
    assert "No runtime test cases were reported." in report
    assert "| Criterion | Case | Result | Message |" not in report


def test_report_declarative_runtime_flattens_form_cases(tmp_path):
    from oriana_codegen.reporting import render_markdown_report

    result = ValidationResult(layer=ValidationLayer.RUNTIME_ACCEPTANCE, status="FAIL", metadata={
        "restore": "PASS", "close": "PASS", "cases": [
            {"id": "smoke", "criterion_id": "AC1", "status": "SMOKE_PASS"},
            {"status": "FAIL", "cases": [
                {"id": "form", "criterion_id": "AC2", "status": "FAIL"},
            ]},
        ],
    })
    report = render_markdown_report(tmp_path, [result])
    assert "- Connection closure: **PASS**" in report
    assert "PASS: 1, FAIL: 1" in report
    assert "| AC1 | smoke | PASS | - |" in report
    assert "| AC2 | form | FAIL | - |" in report
    assert result.metadata["cases"][0]["status"] == "SMOKE_PASS"


def test_run_paths_share_package_timestamp_and_never_overwrite(tmp_path):
    from datetime import datetime
    from unittest.mock import patch

    from oriana_codegen.reporting import allocate_run_paths

    with patch("oriana_codegen.reporting.datetime") as clock:
        clock.now.return_value = datetime(2026, 11, 18, 17, 38)
        first, data = allocate_run_paths(tmp_path / "round12-feedbackdesk", tmp_path / "reports", tmp_path / "run_data")
        first.write_text("original", encoding="utf-8")
        second, second_data = allocate_run_paths(tmp_path / "round12-feedbackdesk", tmp_path / "reports", tmp_path / "run_data")
    assert first.name == "round12-feedbackdesk-20261118-1738.md"
    assert data.name == first.stem
    assert second.name == "round12-feedbackdesk-20261118-1738-02.md"
    assert second_data.name == second.stem
    assert first.read_text(encoding="utf-8") == "original"
    with pytest.raises(ValueError):
        allocate_run_paths(tmp_path, tmp_path / "reports", tmp_path / "run_data")


def test_cli_saves_named_report_and_evidence_even_when_first_gate_fails(monkeypatch, tmp_path, capsys):
    package = tmp_path / "round12-feedbackdesk"
    package.mkdir()
    (package / "bad.sql").write_text("-- no SQL", encoding="utf-8")
    report_dir = tmp_path / "reports"
    runtime_root = tmp_path / "run_data" / "runtime"
    settings = replace(load_settings(), package_dir=package,
                       report_file=report_dir / "training_package_validation.md", runtime_output=runtime_root)
    monkeypatch.setattr(cli, "load_settings", lambda: settings)
    assert cli.main(["run", "--json"]) == 1
    payload = json.loads(capsys.readouterr().out)
    assert payload["results"][-1]["status"] == "SKIPPED"
    reports = list(report_dir.glob("round12-feedbackdesk-*.md"))
    assert len(reports) == 1
    data = runtime_root.parent / reports[0].stem
    assert (data / "validation-results.json").is_file()
    assert str(data / "runtime") in reports[0].read_text(encoding="utf-8")
    assert not (report_dir / "training_package_validation.md").exists()


def test_cli_shares_named_run_between_report_corporate_and_runtime(monkeypatch, tmp_path, capsys):
    from unittest.mock import MagicMock

    package = tmp_path / "round14-workshoplog"
    package.mkdir()
    settings = replace(load_settings(), package_dir=package,
                       report_file=tmp_path / "reports" / "old.md",
                       runtime_output=tmp_path / "run_data" / "runtime",
                       runtime_config=tmp_path / "runtime.json", runtime_test_file=tmp_path / "test.py")
    monkeypatch.setattr(cli, "load_settings", lambda: settings)
    factory = MagicMock()
    monkeypatch.setattr(cli, "GeneratedRuntimeRunner", factory)
    captures = {}

    class Chain:
        def __init__(self, config, runtime_runner=None):
            captures["config"] = config

        def run(self, package):
            return [_result(ValidationLayer.STATIC_INTEGRITY)]

        @staticmethod
        def passed(results):
            return True

    monkeypatch.setattr(cli, "ValidationChain", Chain)
    monkeypatch.setattr(cli, "SchemaConformanceValidator", MagicMock())
    schema = _result(ValidationLayer.SCHEMA_CONFORMANCE)
    cli.SchemaConformanceValidator.return_value.validate_package.return_value = schema
    assert cli.main(["run", "--json"]) == 0
    json.loads(capsys.readouterr().out)
    report = next((tmp_path / "reports").glob("*.md"))
    directory = tmp_path / "run_data" / report.stem
    assert factory.call_args.args[2] == directory / "runtime"
    assert captures["config"].validator_run_root == directory / "corporate"
    assert (directory / "validation-results.json").is_file()


@pytest.mark.parametrize("failed", ["static", "schema", "corporate", None])
def test_project_run_orders_all_stages_and_never_starts_runtime_after_failure(monkeypatch, tmp_path, capsys, failed):
    from unittest.mock import MagicMock
    package = tmp_path / "package"
    package.mkdir()
    (package / "BusinessObject_Test.xml").write_text(
        '<BusinessObject xmlns="http://effector.hu/schema/ns/businessobject"/>', encoding="utf-8",
    )
    settings = replace(
        load_settings(), package_dir=package, report_file=None,
        validator_exe=tmp_path / "Validator.exe", runtime_config=tmp_path / "runtime.json",
        runtime_test_file=tmp_path / "deploy_tests" / "generated.py", runtime_output=tmp_path / "runs",
    )
    monkeypatch.setattr(cli, "load_settings", lambda: settings)
    order = []

    def stage(name, layer):
        order.append(name)
        return _result(layer, name != failed)

    monkeypatch.setattr(validation_chain, "validate_static_integrity", lambda *args, **kwargs: stage("static", ValidationLayer.STATIC_INTEGRITY))
    monkeypatch.setattr(validation_chain, "validate_static_rules", lambda *args, **kwargs: stage("rules", ValidationLayer.STATIC_INTEGRITY))

    class Schema:
        def __init__(self, *args, **kwargs):
            pass

        def validate_package(self, *args, **kwargs):
            return stage("schema", ValidationLayer.SCHEMA_CONFORMANCE)

    class Corporate:
        def __init__(self, *args, **kwargs):
            pass

        def validate_package(self, *args, **kwargs):
            return stage("corporate", ValidationLayer.CORPORATE_VALIDATOR)

    monkeypatch.setattr(validation_chain, "SchemaConformanceValidator", Schema)
    monkeypatch.setattr(validation_chain, "CorporateValidator", Corporate)
    runtime = MagicMock(side_effect=lambda package: stage("runtime", ValidationLayer.RUNTIME_ACCEPTANCE))
    monkeypatch.setattr(cli, "GeneratedRuntimeRunner", MagicMock(return_value=runtime))
    assert cli.main(["run", "--json"]) == (0 if failed is None else 1)
    payload = json.loads(capsys.readouterr().out)
    assert order == {
        "static": ["static", "rules"],
        "schema": ["static", "rules", "schema"],
        "corporate": ["static", "rules", "schema", "corporate"],
        None: ["static", "rules", "schema", "corporate", "runtime"],
    }[failed]
    assert payload["results"][-1]["layer"] == "runtime_acceptance"
    assert payload["results"][-1]["status"] == ("PASS" if failed is None else "SKIPPED")
    if failed is None:
        runtime.assert_called_once_with(package)
    else:
        runtime.assert_not_called()


def test_missing_corporate_validator_is_explicit_configuration_failure(monkeypatch, tmp_path):
    monkeypatch.setattr(
        validation_chain,
        "validate_static_integrity",
        lambda package, **kwargs: _result(ValidationLayer.STATIC_INTEGRITY),
    )
    monkeypatch.setattr(
        validation_chain,
        "validate_static_rules",
        lambda package, **kwargs: _result(ValidationLayer.STATIC_INTEGRITY),
    )

    class FakeSchemaValidator:
        def __init__(self, *args, **kwargs):
            pass

        def validate_package(self, package, **kwargs):
            return _result(ValidationLayer.SCHEMA_CONFORMANCE)

    monkeypatch.setattr(validation_chain, "SchemaConformanceValidator", FakeSchemaValidator)

    results = ValidationChain(ValidationChainConfig(xsd_dir=tmp_path / "xsd")).run(tmp_path)

    assert results[-1].layer == ValidationLayer.CORPORATE_VALIDATOR
    assert not results[-1].passed
    assert results[-1].findings[0].rule_id == "CORPORATE_VALIDATOR_CONFIGURATION"
    assert results[-1].status == ValidationStatus.BLOCKED
    assert all(item.run_context == results[0].run_context for item in results)
    assert results[0].run_context.package_hash


def test_successful_chain_returns_results_without_runtime_acceptance(monkeypatch, tmp_path):
    monkeypatch.setattr(
        validation_chain,
        "validate_static_integrity",
        lambda package, **kwargs: _result(ValidationLayer.STATIC_INTEGRITY),
    )
    monkeypatch.setattr(
        validation_chain,
        "validate_static_rules",
        lambda package, **kwargs: _result(ValidationLayer.STATIC_INTEGRITY),
    )

    class FakeSchemaValidator:
        def __init__(self, *args, **kwargs):
            pass

        def validate_package(self, package, **kwargs):
            return _result(ValidationLayer.SCHEMA_CONFORMANCE)

    class FakeCorporateValidator:
        def __init__(self, *args, **kwargs):
            pass

        def validate_package(self, package, **kwargs):
            return _result(ValidationLayer.CORPORATE_VALIDATOR)

    monkeypatch.setattr(validation_chain, "SchemaConformanceValidator", FakeSchemaValidator)
    monkeypatch.setattr(validation_chain, "CorporateValidator", FakeCorporateValidator)

    results = ValidationChain(ValidationChainConfig(
        xsd_dir=tmp_path / "xsd",
        validator_exe=tmp_path / "Validator.exe",
    )).run(tmp_path)

    assert len(results) == 4
    assert all(result.status == ValidationStatus.PASS for result in results)
    assert all(result.run_context == results[0].run_context for result in results)


def test_sql_only_package_requires_explicit_chain_allowance(monkeypatch, tmp_path):
    package = tmp_path / "package"
    package.mkdir()
    (package / "table.sql").write_text("CREATE TABLE Example (Id int);", encoding="utf-8")
    monkeypatch.setattr(
        validation_chain,
        "validate_static_integrity",
        lambda package, **kwargs: _result(ValidationLayer.STATIC_INTEGRITY),
    )
    monkeypatch.setattr(
        validation_chain,
        "validate_static_rules",
        lambda package, **kwargs: _result(ValidationLayer.STATIC_INTEGRITY),
    )

    class FakeCorporateValidator:
        def __init__(self, *args, **kwargs):
            pass

        def validate_package(self, package, **kwargs):
            return _result(ValidationLayer.CORPORATE_VALIDATOR)

    monkeypatch.setattr(validation_chain, "CorporateValidator", FakeCorporateValidator)
    stopped = ValidationChain(ValidationChainConfig()).run(package)
    allowed_chain = ValidationChain(ValidationChainConfig(
        validator_exe=tmp_path / "Validator.exe",
        allow_sql_only=True,
    ))
    allowed = allowed_chain.run(package)

    assert stopped[2].status == ValidationStatus.SKIPPED
    assert stopped[3].status == ValidationStatus.SKIPPED
    assert not ValidationChain(ValidationChainConfig()).passed(stopped)
    assert allowed[2].status == ValidationStatus.SKIPPED
    assert allowed[3].status == ValidationStatus.PASS
    assert allowed_chain.passed(allowed)


def test_evaluation_files_are_grouped_by_layer_not_result_position(tmp_path):
    results = [
        _result(ValidationLayer.CORPORATE_VALIDATOR),
        _result(ValidationLayer.SCHEMA_CONFORMANCE),
        _result(ValidationLayer.STATIC_INTEGRITY),
        _result(ValidationLayer.STATIC_INTEGRITY),
    ]

    persist_evaluation(tmp_path, results)

    stage1 = json.loads((tmp_path / "stage1_static_integrity.json").read_text())
    stage2 = json.loads((tmp_path / "stage2_schema_conformance.json").read_text())
    stage3 = json.loads((tmp_path / "stage3_corporate_validator.json").read_text())
    assert len(stage1["results"]) == 2
    assert stage2["results"][0]["layer"] == "schema_conformance"
    assert stage3["results"][0]["layer"] == "corporate_validator"


def test_empty_and_incomplete_results_never_pass(tmp_path):
    chain = ValidationChain(ValidationChainConfig())
    assert not chain.passed([])
    assert not chain.passed([_result(ValidationLayer.STATIC_INTEGRITY)])
    assert not persist_evaluation(tmp_path, [])["passed"]
    assert not json.loads((tmp_path / "stage2_schema_conformance.json").read_text())["passed"]


@pytest.mark.parametrize("reason,accepted", [("NO_XML_ARTIFACTS", True), ("static gate failed", False), (None, False)])
def test_sql_skip_requires_exact_reason(reason, accepted):
    chain = ValidationChain(ValidationChainConfig(allow_sql_only=True))
    results = [
        _result(ValidationLayer.STATIC_INTEGRITY), _result(ValidationLayer.STATIC_INTEGRITY),
        ValidationResult(layer=ValidationLayer.SCHEMA_CONFORMANCE, status=ValidationStatus.SKIPPED,
                         metadata={"reason_code": reason, "xml_total": 0, "xml_checked": 0, "sql_total": 1}),
        _result(ValidationLayer.CORPORATE_VALIDATOR),
    ]
    assert chain.passed(results) == accepted


def test_requested_runtime_and_duplicate_results_are_required_correctly():
    results = [_result(ValidationLayer.STATIC_INTEGRITY), _result(ValidationLayer.STATIC_INTEGRITY),
               _result(ValidationLayer.SCHEMA_CONFORMANCE), _result(ValidationLayer.CORPORATE_VALIDATOR)]
    assert ValidationChain(ValidationChainConfig()).passed(results)
    assert not ValidationChain(ValidationChainConfig(run_runtime_acceptance=True)).passed(results)
    assert not ValidationChain(ValidationChainConfig()).passed(results + [results[-1]])


def test_cli_stage3_overrides_reach_evaluation_and_full_chain(monkeypatch, tmp_path):
    package = tmp_path / "package"
    package.mkdir()
    executable = tmp_path / "Validator.exe"
    config = tmp_path / "validatorsettings.json"
    dacpac = tmp_path / "schema.dacpac"
    log_root = tmp_path / "run-logs"
    base_settings = replace(load_settings(), report_file=None)
    monkeypatch.setattr(cli, "load_settings", lambda: base_settings)
    evaluation_capture = {}
    monkeypatch.setattr(
        cli,
        "run_first_three_stages",
        lambda package_path, settings: evaluation_capture.update(
            package=package_path, settings=settings
        ) or [],
    )
    monkeypatch.setattr(
        cli, "persist_evaluation",
        lambda output_dir, results: evaluation_capture.update(output_dir=output_dir) or {"passed": True},
    )

    common_args = [
        "validate", str(package), "--validator-exe", str(executable),
        "--validator-config", str(config), "--dacpac", str(dacpac),
        "--validator-timeout", "17", "--validator-log-root", str(log_root),
        "--build-manifest", str(tmp_path / "build-result.json"),
        "--xsd-dir", str(tmp_path / "custom-xsd"),
        "--baseline-dir", str(tmp_path / "custom-baseline"),
        "--allowed-external-reference", "BusinessObject_Custom",
        "--require-dacpac",
    ]
    assert cli.main([*common_args, "--stage", "evaluation"]) == 0
    assert evaluation_capture["output_dir"] == Path("reports")
    effective = evaluation_capture["settings"]
    assert effective.validator_exe == executable
    assert effective.validator_config == config
    assert effective.dacpac_dir == dacpac
    assert effective.validator_timeout == 17
    assert effective.validator_run_root == log_root
    assert effective.dacpac_required
    assert effective.build_manifest == tmp_path / "build-result.json"
    assert effective.xsd_dir == tmp_path / "custom-xsd"
    assert effective.baseline_dir == tmp_path / "custom-baseline"
    assert "BusinessObject_Custom" in effective.allowed_external_references

    chain_capture = {}

    class FakeValidationChain:
        def __init__(self, config, runtime_runner=None):
            chain_capture["config"] = config
            chain_capture["runtime_runner"] = runtime_runner

        def run(self, package_path):
            chain_capture["package"] = package_path
            return []

        @staticmethod
        def passed(results):
            return True

    monkeypatch.setattr(cli, "ValidationChain", FakeValidationChain)
    assert cli.main([*common_args, "--stage", "full_chain"]) == 0
    configured = chain_capture["config"]
    assert configured.validator_exe == executable
    assert configured.validator_config == config
    assert configured.dacpac_dir == dacpac
    assert configured.validator_timeout_seconds == 17
    assert configured.validator_run_root == log_root
    assert configured.dacpac_required
    assert configured.build_manifest == tmp_path / "build-result.json"
    assert configured.xsd_dir == tmp_path / "custom-xsd"
    assert configured.baseline_dir == tmp_path / "custom-baseline"
    assert "BusinessObject_Custom" in configured.allowed_external_references

    evaluation_capture.clear()
    assert cli.main([
        "validate", str(package), "--stage", "evaluation",
        "--validator-exe", str(executable), "--allow-missing-dacpac",
    ]) == 0
    assert not evaluation_capture["settings"].dacpac_required


def test_evaluation_passes_shared_run_context_and_corporate_config(monkeypatch, tmp_path):
    package = tmp_path / "package"
    package.mkdir()
    config_file = tmp_path / "validatorsettings.json"
    config_file.write_text("{}", encoding="utf-8")
    dacpac_dir = tmp_path / "dacpacs"
    dacpac_dir.mkdir()
    validator_exe = tmp_path / "Validator.exe"
    run_root = tmp_path / "runs"
    corporate_calls = {}

    monkeypatch.setattr(
        evaluation_module,
        "validate_static_integrity",
        lambda package, **kwargs: _result(ValidationLayer.STATIC_INTEGRITY),
    )
    monkeypatch.setattr(
        evaluation_module,
        "validate_static_rules",
        lambda package, **kwargs: _result(ValidationLayer.STATIC_INTEGRITY),
    )

    class FakeSchemaValidator:
        def __init__(self, *args, **kwargs):
            pass

        def validate_package(self, package, **kwargs):
            return _result(ValidationLayer.SCHEMA_CONFORMANCE)

    class FakeCorporateValidator:
        def __init__(self, *args, **kwargs):
            corporate_calls["args"] = args
            corporate_calls["kwargs"] = kwargs

        def validate_package(self, package, **kwargs):
            corporate_calls["run_context"] = kwargs["run_context"]
            return _result(ValidationLayer.CORPORATE_VALIDATOR)

    monkeypatch.setattr(evaluation_module, "SchemaConformanceValidator", FakeSchemaValidator)
    monkeypatch.setattr(evaluation_module, "CorporateValidator", FakeCorporateValidator)
    settings = replace(
        load_settings(),
        package_dir=package,
        xsd_dir=tmp_path / "xsd",
        baseline_dir=tmp_path / "baseline",
        validator_exe=validator_exe,
        validator_config=config_file,
        dacpac_dir=dacpac_dir,
        validator_timeout=17,
        validator_output_file=None,
        validator_run_root=run_root,
        dacpac_required=True,
        report_file=None,
    )

    results = evaluation_module.run_first_three_stages(package, settings)

    assert corporate_calls["args"][:5] == (
        validator_exe, config_file, 17, None, dacpac_dir
    )
    assert corporate_calls["kwargs"] == {
        "run_root": run_root,
        "dacpac_required": True,
        "dacpac_enabled": settings.dacpac_enabled,
        "build_manifest": settings.build_manifest,
    }
    assert corporate_calls["run_context"] == results[0].run_context
    assert all(result.run_context == results[0].run_context for result in results)
    assert results[0].run_context.effective_config["validator_run_root"] == str(run_root)
    assert results[0].run_context.effective_config["dacpac_required"]


def test_cli_preserves_corporate_run_context_and_evidence(monkeypatch, tmp_path, capsys):
    package = tmp_path / "package"
    package.mkdir()
    executable = tmp_path / "Validator.exe"
    executable.write_bytes(b"stub")
    log_root = tmp_path / "runs"
    settings = replace(
        load_settings(), validator_exe=executable, validator_config=None,
        dacpac_dir=None, validator_output_file=None, report_file=None,
    )
    monkeypatch.setattr(cli, "load_settings", lambda: settings)
    monkeypatch.setattr(
        "oriana_codegen.validators.stage3_corporate_validator.corporate_validator.subprocess.run",
        lambda *args, **kwargs: subprocess.CompletedProcess(
            args[0], 0, stdout=b"0 Error(s)\n", stderr=b""
        ),
    )
    assert cli.main([
        "validate", str(package), "--stage", "corporate_validator",
        "--validator-log-root", str(log_root), "--allow-missing-dacpac", "--json",
    ]) == 0
    payload = json.loads(capsys.readouterr().out)
    saved = json.loads(Path(payload["metadata"]["report_file"]).read_text(encoding="utf-8"))
    assert payload["run_context"] == saved["result"]["run_context"]
    assert payload["run_context"]["run_id"] == payload["metadata"]["run_id"]
    assert payload["run_context"]["effective_config"]["validator_exe"] == str(executable)
