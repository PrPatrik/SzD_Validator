"""Tests for filtering and severity handling of Validator.exe output."""

import json
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace
from zipfile import ZipFile

import pytest

from oriana_codegen.config import PROJECT_ROOT, load_settings
from oriana_codegen.domain.models import (
    FindingCategory,
    Severity,
    ValidationFinding,
    ValidationLayer,
    ValidationRunContext,
    ValidationStatus,
)
from oriana_codegen.validators.dacpac import write_build_manifest
from oriana_codegen.validators.inventory import build_inventory
from oriana_codegen.validators.stage3_corporate_validator.corporate_execution import execute_validator
from oriana_codegen.validators.stage3_corporate_validator.corporate_output import decide_status, parse_output
from oriana_codegen.validators.stage3_corporate_validator.corporate_validator import CorporateValidator


def _dacpac(path):
    with ZipFile(path, "w") as archive:
        archive.writestr("[Content_Types].xml", '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"/>')
        archive.writestr("DacMetadata.xml", "<DacType/>")
        archive.writestr("model.xml", '<DataSchemaModel xmlns="http://schemas.microsoft.com/sqlserver/dac/Serialization/2012/02"/>')


def _inventory_with_business_object(tmp_path):
    (tmp_path / "BusinessObject_Test.xml").write_text(
        '<BusinessObject xmlns="http://effector.hu/schema/ns/businessobject" />',
        encoding="utf-8",
    )
    return build_inventory(tmp_path)


def _executable(tmp_path):
    executable = tmp_path / "Validator.exe"
    executable.write_bytes(b"test executable stub")
    return executable


def _package(tmp_path):
    package = tmp_path / "package"
    package.mkdir(parents=True, exist_ok=True)
    return package


def _validator(tmp_path, **kwargs):
    kwargs.setdefault("dacpac_required", False)
    return CorporateValidator(
        _executable(tmp_path),
        run_root=tmp_path / "runs",
        **kwargs,
    )


def _valid_config(tmp_path):
    config = tmp_path / "validatorsettings.json"
    config.write_text("{}", encoding="utf-8")
    return config


def _write_business_object(package, extra_field=""):
    (package / "BusinessObject_Test.xml").write_text(
        '<BusinessObject xmlns="http://effector.hu/schema/ns/businessobject">'
        '<Guid>11111111-1111-1111-1111-111111111111</Guid>'
        '<Caption>Test</Caption><DataTable>Test</DataTable><UniqueIDColumn>Id</UniqueIDColumn>'
        f'<Fields><Field name="Id"/>{extra_field}</Fields></BusinessObject>',
        encoding="utf-8",
    )


def test_only_warnings_and_errors_are_reported(monkeypatch, tmp_path):
    package = _package(tmp_path)
    def fake_run(*args, **kwargs):
        return SimpleNamespace(
            returncode=1,
            stdout=b"INFO: checked package\nWARN: missing caption\nDEBUG: details\n",
            stderr=b"ERR: invalid resource\n",
        )

    monkeypatch.setattr(
        "oriana_codegen.validators.stage3_corporate_validator.corporate_validator.subprocess.run",
        fake_run,
    )

    output_file = tmp_path / "validator-output.txt"
    result = _validator(tmp_path, output_file=output_file).validate_package(package)

    assert not result.passed
    assert result.status == ValidationStatus.ERROR
    assert [item.severity for item in result.findings] == [Severity.WARNING, Severity.ERROR]
    assert [item.message for item in result.findings] == [
        "missing caption",
        "invalid resource",
    ]
    assert result.metadata["reported_warning_count"] == 1
    assert result.metadata["reported_error_count"] == 1
    saved_output = Path(result.metadata["stdout_log"]).read_text(encoding="utf-8")
    saved_error = Path(result.metadata["stderr_log"]).read_text(encoding="utf-8")
    assert "INFO: checked package" in saved_output
    assert "ERR: invalid resource" in saved_error


def test_warning_only_output_does_not_block(monkeypatch, tmp_path):
    package = _package(tmp_path)
    captured = {}
    def fake_run(*args, **kwargs):
        captured["command"] = args[0]
        return SimpleNamespace(returncode=0, stdout=b"WARN: review this\n", stderr=b"")

    monkeypatch.setattr(
        "oriana_codegen.validators.stage3_corporate_validator.corporate_validator.subprocess.run",
        fake_run,
    )

    result = _validator(tmp_path).validate_package(package)

    assert result.passed
    assert result.findings[0].severity == Severity.WARNING
    assert "-c" not in captured["command"]


def test_validator_bracket_severity_format_is_parsed(monkeypatch, tmp_path):
    package = _package(tmp_path)
    (package / "Form_Client.xml").write_text("<Form />", encoding="utf-8")
    (package / "BusinessObject_Client.xml").write_text(
        "<BusinessObject />", encoding="utf-8"
    )

    def fake_run(*args, **kwargs):
        return SimpleNamespace(
            returncode=1,
            stdout=(
                b"##[warning]Form_Client: Review order\n"
                b"##[error]BusinessObject_Client: Deleted field must not be listed\n"
            ),
            stderr=b"",
        )

    monkeypatch.setattr(
        "oriana_codegen.validators.stage3_corporate_validator.corporate_validator.subprocess.run",
        fake_run,
    )

    result = _validator(tmp_path).validate_package(package)

    assert not result.passed
    assert [item.severity for item in result.findings] == [Severity.WARNING, Severity.ERROR]
    assert [item.message for item in result.findings] == [
        "Form_Client: Review order",
        "BusinessObject_Client: Deleted field must not be listed",
    ]
    assert [item.artifact for item in result.findings] == [
        "Form_Client",
        "BusinessObject_Client",
    ]
    assert result.findings[1].rule_id == (
        "BusinessObjectDeletedFieldMustNotBeListedValidatorRule"
    )
    assert result.findings[1].location == "/BusinessObject/Fields/Field[@name='Deleted']"


def test_unknown_nonzero_output_becomes_error(monkeypatch, tmp_path):
    package = _package(tmp_path)
    def fake_run(*args, **kwargs):
        return SimpleNamespace(returncode=3, stdout=b"unexpected failure", stderr=b"")

    monkeypatch.setattr(
        "oriana_codegen.validators.stage3_corporate_validator.corporate_validator.subprocess.run",
        fake_run,
    )

    result = _validator(tmp_path).validate_package(package)

    assert not result.passed
    assert result.findings[0].severity == Severity.ERROR
    assert result.status == ValidationStatus.ERROR
    assert result.findings[0].rule_id == "CORPORATE_VALIDATOR_UNCLASSIFIED_FAILURE"


def test_missing_executable_refreshes_output_file(monkeypatch, tmp_path):
    output_file = tmp_path / "validator-output.txt"
    package = _package(tmp_path)

    def fake_run(*args, **kwargs):
        raise FileNotFoundError("missing executable")

    monkeypatch.setattr(
        "oriana_codegen.validators.stage3_corporate_validator.corporate_validator.subprocess.run",
        fake_run,
    )

    result = CorporateValidator(
        tmp_path / "missing-validator.exe",
        output_file=output_file,
        run_root=tmp_path / "runs",
    ).validate_package(package)

    assert not result.passed
    assert result.status == ValidationStatus.BLOCKED
    assert result.findings[0].category == FindingCategory.ENVIRONMENT
    assert Path(result.metadata["run_dir"], "report.json").is_file()


def test_dacpac_configuration_failure_gets_specific_rule_id(monkeypatch, tmp_path):
    package = _package(tmp_path)
    def fake_run(*args, **kwargs):
        return SimpleNamespace(
            returncode=0,
            stdout=(b"##[warning]DatabaseSchemaDacFx :: Dac package folder not found.\n"
                    b"0 Warning(s)\n0 Error(s)\n"),
            stderr=b"",
        )

    monkeypatch.setattr(
        "oriana_codegen.validators.stage3_corporate_validator.corporate_validator.subprocess.run",
        fake_run,
    )

    result = _validator(tmp_path, dacpac_dir=tmp_path / "missing-dacpac").validate_package(package)

    assert result.status == ValidationStatus.PASS
    assert result.findings[0].rule_id == "DatabaseSchemaDacFx"
    assert result.findings[0].category == FindingCategory.CONFIGURATION
    assert result.metadata["coverage_limited"]


def test_parser_preserves_multiline_artifact_message_and_native_dacpac_warning(tmp_path):
    inventory = _inventory_with_business_object(tmp_path)
    parsed = parse_output(
        """##[error]BusinessObject_Test: Deleted field must not be listed among BusinessObject Fields.
  Additional platform detail.
##[warning]DatabaseSchemaDacFx :: Dac package folder not found.
0 Warning(s)
0 Error(s)
INFO: retained in raw output
""",
        "",
        inventory,
    )

    assert len(parsed.findings) == 2
    artifact_error, coverage_warning = parsed.findings
    assert artifact_error.category == FindingCategory.ARTIFACT
    assert artifact_error.artifact_path == "BusinessObject_Test.xml"
    assert artifact_error.rule_id == "BusinessObjectDeletedFieldMustNotBeListedValidatorRule"
    assert artifact_error.rule_id_inferred
    assert artifact_error.repairable
    assert "Additional platform detail." in artifact_error.message
    assert coverage_warning.category == FindingCategory.CONFIGURATION
    assert coverage_warning.rule_id == "DatabaseSchemaDacFx"
    assert not coverage_warning.repairable
    assert parsed.coverage_limited
    assert parsed.summary_warning_count == 0
    assert parsed.summary_error_count == 0


def test_parser_extracts_validator_version_from_startup_banner(tmp_path):
    inventory = _inventory_with_business_object(tmp_path)

    parsed = parse_output(
        "Validator 1.0.0.1 stared.\n0 Warning(s)\n0 Error(s)\n",
        "",
        inventory,
    )

    assert parsed.validator_version == "1.0.0.1"


@pytest.mark.parametrize("prefix", ["", "##[warning]", "WARN: ", "ERR: "])
@pytest.mark.parametrize("stream", ["stdout", "stderr"])
def test_outdated_version_warning_is_environment_review_not_artifact_repair(tmp_path, prefix, stream):
    inventory = _inventory_with_business_object(tmp_path)
    version_line = (
        prefix + "The validator version (1.0.0.1) is not the latest version (2025.09.10.2)."
    )
    parsed = parse_output(
        "Validator 1.0.0.1 stared.\n"
        + (version_line + "\n" if stream == "stdout" else ""),
        version_line + "\n" if stream == "stderr" else "",
        inventory,
    )

    assert parsed.validator_version == "1.0.0.1"
    assert parsed.latest_version == "2025.09.10.2"
    assert len(parsed.findings) == 1
    assert parsed.findings[0].message == version_line
    assert parsed.findings[0].severity == Severity.WARNING
    assert parsed.findings[0].category == FindingCategory.ENVIRONMENT
    assert parsed.findings[0].rule_id == "CORPORATE_VALIDATOR_VERSION_OUTDATED"
    assert not parsed.findings[0].repairable
    assert decide_status(0, parsed.findings) == ValidationStatus.PASS


def test_caption_rule_inference_requires_a_verified_message_pattern(tmp_path):
    inventory = _inventory_with_business_object(tmp_path)
    parsed = parse_output(
        "##[error]BusinessObject_Test: Caption should be reviewed by the owner.\n",
        "",
        inventory,
    )

    assert parsed.findings[0].rule_id == "CORPORATE_VALIDATOR_ERROR"
    assert not parsed.findings[0].repairable


def test_missing_package_path_is_input_blocked_before_process(monkeypatch, tmp_path):
    executable = _executable(tmp_path)
    missing_package = tmp_path / "missing-package"
    monkeypatch.setattr(
        "oriana_codegen.validators.stage3_corporate_validator.corporate_validator.subprocess.run",
        lambda *args, **kwargs: (_ for _ in ()).throw(AssertionError("must not launch")),
    )

    result = CorporateValidator(
        executable, run_root=tmp_path / "runs"
    ).validate_package(missing_package)

    assert result.status == ValidationStatus.BLOCKED
    assert result.findings[0].category == FindingCategory.INPUT
    assert result.findings[0].artifact is None


def test_relative_package_path_is_independent_of_current_directory(monkeypatch, tmp_path):
    executable = _executable(tmp_path)
    captured = {}
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        "oriana_codegen.validators.stage3_corporate_validator.corporate_validator.subprocess.run",
        lambda command, **kwargs: captured.update(command=command, kwargs=kwargs)
        or SimpleNamespace(returncode=0, stdout=b"0 Error(s)\n", stderr=b""),
    )

    result = CorporateValidator(
        executable, run_root=tmp_path / "runs", dacpac_required=False,
    ).validate_package(Path("tests/fixtures/valid"))

    expected = (PROJECT_ROOT / "tests" / "fixtures" / "valid").resolve()
    assert result.status == ValidationStatus.PASS
    assert result.metadata["package"] == str(expected)
    assert captured["kwargs"]["cwd"] == str(PROJECT_ROOT.resolve())


def test_nonzero_warning_only_is_error_and_never_passes():
    warning = ValidationFinding(
        layer=ValidationLayer.CORPORATE_VALIDATOR,
        rule_id="CORPORATE_VALIDATOR_WARNING",
        severity=Severity.WARNING,
        category=FindingCategory.ARTIFACT,
        message="warning only",
    )

    assert decide_status(0, [warning]) == ValidationStatus.PASS
    assert decide_status(3762504530, [warning]) == ValidationStatus.ERROR


def test_nonzero_known_artifact_error_is_fail():
    error = ValidationFinding(
        layer=ValidationLayer.CORPORATE_VALIDATOR,
        rule_id="BusinessObjectDeletedFieldMustNotBeListedValidatorRule",
        severity=Severity.ERROR,
        category=FindingCategory.ARTIFACT,
        message="Deleted field must not be listed",
        repairable=True,
    )

    assert decide_status(3762504530, [error]) == ValidationStatus.FAIL


def test_unknown_nonzero_output_is_execution_error():
    assert decide_status(3762504530, []) == ValidationStatus.ERROR


def test_adapter_nonzero_warning_only_is_execution_error(monkeypatch, tmp_path):
    package = _package(tmp_path)
    _executable(tmp_path)
    monkeypatch.setattr(
        "oriana_codegen.validators.stage3_corporate_validator.corporate_validator.subprocess.run",
        lambda *args, **kwargs: SimpleNamespace(
            returncode=3762504530,
            stdout=b"##[warning]BusinessObject_Test: Review this object\n",
            stderr=b"Unhandled exception: validation failed",
        ),
    )

    result = _validator(tmp_path).validate_package(package)

    assert result.status == ValidationStatus.ERROR
    assert result.findings[0].severity == Severity.WARNING
    assert any(item.category == FindingCategory.EXECUTION for item in result.findings)
    assert not any(item.repairable for item in result.findings)


def test_successful_exit_with_artifact_error_is_still_fail(monkeypatch, tmp_path):
    package = _package(tmp_path)
    _write_business_object(package)
    _executable(tmp_path)
    monkeypatch.setattr(
        "oriana_codegen.validators.stage3_corporate_validator.corporate_validator.subprocess.run",
        lambda *args, **kwargs: SimpleNamespace(
            returncode=0,
            stdout=b"##[error]BusinessObject_Test: Deleted field must not be listed among BusinessObject Fields.\n0 Error(s)\n",
            stderr=b"",
        ),
    )

    result = _validator(tmp_path).validate_package(package)

    assert result.status == ValidationStatus.FAIL
    assert result.findings[0].repairable
    assert result.findings[0].artifact_path == "BusinessObject_Test.xml"


def test_invalid_config_is_blocked_before_process_start(monkeypatch, tmp_path):
    package = _package(tmp_path)
    executable = _executable(tmp_path)
    invalid_config = tmp_path / "invalid-settings.json"
    invalid_config.write_text("{bad json", encoding="utf-8")
    monkeypatch.setattr(
        "oriana_codegen.validators.stage3_corporate_validator.corporate_validator.subprocess.run",
        lambda *args, **kwargs: (_ for _ in ()).throw(AssertionError("must not launch")),
    )

    result = CorporateValidator(
        executable, config=invalid_config, run_root=tmp_path / "runs"
    ).validate_package(package)

    assert result.status == ValidationStatus.BLOCKED
    assert result.findings[0].category == FindingCategory.CONFIGURATION
    assert result.findings[0].artifact is None


def test_required_dacpac_blocks_before_process_start(monkeypatch, tmp_path):
    package = _package(tmp_path)
    executable = _executable(tmp_path)
    monkeypatch.setattr(
        "oriana_codegen.validators.stage3_corporate_validator.corporate_validator.subprocess.run",
        lambda *args, **kwargs: (_ for _ in ()).throw(AssertionError("must not launch")),
    )

    result = CorporateValidator(
        executable,
        run_root=tmp_path / "runs",
        dacpac_required=True,
    ).validate_package(package)

    assert result.status == ValidationStatus.BLOCKED
    assert result.findings[0].rule_id == "CORPORATE_DACPAC_REQUIRED"
    assert result.findings[0].category == FindingCategory.CONFIGURATION


def test_timeout_byte_output_is_preserved_and_json_serializable(monkeypatch, tmp_path):
    package = _package(tmp_path)
    executable = _executable(tmp_path)

    def fake_run(command, **kwargs):
        raise subprocess.TimeoutExpired(command, 1, output=b"partial-\xff", stderr=b"stopped-\xff")

    monkeypatch.setattr(
        "oriana_codegen.validators.stage3_corporate_validator.corporate_validator.subprocess.run", fake_run
    )
    result = CorporateValidator(
        executable, timeout_seconds=1, run_root=tmp_path / "runs", dacpac_required=False,
    ).validate_package(package)

    assert result.status == ValidationStatus.ERROR
    assert "partial-\ufffd" in result.metadata["stdout"]
    assert (Path(result.metadata["run_dir"]) / "corporate.stdout.bin").read_bytes() == b"partial-\xff"
    assert result.findings[0].rule_id == "CORPORATE_VALIDATOR_TIMEOUT"
    result.model_dump_json()


def test_log_write_failure_preserves_validator_output(monkeypatch, tmp_path):
    package = _package(tmp_path)
    executable = _executable(tmp_path)
    monkeypatch.setattr(
        "oriana_codegen.validators.stage3_corporate_validator.corporate_validator.subprocess.run",
        lambda *args, **kwargs: SimpleNamespace(
            returncode=0, stdout=b"WARN: keep this output\n", stderr=b""
        ),
    )
    monkeypatch.setattr(
        CorporateValidator,
        "_write_process_logs",
        lambda *args, **kwargs: ["stdout write denied"],
    )

    result = CorporateValidator(executable, run_root=tmp_path / "runs", dacpac_required=False).validate_package(package)

    assert result.status == ValidationStatus.ERROR
    assert "keep this output" in result.metadata["stdout"]
    assert any(item.rule_id == "CORPORATE_RUN_LOG_WRITE_ERROR" for item in result.findings)


@pytest.mark.parametrize("phase", ["preflight", "staging", "executed"])
@pytest.mark.parametrize("report_fails", [False, True])
@pytest.mark.parametrize("dacpac_available", [False, True])
def test_run_finalization_preserves_report_and_failure_policy(
    monkeypatch, tmp_path, phase, report_fails, dacpac_available,
):
    package = _package(tmp_path)
    validator = _validator(tmp_path)
    if dacpac_available:
        dacpac_dir = tmp_path / "dacpacs"
        dacpac_dir.mkdir()
        _dacpac(dacpac_dir / "schema.dacpac")
        validator.dacpac_dir = dacpac_dir
    if phase == "preflight":
        validator.executable = tmp_path / "missing.exe"
    elif phase == "staging":
        (package / "unknown.xml").write_text("<Unknown />", encoding="utf-8")
    process_calls = []
    report_calls = []
    original_write_report = CorporateValidator._write_report

    def fake_run(command, **kwargs):
        process_calls.append(command)
        return SimpleNamespace(returncode=0, stdout=b"WARN: preserved output\n", stderr=b"")

    def write_report(self, run_dir, result, command, outcome):
        report_calls.append((result, command, outcome))
        if report_fails:
            return "report write denied"
        return original_write_report(self, run_dir, result, command, outcome)

    monkeypatch.setattr("oriana_codegen.validators.stage3_corporate_validator.corporate_validator.subprocess.run", fake_run)
    monkeypatch.setattr(CorporateValidator, "_write_report", write_report)
    result = validator.validate_package(package)

    executed = phase == "executed"
    expected_status = (
        ValidationStatus.ERROR if report_fails else ValidationStatus.PASS
    ) if executed else ValidationStatus.BLOCKED
    assert result.status == expected_status
    assert result.metadata["coverage_limited"] is True
    report_coverage_reason = (
        "The final validation report could not be saved; durable run evidence is incomplete."
    )
    assert (report_coverage_reason in result.metadata["coverage_reasons"]) == report_fails
    if executed and dacpac_available:
        assert any("provenance is not verified" in reason for reason in result.metadata["coverage_reasons"])
    assert len(process_calls) == int(executed)
    assert len(report_calls) == 1
    reported_result, command, outcome = report_calls[0]
    assert reported_result is result
    assert command == (process_calls[0] if executed else [])
    assert (outcome is not None) == executed
    assert result.run_context.run_id == result.metadata["run_id"]
    if report_fails:
        assert result.metadata["report_write_error"] == "report write denied"
        assert any(
            finding.rule_id == "CORPORATE_REPORT_WRITE_ERROR" for finding in result.findings
        ) == executed
    else:
        saved = json.loads(
            (Path(result.metadata["run_dir"]) / "report.json").read_text(encoding="utf-8")
        )
        assert saved["result"] == result.model_dump(mode="json")
        assert saved["argv"] == command
    if executed:
        assert result.metadata["stdout"] == "WARN: preserved output\n"


def test_invalid_output_encoding_is_error_and_raw_bytes_are_saved(monkeypatch, tmp_path):
    package = _package(tmp_path)
    executable = _executable(tmp_path)
    monkeypatch.setattr(
        "oriana_codegen.validators.stage3_corporate_validator.corporate_validator.subprocess.run",
        lambda *args, **kwargs: SimpleNamespace(returncode=0, stdout=b"\xff", stderr=b""),
    )

    result = CorporateValidator(executable, run_root=tmp_path / "runs", dacpac_required=False).validate_package(package)

    assert result.status == ValidationStatus.ERROR
    assert any(item.rule_id == "CORPORATE_VALIDATOR_OUTPUT_ENCODING" for item in result.findings)
    assert (Path(result.metadata["run_dir"]) / "corporate.stdout.bin").read_bytes() == b"\xff"


def test_command_overrides_shared_context_and_run_logs(monkeypatch, tmp_path):
    package = _package(tmp_path)
    _write_business_object(package)
    executable = _executable(tmp_path)
    config = _valid_config(tmp_path)
    dacpac_dir = tmp_path / "dacpacs"
    dacpac_dir.mkdir()
    _dacpac(dacpac_dir / "schema.dacpac")
    inventory = build_inventory(package)
    project = tmp_path / "test.sqlproj"
    project.write_text("<Project/>", encoding="utf-8")
    manifest_path = tmp_path / "build-result.json"
    write_build_manifest(
        manifest_path, inventory, project, [], [dacpac_dir / "schema.dacpac"],
        ["dotnet", "build", str(project)], 0,
    )
    context = ValidationRunContext(
        run_id="shared-run-id",
        validation_profile="test-profile",
        package_hash=inventory.package_hash,
    )
    captured = {}

    def fake_run(command, **kwargs):
        captured["command"] = command
        captured.update(kwargs)
        return SimpleNamespace(returncode=0, stdout=b"0 Warning(s)\n0 Error(s)\n", stderr=b"")

    monkeypatch.setattr(
        "oriana_codegen.validators.stage3_corporate_validator.corporate_validator.subprocess.run", fake_run
    )
    result = CorporateValidator(
        executable,
        config=config,
        timeout_seconds=8,
        dacpac_dir=dacpac_dir,
        dacpac_required=True,
        build_manifest=manifest_path,
        run_root=tmp_path / "runs",
    ).validate_package(package, inventory=inventory, run_context=context)

    command = captured["command"]
    assert command[1] == "-e"
    assert command[2] == "-p"
    assert Path(command[3]).name == "package"
    assert command[command.index("-c") + 1] == str(config.resolve())
    assert command[command.index("--dacpac") + 1] == str(dacpac_dir.resolve())
    assert captured["cwd"] == str(PROJECT_ROOT.resolve())
    assert captured["stdin"] == subprocess.DEVNULL
    assert captured["timeout"] == 8
    assert result.run_context == context
    assert result.metadata["dacpac_sha256"]
    assert result.metadata["package_hash"] == inventory.package_hash
    run_dir = tmp_path / "runs" / "shared-run-id"
    assert (run_dir / "corporate.stdout.txt").is_file()
    assert (run_dir / "corporate.stderr.txt").is_file()
    assert (run_dir / "report.json").is_file()


def test_wrong_inventory_package_is_blocked_without_process(monkeypatch, tmp_path):
    executable = _executable(tmp_path)
    original = _package(tmp_path / "original")
    other = _package(tmp_path / "other")
    inventory = build_inventory(original)
    monkeypatch.setattr(
        "oriana_codegen.validators.stage3_corporate_validator.corporate_validator.subprocess.run",
        lambda *args, **kwargs: (_ for _ in ()).throw(AssertionError("must not launch")),
    )

    result = CorporateValidator(executable, run_root=tmp_path / "runs").validate_package(
        other, inventory=inventory
    )

    assert result.status == ValidationStatus.BLOCKED
    assert any(item.rule_id == "CORPORATE_INVENTORY_PACKAGE_MISMATCH" for item in result.findings)


def test_package_change_during_execution_invalidates_result(monkeypatch, tmp_path):
    package = _package(tmp_path)
    artifact = package / "BusinessObject_Test.xml"
    artifact.write_text(
        '<BusinessObject xmlns="http://effector.hu/schema/ns/businessobject" />',
        encoding="utf-8",
    )
    executable = _executable(tmp_path)

    def fake_run(*args, **kwargs):
        artifact.write_text("changed during validation", encoding="utf-8")
        return SimpleNamespace(returncode=0, stdout=b"0 Error(s)\n", stderr=b"")

    monkeypatch.setattr(
        "oriana_codegen.validators.stage3_corporate_validator.corporate_validator.subprocess.run", fake_run
    )
    result = CorporateValidator(executable, run_root=tmp_path / "runs", dacpac_required=False).validate_package(package)

    assert result.status == ValidationStatus.ERROR
    assert any(item.rule_id == "PACKAGE_CHANGED_DURING_VALIDATION" for item in result.findings)


def test_staged_package_change_is_detected_without_changing_source(monkeypatch, tmp_path):
    package = _package(tmp_path)
    _write_business_object(package)
    original = (package / "BusinessObject_Test.xml").read_bytes()

    def fake_run(command, **kwargs):
        staged = Path(command[command.index("-p") + 1])
        next(staged.rglob("BusinessObject_Test.xml")).write_bytes(b"changed")
        return SimpleNamespace(returncode=0, stdout=b"0 Error(s)\n", stderr=b"")

    monkeypatch.setattr("oriana_codegen.validators.stage3_corporate_validator.corporate_validator.subprocess.run", fake_run)
    result = _validator(tmp_path).validate_package(package)

    assert result.status == ValidationStatus.ERROR
    assert result.metadata["staged_package_hash_before"] != result.metadata["staged_package_hash_after"]
    assert (package / "BusinessObject_Test.xml").read_bytes() == original


def test_native_rule_and_actionable_fix_are_preserved(tmp_path):
    inventory = _inventory_with_business_object(tmp_path)
    parsed = parse_output(
        "ERR: BusinessObject_Test: NativeDeletedRule :: Deleted field must not be listed\n",
        "", inventory,
    )
    finding = parsed.findings[0]
    assert finding.rule_id == "NativeDeletedRule"
    assert not finding.rule_id_inferred
    assert finding.repairable
    assert "Remove the system-managed Deleted field" in finding.suggested_fix


def test_caption_location_uses_actual_artifact_root(tmp_path):
    (tmp_path / "Screen_Test.xml").write_text("<Screen />", encoding="utf-8")
    parsed = parse_output(
        "ERR: Screen_Test: The 'Caption' node is empty\n", "", build_inventory(tmp_path)
    )
    assert parsed.findings[0].location == "/Screen/Caption"
    assert "Supply the required caption" in parsed.findings[0].suggested_fix


def test_crash_after_artifact_error_is_execution_error(tmp_path):
    inventory = _inventory_with_business_object(tmp_path)
    parsed = parse_output(
        "ERR: BusinessObject_Test: Deleted field must not be listed\n",
        "Unhandled exception. System.InvalidOperationException: crash\n", inventory,
    )
    assert parsed.findings[0].repairable
    assert parsed.findings[1].category == FindingCategory.EXECUTION
    assert decide_status(1, parsed.findings) == ValidationStatus.ERROR


def test_executor_closes_stdin_for_noninteractive_execution(tmp_path):
    outcome = execute_validator(
        [sys.executable, "-c", "import sys; print('EOF' if sys.stdin.read() == '' else 'INPUT')"],
        timeout_seconds=5, cwd=tmp_path,
    )
    assert outcome.returncode == 0
    assert outcome.stdout.strip() == b"EOF"
    assert not outcome.timed_out


@pytest.mark.parametrize("root,folder", [
    ("DocumentStoreSettings", "DocumentStoreSettings"),
    ("LastVersions", "ResourceHandler"),
    ("Workflows", "Workflows"),
])
def test_staging_creates_all_inventory_platform_folders(monkeypatch, tmp_path, root, folder):
    package = _package(tmp_path)
    source = package / "settings.xml"
    source.write_text(f"<{root} />", encoding="utf-8")
    original = source.read_bytes()

    def fake_run(command, **kwargs):
        staged = Path(command[command.index("-p") + 1])
        assert (staged / folder / source.name).read_bytes() == original
        return SimpleNamespace(returncode=0, stdout=b"0 Error(s)\n", stderr=b"")

    monkeypatch.setattr("oriana_codegen.validators.stage3_corporate_validator.corporate_validator.subprocess.run", fake_run)
    result = _validator(tmp_path).validate_package(package)
    assert result.status == ValidationStatus.PASS
    assert result.metadata["package_unchanged"]


@pytest.mark.skipif(
    os.environ.get("ORIANA_RUN_LIVE_VALIDATOR") != "1",
    reason="Set ORIANA_RUN_LIVE_VALIDATOR=1 to run the configured real Validator.exe.",
)
@pytest.mark.parametrize("case,expected", [
    ("clean", ValidationStatus.PASS),
    ("missing_guid", ValidationStatus.PASS),
    ("deleted", ValidationStatus.FAIL),
])
def test_live_validator_controls(tmp_path, case, expected):
    settings = load_settings()
    assert settings.validator_exe is not None and settings.validator_exe.is_file()
    package = _package(tmp_path)
    _write_business_object(
        package, '<Field name="Deleted"/>' if case == "deleted" else ""
    )
    if case == "missing_guid":
        artifact = package / "BusinessObject_Test.xml"
        artifact.write_text(
            artifact.read_text(encoding="utf-8").replace(
                '<Guid>11111111-1111-1111-1111-111111111111</Guid>', ""
            ), encoding="utf-8",
        )
    inventory = build_inventory(package)
    result = CorporateValidator(
        settings.validator_exe, settings.validator_config, timeout_seconds=20,
        run_root=tmp_path / "runs",
        dacpac_required=False,
    ).validate_package(package, inventory=inventory)
    assert result.status == expected, result.model_dump_json(indent=2)
    assert result.metadata["process_failure_type"] is None
    assert result.metadata["package_unchanged"]
    assert result.metadata["staged_package_unchanged"]
    assert inventory.matches_current()
    assert Path(result.metadata["report_file"]).is_file()
    if case == "deleted":
        errors = [finding for finding in result.findings if finding.severity == Severity.ERROR]
        assert len(errors) == 1
        assert errors[0].rule_id == "BusinessObjectDeletedFieldMustNotBeListedValidatorRule"
        assert errors[0].artifact_path == "BusinessObject_Test.xml"
        assert errors[0].repairable
        assert result.metadata["validation_failure_termination"]
        assert result.metadata["returncode"] != 0
    else:
        assert result.metadata["returncode"] == 0
        assert not any(finding.repairable for finding in result.findings)
        if case == "missing_guid":
            assert any(finding.rule_id == "GuidRequiredRule" for finding in result.findings)


_REAL_VALIDATION_STDOUT = (
    "Validator 1.0.0.1 stared.\n"
    "ERR: BusinessObject_Test: Deleted field must not be listed among BusinessObject Fields.\n"
    "0 Warning(s)\n1 Error(s)\nFinished.\nValidator finished.\n"
)
_REAL_VALIDATION_STDERR = (
    "Unhandled exception. System.Exception: Application failed. See logs for details.\n"
    " ---> System.Exception: Validation error(s) have been detected.\n"
    "   at Validator.Initializer.Initialize(Options options) in C:\\Validator\\Initializer.cs:line 54\n"
    "   at CommandLine.ParserResultExtensions.WithParsed[T](ParserResult`1 result, Action`1 action)\n"
    "   at Program.<Main>$(String[] args) in C:\\Validator\\Program.cs:line 8\n"
    "   --- End of inner exception stack trace ---\n"
    "   at Program.<Main>$(String[] args) in C:\\Validator\\Program.cs:line 12\n"
)


def test_real_validation_exception_is_proven_artifact_failure(tmp_path):
    parsed = parse_output(
        _REAL_VALIDATION_STDOUT, _REAL_VALIDATION_STDERR,
        _inventory_with_business_object(tmp_path),
    )
    assert parsed.validation_failure_termination
    assert len(parsed.findings) == 1
    assert parsed.findings[0].repairable
    assert parsed.findings[0].artifact_path == "BusinessObject_Test.xml"
    assert decide_status(3762504530, parsed.findings) == ValidationStatus.FAIL


def test_real_missing_stored_procedure_dacpac_blocks_without_xml_repair(tmp_path):
    parsed = parse_output(
        "ERR: Validate method failed on type 'Validator.CommonRules.StoredProcedureExistenceRule'. "
        "NullReferenceException: Dac packages has not been loaded.\n"
        + _REAL_VALIDATION_STDOUT,
        _REAL_VALIDATION_STDERR, _inventory_with_business_object(tmp_path),
    )
    configuration_error = parsed.findings[0]
    assert configuration_error.rule_id == "StoredProcedureExistenceRule"
    assert configuration_error.category == FindingCategory.CONFIGURATION
    assert not configuration_error.repairable
    assert parsed.coverage_limited
    assert parsed.validation_failure_termination
    assert decide_status(3762504530, parsed.findings) == ValidationStatus.BLOCKED


def test_unknown_stored_procedure_crash_is_not_suppressed(tmp_path):
    parsed = parse_output(
        "ERR: Validate method failed on type 'Validator.CommonRules.StoredProcedureExistenceRule'. "
        "NullReferenceException: unexpected internal error.\n", "",
        _inventory_with_business_object(tmp_path),
    )
    assert parsed.findings[0].category == FindingCategory.EXECUTION
    assert not parsed.findings[0].repairable
    assert decide_status(1, parsed.findings) == ValidationStatus.ERROR


@pytest.mark.parametrize("stdout,stderr", [
    (_REAL_VALIDATION_STDOUT.replace("Validator finished.", ""), _REAL_VALIDATION_STDERR),
    (_REAL_VALIDATION_STDOUT.replace("1 Error(s)", "2 Error(s)"), _REAL_VALIDATION_STDERR),
    (_REAL_VALIDATION_STDOUT.replace("1.0.0.1", "9.0.0.0"), _REAL_VALIDATION_STDERR),
    (_REAL_VALIDATION_STDOUT.replace("ERR:", "WARN:"), _REAL_VALIDATION_STDERR),
    (_REAL_VALIDATION_STDOUT, _REAL_VALIDATION_STDERR.replace("System.Exception: Validation", "System.InvalidOperationException: Validation")),
    (_REAL_VALIDATION_STDOUT, _REAL_VALIDATION_STDERR + "Unhandled exception. another crash\n"),
])
def test_unproven_validation_termination_remains_execution_error(tmp_path, stdout, stderr):
    parsed = parse_output(stdout, stderr, _inventory_with_business_object(tmp_path))
    assert not parsed.validation_failure_termination
    assert decide_status(3762504530, parsed.findings) == ValidationStatus.ERROR


def test_unparsed_summary_error_prevents_artifact_fail(tmp_path):
    inventory = _inventory_with_business_object(tmp_path)
    parsed = parse_output(
        "ERR: BusinessObject_Test: Deleted field must not be listed\n2 Error(s)\n",
        "", inventory,
    )
    assert decide_status(
        1, parsed.findings, summary_error_count=parsed.summary_error_count,
        parsed_error_count=1,
    ) == ValidationStatus.ERROR


def test_launch_permission_error_is_blocked_and_coverage_limited(monkeypatch, tmp_path):
    package = _package(tmp_path)

    def fake_run(*args, **kwargs):
        raise PermissionError("execution denied")

    monkeypatch.setattr("oriana_codegen.validators.stage3_corporate_validator.corporate_validator.subprocess.run", fake_run)
    result = _validator(tmp_path).validate_package(package)
    assert result.status == ValidationStatus.BLOCKED
    assert result.metadata["coverage_limited"]
    assert result.findings[0].category == FindingCategory.ENVIRONMENT


def test_run_id_cannot_escape_log_root(monkeypatch, tmp_path):
    package = _package(tmp_path)
    inventory = build_inventory(package)
    context = ValidationRunContext(
        run_id="../escape", validation_profile="test", package_hash=inventory.package_hash
    )
    monkeypatch.setattr(
        "oriana_codegen.validators.stage3_corporate_validator.corporate_validator.subprocess.run",
        lambda *args, **kwargs: (_ for _ in ()).throw(AssertionError("must not launch")),
    )
    result = _validator(tmp_path).validate_package(package, run_context=context)
    assert result.status == ValidationStatus.BLOCKED
    assert not (tmp_path / "escape").exists()


def test_optional_mirror_failure_does_not_block_success(monkeypatch, tmp_path):
    package = _package(tmp_path)
    monkeypatch.setattr(
        "oriana_codegen.validators.stage3_corporate_validator.corporate_validator.subprocess.run",
        lambda *args, **kwargs: SimpleNamespace(returncode=0, stdout=b"0 Error(s)\n", stderr=b""),
    )
    original_write = Path.write_text
    mirror_dir = tmp_path / "mirror"

    def write_text(path, *args, **kwargs):
        if path.parent == mirror_dir:
            raise PermissionError("optional mirror denied")
        return original_write(path, *args, **kwargs)

    monkeypatch.setattr(Path, "write_text", write_text)
    result = _validator(tmp_path, output_file=mirror_dir / "output.txt").validate_package(package)
    assert result.status == ValidationStatus.PASS
    assert result.findings[-1].severity == Severity.WARNING
    assert Path(result.metadata["run_dir"], "report.json").is_file()
